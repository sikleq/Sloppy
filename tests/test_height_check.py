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
        hc.require_known("7.99", found, [])


def test_cells_nobody_walks_on_are_not_compared_and_nothing_to_compare_is_an_error():
    walkable = ALL.copy()
    walkable[:, 8:10] = walkable[:, 12:14] = False
    assert _gaps(np.round(Z / 128).astype(np.uint8), walkable) == []
    with pytest.raises(ValueError, match="nothing was compared"):
        _gaps(mg.levels(Z)[0], ~ALL)


def test_only_the_listed_cells_pass():
    a, b = [96, 32, 0, 1], [160, 32, 0, 1]
    groups = [{"maps": ["7.98"], "cells": [a]}]
    hc.require_known("7.98", [a], groups)
    hc.require_known("7.99", [a], groups)                        # a new file of the same terrain
    hc.require_known("7.99", [], groups)
    for ver, found in (("7.98", [a, b]), ("7.98", []), ("7.98", [b]), ("7.99", [a, b])):
        with pytest.raises(ValueError, match="--accept-gaps " + ver):
            hc.require_known(ver, found, groups)


def test_accepted_gaps_are_saved_and_read_back(tmp_path):
    path = str(tmp_path / "gaps.json")
    cells = [[96, 32, 0, 1]]
    groups = hc.with_map(hc.with_map(hc.with_map([], "7.98", cells), "7.99", cells), "7.97", [[1, 1, 0, 2]])
    hc.save_known(groups, path)
    assert hc.load_known(path) == [{"maps": ["7.97"], "cells": [[1, 1, 0, 2]]}, {"maps": ["7.98", "7.99"], "cells": cells}]
    assert hc.with_map(hc.load_known(path), "7.97", []) == [{"maps": ["7.98", "7.99"], "cells": cells}]
    assert os.listdir(tmp_path) == ["gaps.json"]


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
    monkeypatch.setattr(hc, "load_known", lambda path=None: [])
    args = (str(tmp_path / "store"), str(tmp_path), "7.99", {"map_sha1": "abcdefgh"})
    monkeypatch.setattr(mg, "_steps", lambda z: np.round(z / 128))                    # the old rule
    with pytest.raises(ValueError, match="Nothing written"):
        mg.publish(*args)
    assert os.listdir(vdir) == []
    monkeypatch.undo()


def test_the_list_of_known_gaps_is_well_formed():
    groups = hc.load_known()
    maps = [m for g in groups for m in g["maps"]]
    assert len(maps) == len(set(maps)) and all(g["cells"] for g in groups)
    assert all(len(c) == 4 and c[2] != c[3] for g in groups for c in g["cells"])
    assert max(len(g["cells"]) for g in groups) < 60                                   # hundreds = a rule, not platforms
