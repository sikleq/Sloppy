"""A new elev grid against the game itself, before it is written (called by map_grids.publish).

Why (the owner 2026-12-04): the grid rounded heights to the nearest 128 from 2026-10-07 on, and nobody saw that slopes stood
a level too high until a ward's vision came out wrong. So every walkable cell is compared with the level the game gives
it: the ground height of the same map file's maps/dota.vhcg against the borders of scripts/height_levels.txt of the
installed game (DOTA_PATH). A missing or changed borders file is an error, never a default.

A few walkable cells differ for a known reason: raised platforms that are a hole in the physics surface the grid is made of.
They are listed cell by cell in data/map/elev_known_gaps.json; any other difference, and a listed one that is gone, stops
the run. After looking at a new map's cells: `python scripts/gen/map_grids.py --accept-gaps <patch>`.
"""
import json
import os
import re

import numpy as np

import heightmap

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KNOWN = os.path.join(ROOT, "data", "map", "elev_known_gaps.json")
DOTA = r"C:\Program Files (x86)\Steam\steamapps\common\dota 2 beta\game\dota"
BORDERS_FILE = "scripts/height_levels.txt"


def parse_borders(text):
    """[96.0, 224.0, ...] of height_levels.txt: numbered from 0, rising."""
    pairs = [(int(k), float(v)) for k, v in re.findall(r'"(\d+)"\s+"(-?[\d.]+)"', text)]
    values = [v for _k, v in pairs]
    if not pairs or [k for k, _v in pairs] != list(range(len(pairs))) or values != sorted(set(values)):
        raise ValueError(f"{BORDERS_FILE}: not a rising list numbered from 0: {text!r}")
    return values


def game_borders():
    """The level borders of the installed game. Raises when the game or the file is not there."""
    import vpk
    pak = os.path.join(os.environ.get("DOTA_PATH", DOTA), "pak01_dir.vpk")
    if not os.path.exists(pak):
        raise FileNotFoundError(f"{pak}: the level borders are read from the installed game, set DOTA_PATH")
    try:
        raw = vpk.open(pak)[BORDERS_FILE].read()
    except KeyError:
        raise FileNotFoundError(f"{BORDERS_FILE} is no longer in {pak}: find where the game keeps its borders now") from None
    return parse_borders(raw.decode("utf-8"))


def require_borders(borders, first, step, ents):
    """Raise unless the game's file and the map's own worldspawn keys (what newer servers read) give first + k * step."""
    if borders != [first + k * step for k in range(len(borders))]:
        raise ValueError(f"{BORDERS_FILE} changed: {borders}, the grid counts from {first:g} by {step:g}")
    world = next((e for e in ents if e.get("classname") == "worldspawn" and "_dotatilegrid_stepheight" in e), None)
    if world is None:
        raise ValueError("the map's worldspawn has no _dotatilegrid_stepheight")
    keys = float(world["_dotatilegrid_minheight"]), float(world["_dotatilegrid_stepheight"])
    if keys != (0.0, step):
        raise ValueError(f"the map's _dotatilegrid min / step height are {keys}, the grid expects (0, {step:g})")


def game_level(height, z_river, first, step):
    """How many borders above the river are not above the height."""
    level, border = 0, z_river + first
    while border <= height:
        level, border = level + 1, border + step
    return level


def gaps(elev, walkable, grid, z_river, vhcg, first, step):
    """[[x, y, our level, the game's level]] of the walkable cells that differ (-1 = the game has no ground there)."""
    if not walkable.any():
        raise ValueError("no walkable cells: nothing was compared")
    head, recs, blocks = vhcg
    index, out = heightmap.block_index(recs), []
    for row, col in np.argwhere(walkable):
        x = grid["min_x"] + (col + 0.5) * grid["edge"]
        y = grid["min_y"] + (row + 0.5) * grid["edge"]
        height = heightmap.height_at(head, recs, blocks, index, x, y)
        want = -1 if height is None else game_level(height, z_river, first, step)
        if want != elev[row, col]:
            out.append([int(x), int(y), int(elev[row, col]), want])
    return out


def load_known(path=KNOWN):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["groups"]


def require_known(ver, found, groups):
    """Raise when a map's differing cells are not the ones on the list. A map not on it may have none, or exactly a
    listed map's (a new file of the same terrain)."""
    own = next((g["cells"] for g in groups if ver in g["maps"]), None)
    if (found == own) if own is not None else (not found or any(found == g["cells"] for g in groups)):
        return
    listed = {tuple(c) for c in own or []}
    new = [c for c in found if tuple(c) not in listed]
    gone = len(listed - {tuple(c) for c in found})
    raise ValueError(f"{ver}: {len(new)} walkable cells have another height level than in the game, {gone} listed ones no "
                     f"longer do. [x, y, ours, game]: {new[:8]}. Nothing written. Look at them on the map; a real platform "
                     f"is accepted with: python scripts/gen/map_grids.py --accept-gaps {ver}")


def with_map(groups, ver, found):
    """The groups with this map's cells listed (maps with the same cells share a group)."""
    out = [{"maps": [m for m in g["maps"] if m != ver], "cells": g["cells"]} for g in groups]
    if found:
        same = next((g for g in out if g["cells"] == found), None)
        if same:
            same["maps"] = sorted(same["maps"] + [ver])
        else:
            out.append({"maps": [ver], "cells": found})
    return [g for g in out if g["maps"]]


def save_known(groups, path=KNOWN):
    rows = ",\n".join(json.dumps(g) for g in sorted(groups, key=lambda g: g["maps"][0]))
    about = ("Walkable cells whose level in Oldgrowth's elev.bin.gz is known to differ from the game's (dota.vhcg): raised "
             "platforms missing from the physics surface. [x, y, ours, game]. Written by map_grids.py --accept-gaps, read "
             "by scripts/gen/height_check.py.")
    with open(path + ".part", "w", encoding="utf-8", newline="\n") as f:
        f.write('{"about": ' + json.dumps(about) + ',\n"groups": [\n' + rows + "\n]}\n")
    os.replace(path + ".part", path)
