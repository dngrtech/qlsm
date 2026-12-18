# minqlxtended plugin baseline

Vendored from [tjone270/minqlxtended-plugins](https://github.com/tjone270/minqlxtended-plugins)
at commit `d93a3ce758bac650ad1b00ff4850f06873c914a9` ("plugins v1.0.0").

These files are synced to every minqlxtended host by `setup_host.yml` and
backfilled into each instance's plugin directory by `add_qlds_instance.yml`.
Anything here is available to an instance whether or not a preset ships it.

## QLSM's own plugins

The manifest marks the eight QLSM ports below with `"origin": "qlsm"`.
Their minqlx originals live in `ql-assets/data/minqlx-plugins/`.

| File | Notes |
|---|---|
| `serverchecker.py` | Hard dependency of live status: writes `minqlx:server_status:<port>`, which `ui/task_logic/service_runtime.py` reads. Never pickable — a `SYSTEM_PLUGIN`, backfilled into every instance. |
| `myFun.py` | Sound-trigger plugin. Keeps its `minqlx:myFun:*` Redis keys and its Steam Workshop item titles verbatim; both are matched by exact string. |
| `specqueue.py` | Spectator queue. Ported from the `minqlx-plugins/` copy, **not** the default preset's copy — see the warning below. |
| `player_info.py` | Does **not** carry the iouonegirl abstract base across. That base installs itself at import by downloading from a minqlx plugin repository; the one helper this plugin used from it is inlined. |
| `commands.py` | `!plugins` / `!lc`. Unrelated to upstream's `votecommands.py`, which adds `/pass` and `/veto`. |
| `reset_acc.py` | Needs no engine patch here — `gclient_t` is writable memory. On minqlxtended v1.0.2+ that includes the per-weapon WEAPONS arrays too (`shots_fired`/`shots_hit` gained a real setter), so the end-of-match weapon breakdown resets along with the aggregate accuracy. |
| `lgacc.py` | Private per-life LG accuracy after each kill/death (`!lgacc`, `!lgacc enemy`). Read-only: reads the per-weapon `shots_fired`/`shots_hit` arrays at the LG index and never resets them. |
| `suppress_join_msg.py` | Suppresses the "joined the battle" centre-print. |

The default minqlxtended preset carries every baseline plugin except
`serverchecker.py`, which QLSM manages for each instance.

> ⚠️ **Port from `ql-assets/data/minqlx-plugins/`, never from a preset's `scripts/`.**
> The two copies of `specqueue.py` on the minqlx side have diverged, and the preset copy
> is the broken one: its AFK sweep is dedented out of its `elif`, so it moves every
> player to spectator on every pass. `tests/test_default_minqlxtended_preset.py` pins
> the minqlxtended preset copies to the baseline so this cannot recur here.

## Locally patched upstream files

Eleven files here started as upstream and now carry QLSM patches. They keep
`"origin": "upstream"` — that field records **lineage**, not whether the bytes still
match, and `tests/test_minqlxtended_plugin_baseline.py` asserts all 34 upstream
filenames are marked that way. So the manifest cannot tell you which files diverge, and
this table is the only record. **Keep it current when patching another one.**

Every patch below is re-applied by hand when re-vendoring: pull upstream's new copy,
diff it against ours, and reapply. None of them is large.

| File | Local change |
|---|---|
| `match_demos.py` | Adapted from [3780c313](https://github.com/tjone270/minqlxtended-plugins/blob/3780c31303d0c3bbbda768218fd723a26e89aa89/match_demos.py) for v1.1.1. Preserve QLSM’s ten-second intermission window and separate early disconnects when updating. Later multi-POV revisions require a newer engine API. |
| `branding.py` | `qlx_brandingMapCredit` defaults to `0` instead of upstream's `1`. |
| `aliases.py` | `cmd_setnoaliases` returns `Return.STOP_ALL` on a failed identifier resolve, matching `cmd_alias`, instead of a bare `return`. |
| `balance.py` | Four fixes: bounded roster re-fetch (`MAX_REFETCH`); server-wide cooldown on the four commands that hit the ratings API (`COMMAND_COOLDOWN`); `self.game` None-guards on the nine sites that read `type_short`/`state`; per-player re-resolve in `execute_suggestion`'s delayed stat restore. |
| `ban.py` | Ban ids come from an atomic `INCR` (seeded via `SETNX` from the existing count) rather than a `zcard` read outside the pipeline. |
| `dictionary.py` | Per-player `DEFINE_COOLDOWN` before `!define` forks its HTTP worker. |
| `infectedmm.py` | The delayed warmup callback re-checks gametype and `_loaded` before adding the mastermind bot. |
| `leaverban.py` | `handle_game_start` filters bots out of `players_start`, matching the rest of the file. |
| `motd.py` | Adopts the MOTD minqlx's `motd.py` stored under the full `fs_homepath` (upstream keys on its basename), seeds the MOTD from `qlx_motd1`..`qlx_motd10` when none is stored, and adds `!reloadmotd`. Without this a server moved from minqlx comes back with no MOTD. |
| `names.py` | v1.1.0: maintain accepted client baselines, check enforcement eligibility on every restore, lazily hydrate reloaded online players, and bound synchronous self-assignment guards. |
| `vpnblock.py` | `_update_cache`'s four messages go through `_msg_next_frame` instead of calling `self.msg()` from the worker thread. |

All but `match_demos.py`, `branding.py`, `motd.py` and `names.py` came from the review recorded in
`docs/findings/2026-08-27-minqlxtended-upstream-plugin-review.md`. The other 23 upstream
files are byte-identical to the pinned commit.

> The copies in `configs/presets/_builtin/default-minqlxtended/scripts/` must be updated
> alongside these. `test_preset_scripts_match_the_baseline_ports` only pins the six QLSM
> ports. `tests/test_builtin_preset_plugin_drift.py` additionally checks all shared
> upstream and QLSM plugin copies for byte-identical content.

## Re-vendoring against a newer upstream

    git clone https://github.com/tjone270/minqlxtended-plugins.git
    cd minqlxtended-plugins && git checkout <new-commit>
    cp *.py LICENSE <this-directory>/

Then bump `UPSTREAM_COMMIT` in `tests/test_minqlxtended_plugin_baseline.py`,
re-port `serverchecker.py` if the engine API moved, and regenerate the manifest.

## Regenerating manifest.json

Run from the repository root:

    python3 scripts/gen_plugin_manifest.py

It preserves each file's existing `origin`, defaulting new files to `upstream`.
