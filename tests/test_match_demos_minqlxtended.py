"""Exercise the bundled match archive hooks without a running Quake server."""
import importlib.util
import sys
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest


@pytest.fixture
def demos(monkeypatch):
    engine = SimpleNamespace(
        Plugin=object, EventDispatcher=object,
        hook=lambda name: lambda handler: handler,
        setting=lambda name, default, **kwargs: default,
        next_frame=lambda handler: handler,
        level=SimpleNamespace(time=1000, intermission_queued=1000, intermission_time=0),
        demo_status=lambda slot: SimpleNamespace(recording=True, path="player.dm_91"),
        flush_demo=Mock(return_value=True),
        CS_MATCH_GUID=1, configstring=lambda key: "",
    )
    monkeypatch.setitem(sys.modules, "minqlxtended", engine)
    spec = importlib.util.spec_from_file_location(
        "match_demos", "ql-assets/data/minqlxtended-plugins/match_demos.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    plugin = module.match_demos
    monkeypatch.setattr(plugin, "players", lambda self: [], raising=False)
    monkeypatch.setattr(plugin, "game", None, raising=False)
    monkeypatch.setattr(plugin, "logger", Mock(), raising=False)
    monkeypatch.setattr(plugin, "repeat", Mock(), raising=False)
    monkeypatch.setattr(plugin, "get_cvar", lambda self, key, *args: {
        "sv_demoRecord": 1, "fs_homepath": "/game"}.get(key), raising=False)
    engine.EVENT_DISPATCHERS = MockDispatchers()
    monkeypatch.setattr(module._Cutter, "start", lambda self: None)
    recorder = plugin()
    recorder.handle_game_start()
    match = recorder._match
    cap = module._Capture(1, "player.dm_91")
    cap.pov = module._Pov(match, 1, cap.path, 42, 0, 123, "final.dm_91")
    match.povs.append(cap.pov)
    recorder._captures[cap.path] = cap
    return recorder, engine


class MockDispatchers(dict):
    def add_dispatcher(self, dispatcher):
        self[dispatcher.name] = dispatcher


def test_flush_ten_seconds_after_scoreboard_appears(demos):
    recorder, engine = demos
    recorder.handle_game_end(False)
    recorder._poll()
    engine.level.intermission_time = 2500
    engine.level.time = 12499
    recorder._poll()
    engine.flush_demo.assert_not_called()
    engine.level.time = 12500
    recorder._poll()
    recorder._poll()
    engine.flush_demo.assert_called_once_with(1)
    recorder.handle_demo_flushed(1, "player.dm_91.part", 12345, False)
    jobs = recorder._cutter.jobs
    assert jobs.get_nowait()[0] == "sweep"
    kind, job = jobs.get_nowait()
    assert kind == "pov" and job["complete"] and job["limit"] == 12345
    assert jobs.get_nowait()[0] == "marker"


@pytest.mark.parametrize("boundary", ["abort", "restart", "map", "countdown"])
def test_early_boundary_ends_pending_capture(demos, boundary):
    recorder, engine = demos
    old = recorder._match
    recorder.handle_game_end(boundary == "abort")
    if boundary == "restart":
        recorder.handle_new_game()
    elif boundary == "map":
        recorder.handle_map("campgrounds", "ca")
    elif boundary == "countdown":
        recorder.handle_game_countdown()
    assert old.ended
    assert recorder._match is not old
    if boundary == "map":
        engine.flush_demo.assert_not_called()
        assert recorder._waiting["player.dm_91"] == old.povs
    else:
        engine.flush_demo.assert_called_once_with(1)


def test_early_disconnect_does_not_shorten_other_scoreboards(demos):
    recorder, engine = demos
    recorder.handle_game_end(False)
    recorder.player = lambda slot: None
    recorder.handle_demo_finished(1, "player.dm_91", 400, False, False)
    cutter = recorder._cutter
    cutter.jobs.get_nowait()  # sweep
    _, job = cutter.jobs.get_nowait()
    assert not job["complete"]
    early, full, other = [
        dict(job=entry, source="stage", first=0, last=end, shipped=None)
        for entry, end in [(job, 51000), (dict(job, complete=True), 60000),
                           (dict(job, complete=True), 60010)]
    ]
    cutter.matches[1] = [early, full, other]
    cutter.recut = Mock(return_value=True)
    cutter.publish = Mock(return_value=True)
    cutter.finalized = Mock()
    cutter.job_marker(1, "match")
    cutter.publish.assert_called_once_with(early)
    assert cutter.recut.call_args_list == [call(full, 0, 60000), call(other, 0, 60000)]
