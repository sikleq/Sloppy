"""The map scripts that delete or move files (test audit 2026-12-19: no test touched them).
capture_map.Camera.shot removes the game's screenshot it took — only that one; map_history.cmd_download moves a
downloaded dota.vpk into work/maps/<sha1>.vpk, skips the maps it has and leaves nothing for a failed download."""
import json
import os
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "gen"))


def test_a_shot_removes_only_the_screenshot_it_took(tmp_path, monkeypatch):
    pytest.importorskip("numpy")
    Image = pytest.importorskip("PIL.Image")
    import capture_map as cm
    monkeypatch.setattr(cm, "SHOTS", str(tmp_path))
    monkeypatch.setattr(cm.time, "sleep", lambda s: None)
    old = tmp_path / "older.tga"
    Image.new("RGB", (4, 4), (9, 9, 9)).save(old)                   # the player's own screenshot from before

    class Console:
        def run(self, cmd, wait):
            if cmd == "screenshot":
                Image.new("RGB", (4, 4), (200, 10, 10)).save(tmp_path / "new.tga")

        def pump(self, s):
            pass
    cam = cm.Camera.__new__(cm.Camera)
    cam.c, cam.settle, cam.goto = Console(), 0, lambda x, y: None
    im = cam.shot(0, 0)
    assert im.getpixel((0, 0)) == (200, 10, 10)
    assert old.exists() and not (tmp_path / "new.tga").exists()


def _download(tmp_path, monkeypatch, maps, served):
    """Run cmd_download with a fake DepotDownloader that serves `served` {manifest: bytes}."""
    import map_history as mh
    (tmp_path / "map_history.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(mh, "patch_maps", lambda hist: maps)
    monkeypatch.setattr(mh.time, "sleep", lambda s: None)
    calls = []

    def dd(argv, cwd):
        mid, out = argv[1], argv[5]
        calls.append(mid)
        if mid in served:
            got = os.path.join(out, *mh.MAP_FILE.split("\\"))
            os.makedirs(os.path.dirname(got), exist_ok=True)
            Path(got).write_bytes(served[mid])
        return types.SimpleNamespace(stdout="", stderr="")
    monkeypatch.setattr(mh, "_dd", dd)
    mh.cmd_download(types.SimpleNamespace(work=str(tmp_path), start="7.38", pause=0))
    return calls


def test_download_moves_the_map_skips_what_it_has_and_keeps_nothing_failed(tmp_path, monkeypatch):
    maps = {"7.40": {"sha1": "aaa", "manifest": "m1"}, "7.41": {"sha1": "bbb", "manifest": "m2"},
            "7.42": {"sha1": "ccc", "manifest": "m3"}}
    (tmp_path / "maps").mkdir()
    (tmp_path / "maps" / "aaa.vpk").write_bytes(b"have")
    calls = _download(tmp_path, monkeypatch, maps, {"m2": b"vpk-bbb"})
    assert calls == ["m2", "m3"]                                     # aaa is there already: no new Steam login
    assert (tmp_path / "maps" / "aaa.vpk").read_bytes() == b"have"
    assert (tmp_path / "maps" / "bbb.vpk").read_bytes() == b"vpk-bbb"
    assert not (tmp_path / "maps" / "ccc.vpk").exists()              # m3 served nothing
    assert json.loads((tmp_path / "patch_maps.json").read_text(encoding="utf-8")) == maps
