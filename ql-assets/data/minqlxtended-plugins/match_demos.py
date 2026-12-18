# minqlxtended - Extends Quake Live's dedicated server with extra functionality and scripting.
# Copyright (C) 2026 alexeytihomirov
# Copyright (C) 2026 Thomas Jones <me@thomasjones.id.au>

# This file is part of minqlxtended.

# minqlxtended is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# minqlxtended is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with minqlxtended. If not, see <http://www.gnu.org/licenses/>.

"""Cuts each match out of its players' server-side demos, from the countdown on, with a
snapshot index in ``index/``. Players who lasted the whole match get the same window.

A capture is deleted once its matches are published. It's kept if anything went wrong, if
``record_demo`` started it, or if it was open when the plugin loaded.
"""

import json
import os
import queue
import threading
import time

import minqlxtended

# QLSM adaptation of tjone270/minqlxtended-plugins@3780c313.
# game_end fires when intermission is queued, before the scoreboard appears.
SCOREBOARD_MS = 10_000

# A cut shorter than this isn't a match.
MIN_WINDOW_MS = 5000

# Joining this late or leaving this early keeps a POV out of the shared window.
OUTLIER_WINDOW_MS = 30000

# Seconds an ended match waits for its demos.
CLOSE_TIMEOUT = 30

# Stage files this old are from a run that died. Another server may share the directory.
STALE_AGE = 4 * 60 * 60
STAGE_PREFIXES = (".s1_", ".s2_", ".cp_")

DEMO_EOF = b"\xff" * 8

# What to do with a capture once nothing needs it.
KEEP, SPENT, SPECTATED, UNCLAIMED = range(4)

# C1, bidi and invisible formatting characters, which demo names drop.
HIDDEN = frozenset((*range(0x80, 0xA0), 0x061C, *range(0x200B, 0x2010), *range(0x2028, 0x202F),
                    *range(0x2060, 0x2070), 0xFEFF))


def sanitise(name, limit=63):
    """sv_demoNameFormat's rules for %name."""
    out = []
    size = 0
    i = 0
    while i < len(name):
        c = name[i]
        if c == "^" and i + 1 < len(name):
            i += 2
            continue
        i += 1
        if c == " ":
            c = "_"
        elif c.isascii():
            if not (c.isalnum() or c in "-_"):
                continue
        elif ord(c) in HIDDEN or 0xD800 <= ord(c) <= 0xDFFF or ord(c) == 0xFFFD:
            continue
        width = len(c.encode("utf-8"))
        if size + width > limit:
            break
        out.append(c)
        size += width
    return "".join(out) or "x"


class MatchDemoStartedDispatcher(minqlxtended.EventDispatcher):
    """A player's part in a match will be published at ``path`` if the match goes live."""
    name = "match_demo_started"

    def dispatch(self, player, path):
        return super().dispatch(player, path)


class MatchDemosFinalizedDispatcher(minqlxtended.EventDispatcher):
    """A match's demos have been published to ``paths``."""
    name = "match_demos_finalized"

    def dispatch(self, match_id, paths):
        return super().dispatch(match_id, paths)


class _Capture:
    """A demo the writer has open."""
    __slots__ = ("slot", "path", "seen", "pov", "played", "requested", "saw_live", "served", "keep")

    def __init__(self, slot, path):
        self.slot = slot
        self.path = path
        self.seen = int(time.time())
        self.pov = None         # this match's POV in it
        self.played = False     # armed for any match
        self.requested = False  # record_demo, or sv_demoRecord was off
        self.saw_live = False   # open while a match was live
        self.served = False     # a POV job was queued from it
        self.keep = False       # holds a match that was lost


class _Pov:
    """One capture's part in one match."""
    __slots__ = ("match", "slot", "capture", "arm_seq", "join_lead_ms", "steam_id", "final_path",
                 "queued", "done")

    def __init__(self, match, slot, capture, arm_seq, join_lead_ms, steam_id, final_path):
        self.match = match
        self.slot = slot
        self.capture = capture
        self.arm_seq = arm_seq
        self.join_lead_ms = join_lead_ms
        self.steam_id = steam_id
        self.final_path = final_path
        self.queued = False
        self.done = False  # queued, or given up on


class _Match:
    __slots__ = ("key", "match_id", "map", "live", "guid", "povs", "outstanding", "deadline", "ended",
                 "scoreboard")

    def __init__(self, key, match_id, mapname):
        self.key = key  # match_ids can repeat within a second
        self.match_id = match_id
        self.map = mapname
        self.live = False
        self.guid = ""
        self.povs = []
        self.outstanding = 0
        self.deadline = 0.0
        self.ended = False
        self.scoreboard = False


class match_demos(minqlxtended.Plugin):
    _qlx_matchDemosJoinLead = minqlxtended.setting("qlx_matchDemosJoinLead", 15, minimum=0, maximum=600)
    _qlx_matchDemosKeepCaptures = minqlxtended.setting("qlx_matchDemosKeepCaptures", False)

    def __init__(self):
        if not hasattr(minqlxtended, "flush_demo"):
            raise RuntimeError("match_demos needs a minqlxtended with flush_demo and demo_cut.")
        super().__init__()

        for dispatcher in (MatchDemoStartedDispatcher, MatchDemosFinalizedDispatcher):
            if dispatcher.name not in minqlxtended.EVENT_DISPATCHERS:
                minqlxtended.EVENT_DISPATCHERS.add_dispatcher(dispatcher)

        self._captures = {}   # capture path -> _Capture
        self._flushing = {}   # slot -> _Pov waiting on demo_flushed
        self._waiting = {}    # capture path -> [_Pov] waiting on demo_finished
        self._closing = []    # ended _Match waiting on its POVs
        self._match = None
        self._abandoned = {}  # slot -> [capture path] whose flush we gave up on
        self._prev_guid = ""
        self._map_loaded = False
        self._count = 0

        game = self.game
        self._missed_live = game is not None and game.state != "warmup"
        for player in self.players():
            cap = self._track(player)
            if cap is not None:
                cap.keep = True

        self._cutter = _Cutter(self.logger, self._finalized)
        self._cutter.start()
        demo_dir = self._demo_dir()
        if demo_dir:
            self._cutter.put(("sweep", demo_dir))

        self.repeat(1, self._poll)

    def unload(self):
        # Ended matches publish what they have. A running one is dropped and its captures kept.
        for match in list(self._closing):
            self._send_marker(match)
        if self._match is not None and any(pov.queued for pov in self._match.povs):
            self._cutter.put(("drop", self._match.key, False))
        self._cutter.put(None)

    def _demo_dir(self):
        home = self.get_cvar("fs_homepath")
        if not home:
            return None
        return os.path.join(home, self.get_cvar("sv_demoDir") or "demos")

    def _records(self):
        return bool(self.get_cvar("sv_demoRecord", int))

    @staticmethod
    def _playing(player):
        return (player.team != minqlxtended.Team.SPECTATOR
                and player.connection_state == minqlxtended.ConnectionState.ACTIVE)

    def _read_guid(self):
        raw = minqlxtended.configstring(minqlxtended.CS_MATCH_GUID).lower()
        parts = raw.split("-")
        if len(raw) != 36 or [len(p) for p in parts] != [8, 4, 4, 4, 12]:
            return ""
        if any(c not in "0123456789abcdef" for c in "".join(parts)):
            return ""
        return raw

    def _capture_guid(self, match):
        # The engine sets CS_MATCH_GUID partway through a match. The last match's value is stale.
        guid = self._read_guid()
        if guid and guid != self._prev_guid:
            match.guid = guid

    def _track(self, player, late=True):
        status = player.demo_status
        if not status.recording or not status.path:
            return None

        cap = self._captures.get(status.path)
        if cap is None or cap.slot != player.id:
            cap = _Capture(player.id, status.path)
            self._captures[status.path] = cap
        if status.requested > 0 or not self._records():
            cap.requested = True
        if self._missed_live:
            cap.keep = True

        match = self._match
        if match is not None and not match.scoreboard:
            if match.live:
                cap.saw_live = True
            if cap.pov is None and self._playing(player):
                self._arm(match, player, cap, late)
        return cap

    def _track_all(self, late=True):
        for player in self.players():
            self._track(player, late)

    def _arm(self, match, player, cap, late):
        self._count += 1
        name = f"{match.match_id}_{match.map}_p{player.id}_{sanitise(player.name)}_{cap.seen}_{self._count}.dm_91"
        pov = _Pov(match, player.id, cap.path, player.connection.netchan.outgoing_sequence,
                   self._qlx_matchDemosJoinLead * 1000 if late else 0, player.steam_id,
                   os.path.join(self._demo_dir(), name))
        cap.pov = pov
        cap.played = True
        match.povs.append(pov)
        self.logger.debug("Slot %d armed for %s at seq %d%s.", player.id, match.match_id, pov.arm_seq,
                          " (joined late)" if late else "")
        minqlxtended.EVENT_DISPATCHERS["match_demo_started"].dispatch(player, pov.final_path)

    def _start_match(self, live):
        if self._match is not None:
            if self._match.live:
                self._end_match(flush=True)
            else:
                self._cancel_match()

        if not self._records() or not self._demo_dir():
            return

        self._missed_live = False
        game = self.game
        self._count += 1
        match = _Match(self._count, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
                       sanitise(game.map if game else "unknown"))
        match.live = live
        self._match = match
        if live:
            self._capture_guid(match)
        self._track_all(late=False)
        self.logger.info("Armed match %s on %s with %d player(s).", match.match_id, match.map, len(match.povs))

    def _cancel_match(self):
        match, self._match = self._match, None
        for pov in match.povs:
            cap = self._captures.get(pov.capture)
            if cap is not None and cap.pov is pov:
                cap.pov = None
        self.logger.info("Match %s was cancelled before it went live.", match.match_id)

    def _end_match(self, flush):
        match, self._match = self._match, None
        if match.guid:
            self._prev_guid = match.guid
        match.ended = True
        match.deadline = time.monotonic() + CLOSE_TIMEOUT

        for pov in match.povs:
            if pov.done:
                continue
            cap = self._captures.get(pov.capture)
            if cap is not None and cap.pov is pov:
                cap.pov = None

            status = minqlxtended.demo_status(pov.slot)
            if (flush and status.recording and status.path == pov.capture and pov.slot not in self._flushing
                    and minqlxtended.flush_demo(pov.slot)):
                self._flushing[pov.slot] = pov
            else:
                # Closed, or not flushed yet. _poll retries the flush.
                self._waiting.setdefault(pov.capture, []).append(pov)
            match.outstanding += 1

        if match.outstanding:
            self._closing.append(match)
        else:
            self._send_marker(match)

    def _send_marker(self, match):
        if match in self._closing:
            self._closing.remove(match)
        self._cutter.put(("marker", match.key, match.match_id))

    def _queue_pov(self, pov, raw, limit):
        pov.queued = True
        cap = self._captures.get(pov.capture)
        if cap is not None:
            cap.served = True
        self._cutter.put(("pov", {
            "complete": pov.match.ended,
            "key": pov.match.key, "raw": raw, "capture": pov.capture, "limit": limit,
            "final_path": pov.final_path, "arm_seq": pov.arm_seq, "join_lead_ms": pov.join_lead_ms,
            "slot": pov.slot, "steam_id": pov.steam_id, "guid": pov.match.guid}))

    def _pov_done(self, pov):
        pov.done = True
        match = pov.match
        if match.ended:
            match.outstanding -= 1
            if match.outstanding <= 0 and match in self._closing:
                self._send_marker(match)

    def _disposition(self, cap, whole):
        if not whole or self._qlx_matchDemosKeepCaptures or cap.keep or cap.requested or not self._records():
            return KEEP
        if cap.served:
            return SPENT
        if cap.saw_live and not cap.played:
            return SPECTATED
        return UNCLAIMED

    def _poll(self):
        self._track_all()

        for path, povs in self._waiting.items():
            for pov in list(povs):
                if pov.slot in self._flushing:
                    continue
                status = minqlxtended.demo_status(pov.slot)
                if status.recording and status.path == path and minqlxtended.flush_demo(pov.slot):
                    povs.remove(pov)
                    self._flushing[pov.slot] = pov

        match = self._match
        game = self.game
        if match is not None and not match.live and game is not None and game.state == "warmup":
            self._cancel_match()  # the countdown fell through

        if match is not None and match.scoreboard:
            level = minqlxtended.level
            if level.intermission_time:
                if level.time - level.intermission_time >= SCOREBOARD_MS:
                    self._end_match(flush=True)
            elif not level.intermission_queued:
                self._end_match(flush=True)

        now = time.monotonic()
        for match in list(self._closing):
            if now < match.deadline:
                continue
            self.logger.warning("Match %s still had %d demo(s) to come after %d s; publishing what arrived.",
                                match.match_id, match.outstanding, CLOSE_TIMEOUT)
            for pov in match.povs:
                if self._flushing.get(pov.slot) is pov:
                    del self._flushing[pov.slot]
                    self._abandoned.setdefault(pov.slot, []).append(pov.capture)
                elif pov in self._waiting.get(pov.capture, ()):
                    self._waiting[pov.capture].remove(pov)
                else:
                    continue
                cap = self._captures.get(pov.capture)
                if cap is not None:
                    cap.keep = True
                pov.done = True
            self._send_marker(match)

    @minqlxtended.hook("game_countdown")
    def handle_game_countdown(self):
        self._start_match(live=False)

    @minqlxtended.hook("game_start")
    def handle_game_start(self):
        match = self._match
        if match is None or match.scoreboard:
            self._start_match(live=True)
        elif not match.live:
            match.live = True
            self._capture_guid(match)
            self._track_all()

    @minqlxtended.hook("game_end")
    def handle_game_end(self, aborted):
        if self._match is not None:
            self._capture_guid(self._match)
            if aborted or not self._match.live:
                self._end_match(flush=True)
            else:
                self._match.scoreboard = True

    @minqlxtended.hook("map")
    def handle_map(self, mapname, factory):
        # Demo_CloseAll has just closed every capture.
        self._map_loaded = True
        self._missed_live = False
        minqlxtended.next_frame(self._map_done)()
        if self._match is not None:
            if self._match.live:
                self._end_match(flush=False)
            else:
                self._cancel_match()

    def _map_done(self):
        self._map_loaded = False

    @minqlxtended.hook("new_game")
    def handle_new_game(self):
        if self._map_loaded:
            self._map_loaded = False
            return

        # A map_restart. It ends a live match, and cancels one going back to warmup.
        self._missed_live = False
        match = self._match
        game = self.game
        if match is None:
            return
        if match.live:
            self._end_match(flush=True)
        elif game is not None and game.state == "warmup":
            self._cancel_match()

    @minqlxtended.hook("player_loaded")
    def handle_player_loaded(self, player):
        if self._match is not None:
            self._track(player)

    @minqlxtended.hook("team_switch")
    def handle_team_switch(self, player, old_team, new_team):
        if self._match is not None and new_team != minqlxtended.Team.SPECTATOR:
            self._track(player)

    @minqlxtended.hook("demo_flushed")
    def handle_demo_flushed(self, client_id, path, size, failed):
        abandoned = self._abandoned.get(client_id)
        if abandoned:
            # A late answer to a flush we gave up on. Answers come in order.
            stale = abandoned[0] if path is None else path.removesuffix(".part")
            if stale in abandoned:
                abandoned.remove(stale)
                return
        pov = self._flushing.get(client_id)
        if pov is None:
            return
        if path is not None and path != pov.capture + ".part":
            return  # a flush of another capture in this slot
        del self._flushing[client_id]

        if failed or path is None:
            self.logger.warning("Flushing slot %d for %s failed; keeping %s.", client_id, pov.match.match_id,
                                pov.capture)
            cap = self._captures.get(pov.capture)
            if cap is not None:
                cap.keep = True
        else:
            self._queue_pov(pov, path, size)
        self._pov_done(pov)

    @minqlxtended.hook("demo_finished")
    def handle_demo_finished(self, client_id, path, size, discarded, failed):
        cap = self._captures.get(path)
        if cap is None and path.endswith(".part"):
            cap = self._captures.get(path[:-5])
        if cap is None or cap.slot != client_id:
            return  # one we never tracked

        whole = not discarded and not failed
        # Flush answers come before the close, so any still owed for it are lost.
        if cap.path in self._abandoned.get(client_id, ()):
            self._abandoned[client_id] = [p for p in self._abandoned[client_id] if p != cap.path]

        pov = self._flushing.get(client_id)
        if pov is not None and pov.capture == cap.path:
            del self._flushing[client_id]
            self.logger.warning("Slot %d's flush for %s never came back; keeping %s.", client_id,
                                pov.match.match_id, cap.path)
            cap.keep = True
            self._pov_done(pov)

        povs = self._waiting.pop(cap.path, [])
        if cap.pov is not None:
            povs.append(cap.pov)
            cap.pov = None
        for pov in povs:
            if not whole:
                self.logger.warning("%s %s; nothing to cut for %s.", path,
                                    "held only a gamestate" if discarded else "failed in the writer",
                                    pov.match.match_id)
            elif pov.match.live:
                self._queue_pov(pov, path, -1)
            self._pov_done(pov)

        disposition = self._disposition(cap, whole)
        if disposition != KEEP or cap.served:
            self._cutter.put(("dispose", cap.path, disposition))
        del self._captures[cap.path]

        # A new gamestate opens the next capture straight away.
        if self._match is not None:
            try:
                player = self.player(client_id)
            except minqlxtended.NonexistentPlayerError:
                player = None
            if player is not None:
                self._track(player)

    def _finalized(self, match_id, paths):
        self.logger.info("Match %s published %d demo(s).", match_id, len(paths))
        minqlxtended.EVENT_DISPATCHERS["match_demos_finalized"].dispatch(match_id, paths)


class _Cutter(threading.Thread):
    """Does the file work off the game thread, one job at a time. A match's marker always
    comes after its POVs."""

    def __init__(self, logger, finalized):
        super().__init__(name="match_demos", daemon=True)
        self.logger = logger
        self.finalized = finalized
        self.jobs = queue.SimpleQueue()
        self.matches = {}   # match key -> [stage-1 result]
        self.captures = {}  # capture path -> [refs, failed, disposition or None]

    def put(self, job):
        self.jobs.put(job)

    def run(self):
        while (job := self.jobs.get()) is not None:
            try:
                getattr(self, "job_" + job[0])(*job[1:])
            except Exception:
                self.logger.exception("Error handling %s.", job[0])

    # Reference counts, so no capture is deleted before its POVs are published.

    def take(self, path):
        self.captures.setdefault(path, [0, False, None])[0] += 1

    def done(self, pov, ok):
        if not pov["released"]:
            pov["released"] = True
            self.release(pov["job"]["capture"], ok)

    def release(self, path, ok):
        entry = self.captures.get(path)
        if entry is None:
            return
        entry[0] -= 1
        entry[1] |= not ok
        self.settle(path, entry)

    def settle(self, path, entry):
        refs, failed, disposition = entry
        if refs > 0:
            return
        if disposition is None:
            if not failed:
                del self.captures[path]
            return
        del self.captures[path]
        if failed and disposition != KEEP:
            self.logger.warning("Keeping %s: a POV taken from it was not published.", path)
            return
        self.dispose(path, disposition)

    def job_dispose(self, path, disposition):
        entry = self.captures.get(path)
        if entry is None:
            self.dispose(path, disposition)
        else:
            entry[2] = disposition
            self.settle(path, entry)

    def dispose(self, path, disposition):
        if disposition == UNCLAIMED:
            try:
                scan = minqlxtended.demo_scan(path, 0)
            except OSError as e:
                self.logger.warning("Could not scan %s (%s); keeping it.", path, e)
                return
            if scan.gamestate_count != 1 or scan.live_ms >= 0 or scan.gamestate_live:
                return
        elif disposition not in (SPENT, SPECTATED):
            return
        try:
            os.remove(path)
        except OSError as e:
            self.logger.warning("Could not remove %s: %s", path, e)

    # Stage 1, per POV: from the countdown or a joiner's lead to the end of the capture.

    def job_pov(self, job):
        self.take(job["capture"])
        pov = {"job": job, "source": None, "first": -1, "last": -1, "live_ms": -1, "shipped": None,
               "released": False}
        self.matches.setdefault(job["key"], []).append(pov)
        slot, raw, limit = job["slot"], job["raw"], job["limit"]

        try:
            scan = minqlxtended.demo_scan(raw, job["arm_seq"], limit)
        except OSError as e:
            self.logger.warning("Slot %d: could not scan %s (%s); copying it whole.", slot, raw, e)
            return
        pov["live_ms"] = scan.live_ms
        if scan.gamestate_count != 1 or scan.arm_ms < 0 or scan.clock_resets_since_arm != 0:
            self.logger.warning("Slot %d: %s has %d gamestate(s), arm time %d and %d clock reset(s) after it; "
                                "copying it whole.", slot, raw, scan.gamestate_count, scan.arm_ms,
                                scan.clock_resets_since_arm)
            return

        # Pinned by sequence too, since an older clock's times can overlap the arm's.
        start_ms = scan.arm_ms
        start_seq = scan.arm_epoch_seq if scan.arm_epoch_seq >= 0 else job["arm_seq"]
        if job["join_lead_ms"]:
            start_ms -= job["join_lead_ms"]
            if scan.arm_epoch_first_ms >= 0:
                start_ms = max(start_ms, scan.arm_epoch_first_ms)

        stage = stage_path(job["final_path"], ".s1_")
        try:
            minqlxtended.demo_cut(raw, stage, start_ms, scan.last_ms, start_seq, limit)
            cut = minqlxtended.demo_scan(stage)
        except (OSError, ValueError) as e:
            self.logger.warning("Slot %d: stage 1 failed for %s (%s); copying it whole.", slot, raw, e)
            remove(stage)
            return
        if cut.first_ms < 0 or cut.gamestate_count != 1 or cut.clock_resets != 0:
            self.logger.warning("Slot %d: stage 1 of %s came out with %d gamestate(s) and %d clock reset(s); "
                                "copying it whole.", slot, raw, cut.gamestate_count, cut.clock_resets)
            remove(stage)
            return

        pov.update(source=stage, first=cut.first_ms, last=cut.last_ms)

    def job_drop(self, key, ok):
        for pov in self.matches.pop(key, ()):
            if pov["source"]:
                remove(pov["source"])
            self.done(pov, ok)

    # Stage 2, per match: POVs that lasted the whole match are cut to one window.

    def job_marker(self, key, match_id):
        povs = self.matches.pop(key, [])
        # A player who disconnects during intermission keeps their shorter
        # recording without shortening the scoreboard for everyone else.
        cuttable = [p for p in povs if p["source"] and p["job"]["complete"]]
        win_start = win_end = 0
        aligned = []
        if cuttable:
            earliest = min(p["first"] for p in cuttable)
            latest = max(p["last"] for p in cuttable)
            win_start = max(p["first"] for p in cuttable if p["first"] <= earliest + OUTLIER_WINDOW_MS)
            win_end = min(p["last"] for p in cuttable if p["last"] >= latest - OUTLIER_WINDOW_MS)
            aligned = [p for p in cuttable if p["first"] <= win_start and p["last"] >= win_end]

        if (len(aligned) < 2 or win_end - win_start < MIN_WINDOW_MS) and povs:
            self.logger.info("Match %s: %d of %d POV(s) cover [%d, %d]; publishing them as they are.",
                             match_id, len(aligned), len(povs), win_start, win_end)
            aligned = []

        published = []
        recut = {id(p) for p in aligned}
        for pov in povs:
            try:
                if id(pov) in recut and self.recut(pov, win_start, win_end) or self.publish(pov):
                    published.append(pov["job"]["final_path"])
            except Exception:
                self.logger.exception("Error publishing %s.", pov["job"]["final_path"])
                self.done(pov, False)

        shipped = {p["shipped"] for p in aligned if p["shipped"]}
        if len(shipped) > 1:
            self.logger.warning("Match %s was cut to [%d, %d] but shipped with ranges %s.", match_id,
                                win_start, win_end, sorted(shipped))
        if published:
            minqlxtended.next_frame(self.finalized)(match_id, published)

    def recut(self, pov, start_ms, end_ms):
        final = pov["job"]["final_path"]
        stage = stage_path(final, ".s2_")
        try:
            minqlxtended.demo_cut(pov["source"], stage, start_ms, end_ms)
            os.replace(stage, final)
        except (OSError, ValueError) as e:
            self.logger.warning("Stage 2 failed for %s (%s); publishing its stage-1 file.", final, e)
            remove(stage)
            return False
        remove(pov["source"])
        scan = self.index(pov)
        if scan is not None:
            pov["shipped"] = (scan.first_ms, scan.last_ms)
        self.done(pov, True)
        return True

    def publish(self, pov):
        job = pov["job"]
        final = job["final_path"]
        try:
            if pov["source"]:
                os.replace(pov["source"], final)
            else:
                copy_capture(job["raw"], job["limit"], final)
        except OSError as e:
            self.logger.warning("Could not publish %s: %s", final, e)
            if pov["source"]:
                remove(pov["source"])
            self.done(pov, False)
            return False
        self.index(pov)
        self.done(pov, True)
        return True

    def index(self, pov):
        """Writes index/<demo>.snaps.json."""
        job = pov["job"]
        final = job["final_path"]
        try:
            scan, rows = minqlxtended.demo_index(final)
        except OSError as e:
            self.logger.warning("No snapshot index for %s: %s", final, e)
            return None
        if scan.gamestate_count != 1 or scan.clock_resets != 0:
            self.logger.warning("No snapshot index for %s: %d gamestate(s), %d clock reset(s).", final,
                                scan.gamestate_count, scan.clock_resets)
            return scan

        head = [f'  "file": {json.dumps("demos/" + os.path.basename(final), ensure_ascii=False)},',
                f'  "client_num": {scan.client_num if scan.client_num >= 0 else job["slot"]},']
        if len(str(job["steam_id"])) == 17:
            head.append(f'  "steam_id64": "{job["steam_id"]}",')
        if job["guid"]:
            head.append(f'  "match_guid": "{job["guid"]}",')
        head += [f'  "first_server_time": {scan.first_ms},',
                 f'  "last_server_time": {scan.last_ms},',
                 f'  "game_start_server_time": {pov["live_ms"]},',
                 '  "index_framing": "with_header",']
        body = ",".join(f'\n    {{"t": {t}, "off": {off}, "len": {length}, "delta": {delta}}}'
                        for off, t, length, delta in rows)
        text = "{\n" + "\n".join(head) + '\n  "snapshots": [' + body + "\n  ]\n}\n"

        stem = os.path.basename(final).removesuffix(".dm_91")
        directory = os.path.join(os.path.dirname(final), "index")
        temp = os.path.join(directory, f".ix_{stem}.snaps.json")
        try:
            os.makedirs(directory, exist_ok=True)
            with open(temp, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(temp, os.path.join(directory, stem + ".snaps.json"))
        except OSError as e:
            self.logger.warning("Could not write the snapshot index for %s: %s", final, e)
            remove(temp)
        return scan

    def job_sweep(self, demo_dir):
        """Moves stage files left by a run that died into recovered/."""
        cutoff = time.time() - STALE_AGE
        recovered = os.path.join(demo_dir, "recovered")
        moved = 0
        for directory in (demo_dir, os.path.join(demo_dir, "index")):
            try:
                entries = list(os.scandir(directory))
            except OSError:
                continue
            for entry in entries:
                if not entry.name.startswith((".ix_", *STAGE_PREFIXES)):
                    continue
                try:
                    if not entry.is_file(follow_symlinks=False) or entry.stat(follow_symlinks=False).st_mtime > cutoff:
                        continue
                    if entry.name.startswith(".ix_"):
                        os.remove(entry.path)
                    elif entry.name.startswith(STAGE_PREFIXES):
                        os.makedirs(recovered, exist_ok=True)
                        os.replace(entry.path, os.path.join(recovered, entry.name[1:]))
                        moved += 1
                except OSError as e:
                    self.logger.warning("Could not clear up %s: %s", entry.path, e)
        if moved:
            self.logger.info("Moved %d demo(s) left part-cut by an earlier run to %s.", moved, recovered)


def stage_path(final_path, prefix):
    """A hidden file beside final_path, on the same filesystem for the rename."""
    directory, name = os.path.split(final_path)
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, prefix + name)


def remove(path):
    try:
        os.remove(path)
    except OSError:
        pass


def copy_capture(raw, limit, final_path):
    """Copies a capture, or its first limit bytes plus an end marker."""
    try:
        src = open(raw, "rb")
    except FileNotFoundError:
        if not raw.endswith(".part"):
            raise
        src = open(raw[:-5], "rb")  # closed and renamed since it was flushed
    temp = stage_path(final_path, ".cp_")
    try:
        with src, open(temp, "wb") as dst:
            left = limit
            while left != 0:
                chunk = src.read(256 * 1024 if left < 0 else min(left, 256 * 1024))
                if not chunk:
                    if left > 0:
                        raise OSError(f"{raw} is shorter than the {limit} bytes the writer reported")
                    break
                dst.write(chunk)
                if left > 0:
                    left -= len(chunk)
            if limit >= 0:
                dst.write(DEMO_EOF)
        os.replace(temp, final_path)
    except OSError:
        remove(temp)
        raise
