"""The map grids published in Oldgrowth (scripts/gen/map_grids.py): height levels from the physics surface, the
vision blocker cells, deterministic gzip. numpy runs on the owner's PC; CI has none, so these skip there."""
import gzip
import os
import sys

import pytest

np = pytest.importorskip("numpy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "gen"))

import map_grids as mg  # noqa: E402

GRID = {"w": 4, "h": 3, "min_x": 0.0, "min_y": 0.0, "edge": 64.0}


def test_a_flat_square_raises_the_cells_under_it():
    # two triangles covering x 0..128, y 0..128 at z 256: the 2 x 2 cells under it, nothing elsewhere
    verts = np.array([[0, 0, 256], [128, 0, 256], [128, 128, 256], [0, 128, 256]], dtype=float)
    tris = np.array([[0, 1, 2], [0, 2, 3]])
    z = mg.rasterize_max_z(verts, tris, GRID)
    assert np.isfinite(z[:2, :2]).all() and (z[:2, :2] == 256).all() and not np.isfinite(z[2:, :]).any()


def test_a_level_starts_at_the_games_border_not_at_the_nearest_step():
    # server.dll and scripts/height_levels.txt: 96, 224, 352, 480; a slope at 64..95 is still the lower level
    z = np.zeros((10, 10))
    z[0, :8] = [64, 95.999, 96, 192, 223.999, 224, 352, 480]
    assert mg.levels(z)[0][0, :8].tolist() == [0, 0, 1, 1, 1, 2, 3, 4]
    old_map = mg.levels(z + 128)                                 # before 7.27 the river lies at 128
    assert old_map[1] == 128 and old_map[0][0, :8].tolist() == [0, 0, 1, 1, 1, 2, 3, 4]


def test_levels_count_128_steps_from_the_river():
    z = np.full((10, 10), 128.0)
    z[0, :5] = 384.0
    z[1, 0] = -np.inf
    lv, z_river = mg.levels(z)
    assert z_river == 128 and lv[5, 5] == 0 and lv[0, 0] == 2
    assert lv[1, 0] == 0                                         # no ground is level 0, as in the game
    z[0, 0] = 99999.0
    assert mg.levels(z)[0][0, 0] == mg.MAX_LEVEL - 1             # 31 borders from 0, the river is the first
    with pytest.raises(ValueError, match="no ground"):
        mg.levels(np.full((2, 2), -np.inf))


def test_the_height_is_the_games_map_then_the_physics_surface_then_none():
    # 7.42a-v2 x 8480, y -3168: a raised platform in dota.vhcg, a hole in the physics surface
    head = {"cell": 128.0, "w": 2, "h": 1, "s": 5, "x0": 0.0, "y0": 0.0}
    vhcg = head, [(128.0, 400.0, 0), (-16384.0, -16384.0, 0)], []
    zmax = np.array([[10.0, 10.0, 256.0, -np.inf]])
    z = mg.ground_heights(vhcg, zmax, {**GRID, "h": 1})
    assert z.tolist() == [[128.0, 128.0, 256.0 + mg.TOL, -np.inf]]


@pytest.mark.parametrize("noise", [-0.0003, -1e-9, 0.0, 1e-9, 0.0001])
def test_a_physics_height_on_a_border_takes_the_upper_level_whatever_the_noise(noise):
    # 7.42-v3 -> 7.42a-v2: the same ground came out 0.0003 lower or higher, so cells on a border changed their level
    z = np.zeros((10, 10))
    z[0, 0], z[0, 1], z[0, 2], z[0, 3] = 96 + noise, 224 + noise, 95.9, 223.9
    empty = {"cell": 128.0, "w": 5, "h": 5, "s": 5, "x0": 0.0, "y0": 0.0}, [(-16384.0, -16384.0, 0)] * 25, []
    lv, z_river = mg.levels(mg.ground_heights(empty, z, {**GRID, "w": 10, "h": 10}))
    assert z_river == 0 and lv[0, :4].tolist() == [1, 2, 0, 1]


@pytest.mark.parametrize("shift", [-0.001, 0.0, 0.001])
def test_a_cell_centre_on_a_wall_takes_the_top_whatever_the_noise(shift):
    # the wall runs through the centre column x = 96: ground at 136 to its left, at 320 to its right
    x = 96 + shift
    verts = np.array([[0, 0, 136], [x, 0, 136], [x, 192, 136], [0, 192, 136],
                      [x, 0, 320], [256, 0, 320], [256, 192, 320], [x, 192, 320]], dtype=float)
    tris = np.array([[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [1, 4, 7], [1, 7, 2]])
    assert np.allclose(mg.rasterize_max_z(verts, tris, GRID), [[136, 320, 320, 320]] * 3)


def test_a_steep_triangle_is_not_extrapolated_past_its_edge():
    # 0.02 wide and 300 high, its top edge 0.005 short of the centre x = 96: the height stays the triangle's own
    verts = np.array([[95.975, 0, 0], [95.995, 0, 300], [95.995, 192, 300], [95.975, 192, 0]], dtype=float)
    z = mg.rasterize_max_z(verts, np.array([[0, 1, 2], [0, 2, 3]]), GRID)
    assert z[:, 1].max() == pytest.approx(300) and not np.isfinite(z[:, [0, 2, 3]]).any()


def test_a_blocker_node_marks_its_cell_only_from_default_ents():
    ents = [{"classname": "ent_fow_blocker_node", "_lump": "default_ents", "origin": [70.0, 130.0, 0.0]},
            {"classname": "ent_fow_blocker_node", "_lump": "world_layer_x", "origin": [10.0, 10.0, 0.0]},
            {"classname": "ent_dota_tree", "_lump": "default_ents", "origin": "200 10 0"}]
    fow = mg.fow_grid(ents, GRID)
    assert fow.sum() == 1 and fow[2, 1] == 1                     # row = y / 64, column = x / 64


def test_the_gzip_is_the_same_bytes_every_time(tmp_path):
    a, b = str(tmp_path / "a.gz"), str(tmp_path / "b.gz")
    mg._write_gz(a, b"cells")
    mg._write_gz(b, b"cells")
    with open(a, "rb") as fa, open(b, "rb") as fb:
        assert fa.read() == fb.read()
    assert gzip.decompress(open(a, "rb").read()) == b"cells"
