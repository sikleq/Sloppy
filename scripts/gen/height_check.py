"""A new elev grid against the game itself, before it is written (called by map_grids.publish).

Why (the owner 2026-12-04): the grid rounded heights to the nearest 128 from 2026-10-07 on, and nobody saw that slopes stood
a level too high until a ward's vision came out wrong. So every walkable cell is compared with the level the game gives
it: the ground height of the same map file's maps/dota.vhcg against the borders of scripts/height_levels.txt of the
installed game (DOTA_PATH). A missing or changed borders file is an error, never a default.

The levels are also compared with the map's physics surface, which the grid does not use where dota.vhcg has a height: a
second, independent source. They differ on a few raised platforms (0 to 49 walkable cells in the 70 map files); more than
PHYSICS_LIMIT means one of the two was read wrong.
"""
import os
import re

import numpy as np

import heightmap

PHYSICS_LIMIT = 100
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


def require_game_levels(ver, elev, walkable, grid, z_river, vhcg, first, step):
    """Raise when a walkable cell has another level than the game gives it."""
    found = gaps(elev, walkable, grid, z_river, vhcg, first, step)
    if found:
        raise ValueError(f"{ver}: {len(found)} walkable cells have another height level than in the game. [x, y, ours, game]: "
                         f"{found[:8]}. Nothing written")


def require_like_physics(ver, elev, walkable, physics_z, z_river, first, step, limit=PHYSICS_LIMIT):
    """How many walkable cells have another level on the physics surface; raise when they are more than the limit."""
    other = [(int(r), int(c)) for r, c in np.argwhere(walkable)
             if game_level(physics_z[r, c], z_river, first, step) != elev[r, c]]
    if len(other) > limit:
        raise ValueError(f"{ver}: {len(other)} walkable cells have another level on the physics surface than in dota.vhcg (at "
                         f"most {limit} expected): one of them is read wrong. [row, col]: {other[:8]}. Nothing written")
    return len(other)
