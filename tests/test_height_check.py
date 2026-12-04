"""The elev grid is checked against the game when it is made (scripts/gen/height_check.py; the owner 2026-12-04: wrong levels
stood in Oldgrowth from October until a ward's vision came out wrong). numpy runs on the owner's PC; CI has none."""
import json
import os
import sys

import pytest

np = pytest.importorskip("numpy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "gen"))

import height_check as hc  # noqa: E402
import map_grids as mg  # noqa: E402

GAME_FILE = '"height"\r\n{\r\n\t"0"\t"96"\r\n\t"1"\t"224"\r\n\t"2"\t"352"\r\n\t"3"\t"480"\r\n}\r\n\t'
WORLD = [{"classname": "worldspawn", "_dotatilegrid_minheight": "0", "_dotatilegrid_stepheight": "128"}]
# one row of ten flat 128-unit cells of dota.vhcg: river, two slopes the rounding got wrong, each level's ground
HEIGHTS = [0, 0, 0, 0, 80.0, 128.0, 200.0, 256.0, 384.0, 512.0]
GRID = {"w": 20, "h": 2, "min_x": 0.0, "min_y": 0.0, "edge": 64}
VHCG = ({"cell": 128.0, "w": 10, "h": 1, "s": 5, "x0": 0.0, "y0": 0.0}, [(h, -16384.0, 0) for h in HEIGHTS], [])
Z = np.repeat(np.repeat(np.array([HEIGHTS], dtype=float), 2, 0), 2, 1)
ALL = np.ones(Z.shape, bool)


def _gaps(elev, walkable=ALL):
    return hc.gaps(elev, walkable, GRID, 0.0, VHCG, mg.BORDER, mg.STEP)


def test_the_grids_rule_gives_the_games_levels():
    assert _gaps(mg.levels(Z)[0]) == []


def test_the_old_rounding_to_the_nearest_128_is_stopped():
    found = _gaps(np.round(Z / 128).astype(np.uint8))
    assert {tuple(c[2:]) for c in found} == {(1, 0), (2, 1)} and len(found) == 8       # the slopes at 80 and 200
    with pytest.raises(ValueError, match="8 walkable cells have another height level"):
        hc.require_game_levels("7.99", np.round(Z / 128).astype(np.uint8), ALL, GRID, 0.0, VHCG, mg.BORDER, mg.STEP)


def test_cells_nobody_walks_on_are_not_compared_and_nothing_to_compare_is_an_error():
    walkable = ALL.copy()
    walkable[:, 8:10] = walkable[:, 12:14] = False
    assert _gaps(np.round(Z / 128).astype(np.uint8), walkable) == []
    with pytest.raises(ValueError, match="nothing was compared"):
        _gaps(mg.levels(Z)[0], ~ALL)


def test_the_physics_surface_may_differ_on_a_platform_not_on_the_whole_map():
    elev, args = mg.levels(Z)[0], (0.0, mg.BORDER, mg.STEP)
    hole = Z.copy()
    hole[0, 16:18] = -np.inf
    assert hc.require_like_physics("7.99", elev, ALL, hole, *args, limit=2) == 2
    with pytest.raises(ValueError, match="one of them is read wrong"):
        hc.require_like_physics("7.99", elev, ALL, Z[:, ::-1], *args, limit=2)


def test_the_borders_come_from_the_games_file_and_a_change_is_an_error():
    assert hc.parse_borders(GAME_FILE) == [96, 224, 352, 480]
    hc.require_borders(hc.parse_borders(GAME_FILE), mg.BORDER, mg.STEP, WORLD)
    with pytest.raises(ValueError, match="changed"):
        hc.require_borders(hc.parse_borders(GAME_FILE.replace("224", "225")), mg.BORDER, mg.STEP, WORLD)
    for bad in ("", '"height"\n{\n}\n', GAME_FILE.replace('"1"', '"5"'), GAME_FILE.replace("224", "90")):
        with pytest.raises(ValueError, match="height_levels"):
            hc.parse_borders(bad)


def test_a_map_with_another_step_or_without_the_keys_is_an_error():
    borders = hc.parse_borders(GAME_FILE)
    with pytest.raises(ValueError, match="min / step"):
        hc.require_borders(borders, mg.BORDER, mg.STEP, [{**WORLD[0], "_dotatilegrid_stepheight": "64"}])
    with pytest.raises(ValueError, match="no _dotatilegrid"):
        hc.require_borders(borders, mg.BORDER, mg.STEP, [{"classname": "worldspawn"}])


def test_no_game_means_an_error_not_a_default(tmp_path, monkeypatch):
    pytest.importorskip("vpk")
    monkeypatch.setenv("DOTA_PATH", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="DOTA_PATH"):
        hc.game_borders()


def test_a_wrong_grid_is_not_written(tmp_path, monkeypatch):
    # publish() itself: the check stands before the first file is written
    (tmp_path / "store" / "ents").mkdir(parents=True)
    vdir = tmp_path / "versions" / "7.99"
    vdir.mkdir(parents=True)
    with mg.gzip.open(tmp_path / "store" / "ents" / "abcdefgh.json.gz", "wt", encoding="utf-8") as f:
        json.dump(WORLD, f)
    monkeypatch.setattr(mg, "gridnav", lambda vpk, tmp: (bytes([1]) * Z.size, GRID))
    monkeypatch.setattr(mg, "physics_mesh", lambda vpk, tmp: (None, None))
    monkeypatch.setattr(mg, "rasterize_max_z", lambda verts, tris, grid: Z)
    monkeypatch.setattr(mg.heightmap, "extract", lambda vpk, out: None)
    monkeypatch.setattr(mg.heightmap, "load", lambda path: VHCG)
    monkeypatch.setattr(hc, "game_borders", lambda: hc.parse_borders(GAME_FILE))
    args = (str(tmp_path / "store"), str(tmp_path), "7.99", {"map_sha1": "abcdefgh"})
    monkeypatch.setattr(mg, "_steps", lambda z: np.round(z / 128))                    # the old rule
    with pytest.raises(ValueError, match="Nothing written"):
        mg.publish(*args)
    assert os.listdir(vdir) == []
    monkeypatch.undo()
