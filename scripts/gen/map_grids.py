"""Three cell grids of every map file in the history -> Oldgrowth versions/<patch>/ (the owner 2026-10-07: publish
the walkable, height and vision-blocker grids of all 65 map files as raw data):

  gridnav.bin.gz  maps/dota.gnv's cells as they are (bit 0 walkable, bit 4 no wards, 20 = the void beyond the map)
  elev.bin.gz     the vision level of each cell, as the game counts it: the ground height of maps/dota.vhcg at the cell's
                  centre; where that has none, the top of the map's physics surface (the "physics_group" mesh of
                  maps/dota/world_physics.vmdl_c, legacy maps world_physics.vphys_c); where neither has any, level 0.
                  level = how many of the game's borders 96, 224, 352, ... above z_river the ground reaches (BORDER);
                  z_river = the lowest 128-step layer holding >= 1 % of the cells with ground. No "no ground" value: the
                  game has none (until 2026-12-04 it was 255 here)
  fow.bin.gz      1 in the cell of every ent_fow_blocker_node of the default_ents lump, else 0 (raw data only: the
                  Terrain pages never draw vision)

uint8, row-major, row 0 = the grid's min_y, w x h. Each map file has its own grid (the gnv header; 64-unit cells:
before 7.33 260 x 260 from (-8320, -8320), since 7.33 320 x 328 from (-10240, -10752)), written into info.json:
"grid": {"w", "h", "min_x", "min_y", "edge": 64, "z_river"}. Sources: the map store (~/Oldgrowth/store:
maps/<sha1>.vpk, ents/<sha8>.json.gz). gzip without a name or time, so a re-run that finds the same cells writes the
same bytes.

Before anything is written the levels are checked against the game's own (height_check.py).

    python scripts/gen/map_grids.py [--store ~/Oldgrowth/store] [--og ~/Oldgrowth] [patch ...]
"""
import argparse
import gzip
import io
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

import height_check
import heightmap
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))   # repo root
from patch.atomic_write import atomic_open  # noqa: E402

EDGE = 64.0
STEP = 128.0
# The game lifts a cell to the next vision level at 0.75 of a step: 96, 224, 352, 480, ... — not at the nearest 128 (until
# 2026-12-04 this file rounded, so slopes stood a level too high). server.dll: 0.75 * stepheight + k * stepheight of the
# map's worldspawn (_dotatilegrid_*; step 128 from 0 in all 70 map files), level = the borders not above the ground, at
# most 31 (the map's maxheight is only used for a warning). Older servers read scripts/height_levels.txt: the same 96 /
# 224 / 352 / 480 since 2015. Maps before 7.27 lie a whole step higher (river at 128), so the borders above z_river are
# the same. The code was read in build 7007; the 0.75 also in 7.41 and 5711, the source of the height only in 7007.
BORDER, MAX_LEVEL = 0.75 * STEP, 31
# The map compiler moves the physics surface's vertices by ~0.001 units from file to file on ground nobody touched: 29
# cells of 7.42a-v2 differed from 7.42-v3 though dota.vhcg had not moved (2026-12-04). Within TOL of an edge a point
# belongs to the triangle (so the top of a wall always wins), and a physics height is lifted by TOL before it is compared
# with a border. Heights of dota.vhcg are compared as they are.
TOL = 0.01
_PHYSICS = ("maps/dota/world_physics.vmdl_c", "maps/dota/world_physics.vphys_c")


def _cli():
    path = os.environ.get("S2V_CLI", "")
    if not path or not os.path.exists(path):
        sys.exit("Set S2V_CLI to Source2Viewer-CLI.exe (https://github.com/ValveResourceFormat/ValveResourceFormat)")
    return path


def gridnav(vpk, tmp):
    """(cell bytes, grid) of a map's maps/dota.gnv — size and origin from its header."""
    subprocess.run([_cli(), "-i", vpk, "-o", tmp, "--vpk_filepath", "maps/dota.gnv"], check=True, capture_output=True)
    with open(os.path.join(tmp, "maps", "dota.gnv"), "rb") as f:
        raw = f.read()
    cell = float(np.frombuffer(raw[4:8], "<f4")[0])
    w, h = int.from_bytes(raw[16:20], "little"), int.from_bytes(raw[20:24], "little")
    ox, oy = (int.from_bytes(raw[i:i + 4], "little", signed=True) for i in (24, 28))
    if cell != EDGE or len(raw) < 32 + w * h:
        raise ValueError(f"unexpected gridnav: cell {cell}, {w}x{h}, {len(raw)} bytes")
    return raw[32:32 + w * h], {"w": w, "h": h, "min_x": ox * EDGE, "min_y": oy * EDGE, "edge": EDGE}


def _mesh(path):
    """(vertices, triangles) of the glTF's "physics_group" mesh."""
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    with open(os.path.join(os.path.dirname(path), doc["buffers"][0]["uri"]), "rb") as f:
        buf = f.read()
    prim = next(m for m in doc["meshes"] if m.get("name") == "physics_group")["primitives"][0]

    def acc(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        off, n = view.get("byteOffset", 0) + a.get("byteOffset", 0), a["count"]
        if a["componentType"] == 5126:
            comp = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
            return np.frombuffer(buf, np.float32, n * comp, off).reshape(n, comp)
        dtype = {5125: np.uint32, 5123: np.uint16}.get(a["componentType"])
        if dtype is None:
            raise ValueError(f"componentType {a['componentType']}")
        return np.frombuffer(buf, dtype, n, off)
    return (acc(prim["attributes"]["POSITION"]).astype(np.float64),
            acc(prim["indices"]).astype(np.int64).reshape(-1, 3))


def physics_mesh(vpk, tmp):
    """The map's physics surface: its world_physics model exported to glTF (several files come out of a .vmdl_c —
    the one holding the physics_group mesh)."""
    for name in _PHYSICS:
        out = os.path.join(tmp, "phys")
        subprocess.run([_cli(), "--input", vpk, "--vpk_filepath", name, "-o", out, "-d",
                        "--gltf_export_format", "gltf"], capture_output=True)
        # a single model is written NEXT to the -o path (phys.gltf), several go into it (phys/…): search all of tmp
        for dirpath, _dirs, files in sorted(os.walk(tmp)):
            for fn in sorted(files):
                if not fn.endswith(".gltf"):
                    continue
                path = os.path.join(dirpath, fn)
                with open(path, encoding="utf-8") as f:
                    doc = json.load(f)
                if doc.get("buffers") and any(m.get("name") == "physics_group" for m in doc.get("meshes", [])):
                    return _mesh(path)
    raise RuntimeError(f"no map physics in {os.path.basename(vpk)}")


def rasterize_max_z(verts, tris, grid):
    """The highest z of the surface over the centre of every cell (-inf where none). A centre within TOL of a triangle
    counts as on it, at a height of the triangle itself (no extrapolation past its edges)."""
    W, H, X0, Y0 = grid["w"], grid["h"], grid["min_x"], grid["min_y"]
    zmax = np.full((H, W), -np.inf)
    a, b, c = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    xs, ys = np.stack([a[:, 0], b[:, 0], c[:, 0]]), np.stack([a[:, 1], b[:, 1], c[:, 1]])
    gx0 = np.clip(np.floor((xs.min(0) - X0 - EDGE / 2 - TOL) / EDGE), 0, W - 1).astype(int)
    gx1 = np.clip(np.floor((xs.max(0) - X0 - EDGE / 2 + TOL) / EDGE), 0, W - 1).astype(int)
    gy0 = np.clip(np.floor((ys.min(0) - Y0 - EDGE / 2 - TOL) / EDGE), 0, H - 1).astype(int)
    gy1 = np.clip(np.floor((ys.max(0) - Y0 - EDGE / 2 + TOL) / EDGE), 0, H - 1).astype(int)
    for t in range(len(tris)):
        if gx1[t] < gx0[t] or gy1[t] < gy0[t]:
            continue
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = a[t], b[t], c[t]
        det = (by - ay) * (cx - ax) - (bx - ax) * (cy - ay)
        # the edges facing a, b, c; |det| / edge = the triangle's width across it
        la, lb, lc = np.hypot(cx - bx, cy - by), np.hypot(cx - ax, cy - ay), np.hypot(bx - ax, by - ay)
        if abs(det) <= TOL * max(la, lb, lc):    # a wall seen from above: the ground at its top and foot has the cell
            continue
        px, py = np.meshgrid(X0 + (np.arange(gx0[t], gx1[t] + 1) + 0.5) * EDGE,
                             Y0 + (np.arange(gy0[t], gy1[t] + 1) + 0.5) * EDGE)
        wc = ((by - ay) * (px - ax) - (bx - ax) * (py - ay)) / det
        wb = -((cy - ay) * (px - ax) - (cx - ax) * (py - ay)) / det
        wa, tol = 1 - wb - wc, TOL / abs(det)
        inside = (wa >= -tol * la) & (wb >= -tol * lb) & (wc >= -tol * lc)
        if inside.any():
            sub = zmax[gy0[t]:gy1[t] + 1, gx0[t]:gx1[t] + 1]
            wa, wb, wc = np.maximum(wa, 0), np.maximum(wb, 0), np.maximum(wc, 0)
            z = (wa * az + wb * bz + wc * cz) / (wa + wb + wc)
            np.maximum(sub, np.where(inside, z, -np.inf), out=sub)
    return zmax


def ground_heights(vhcg, zmax, grid):
    """The height the game takes at every cell's centre: dota.vhcg, else the physics surface (zmax), else -inf.
    host.dll 7007, 0x180017ac0. The river's water (the second surface of dota.vhcg) is not ground."""
    head, recs, blocks = vhcg
    index = heightmap.block_index(recs)
    z = np.where(np.isfinite(zmax), zmax + TOL, -np.inf)
    for row in range(grid["h"]):
        for col in range(grid["w"]):
            height = heightmap.height_at(head, recs, blocks, index, grid["min_x"] + (col + 0.5) * EDGE,
                                         grid["min_y"] + (row + 0.5) * EDGE)
            if height is not None:
                z[row, col] = height
    return z


def _steps(z):
    """How many borders (BORDER, then one per STEP) are not above z."""
    return np.floor((z - BORDER) / STEP) + 1


def levels(z):
    """(uint8 levels, z_river): 0 = the river (the lowest 128-step layer holding >= 1 % of the cells with ground), then
    one per border up; 0 as well where there is no ground (z = -inf)."""
    covered = np.isfinite(z)
    if not covered.any():
        raise ValueError("no ground height in any cell")
    steps = np.clip(_steps(z), 0, MAX_LEVEL).astype(int)
    uq, cnt = np.unique(steps[covered], return_counts=True)
    river = int(uq[cnt >= 0.01 * covered.sum()].min())
    return np.clip(steps - river, 0, None).astype(np.uint8), river * STEP


def _xy(e):
    o = e.get("origin")
    if isinstance(o, str):
        o = [float(v) for v in o.split()]
    return float(o[0]), float(o[1])


def fow_grid(ents, grid):
    """1 in the cell of every vision blocker node of the default_ents lump."""
    out = np.zeros((grid["h"], grid["w"]), np.uint8)
    for e in ents:
        if e.get("classname") != "ent_fow_blocker_node" or e.get("_lump") != "default_ents":
            continue
        x, y = _xy(e)
        gx, gy = int(np.floor((x - grid["min_x"]) / EDGE)), int(np.floor((y - grid["min_y"]) / EDGE))
        if 0 <= gx < grid["w"] and 0 <= gy < grid["h"]:
            out[gy, gx] = 1
    return out


def _write_gz(path, data):
    """gzip with no file name and time 0 inside (same cells -> same bytes), written atomically."""
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as f:
        f.write(data)
    with open(path + ".part", "wb") as f:
        f.write(buf.getvalue())
    os.replace(path + ".part", path)


def check_levels(ver, elev, cells, grid, z_river, vhcg, zmax, ents):
    """Stop unless the walkable cells' levels are the game's, and the physics surface tells the same story."""
    height_check.require_borders(height_check.game_borders(), BORDER, STEP, ents)
    walkable = (np.frombuffer(cells, np.uint8).reshape(elev.shape) & 1) == 1
    height_check.require_game_levels(ver, elev, walkable, grid, z_river, vhcg, BORDER, STEP)
    return height_check.require_like_physics(ver, elev, walkable, zmax + TOL, z_river, BORDER, STEP)


def publish(store, og, ver, info):
    sha = info["map_sha1"]
    vpk = os.path.join(store, "maps", f"{sha}.vpk")
    vdir = os.path.join(og, "versions", ver)
    with tempfile.TemporaryDirectory() as tmp:
        cells, grid = gridnav(vpk, tmp)
        zmax = rasterize_max_z(*physics_mesh(vpk, tmp), grid)
        heightmap.extract(vpk, os.path.join(tmp, "dota.vhcg"))
        vhcg = heightmap.load(os.path.join(tmp, "dota.vhcg"))
    with gzip.open(os.path.join(store, "ents", f"{sha[:8]}.json.gz"), "rt", encoding="utf-8") as f:
        ents = json.load(f)
    fow = fow_grid(ents, grid)
    elev, z_river = levels(ground_heights(vhcg, zmax, grid))
    unlike = check_levels(ver, elev, cells, grid, z_river, vhcg, zmax, ents)
    _write_gz(os.path.join(vdir, "gridnav.bin.gz"), cells)
    _write_gz(os.path.join(vdir, "elev.bin.gz"), elev.tobytes())
    _write_gz(os.path.join(vdir, "fow.bin.gz"), fow.tobytes())
    info = {**info, "grid": {"w": grid["w"], "h": grid["h"], "min_x": grid["min_x"], "min_y": grid["min_y"],
                             "edge": int(EDGE), "z_river": z_river}}
    with atomic_open(os.path.join(vdir, "info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return f"{ver}: {grid['w']}x{grid['h']}, z_river {z_river:g}, {int(fow.sum())} blocker cells, " \
           f"levels 0..{int(elev.max())}, {unlike} walkable cells where the physics surface has another level"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("patches", nargs="*", help="only these Oldgrowth folders (default: every map file)")
    og = os.environ.get("OLDGROWTH_DIR", os.path.join(os.path.expanduser("~"), "Oldgrowth"))
    ap.add_argument("--store", default=os.path.join(og, "store"))
    ap.add_argument("--og", default=og)
    args = ap.parse_args()
    vdir = os.path.join(args.og, "versions")
    for ver in sorted(os.listdir(vdir)):
        with open(os.path.join(vdir, ver, "info.json"), encoding="utf-8") as f:
            info = json.load(f)
        if info.get("same_as") or (args.patches and ver not in args.patches):
            continue
        print(publish(args.store, args.og, ver, info), flush=True)


if __name__ == "__main__":
    main()
