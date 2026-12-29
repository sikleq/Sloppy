"""The maps of the Runes page (builders/runes.py): for every map file named in data/rules/runes.json "periods" a small picture,
icons/maps/runes/<ver>.webp, and the rune spots, data/map/rune_spots.json. From Oldgrowth's versions/<ver>/ (local, the site's
build can't reach it). Rerun when a period is added or its map changes; pictures already there are kept:

    python scripts/gen/rune_maps.py [path/to/Oldgrowth]
"""
import gzip
import json
import os
import sys

from PIL import Image

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(_ROOT)
from patch.atomic_write import atomic_open, atomic_write_text  # noqa: E402

OG = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("OLDGROWTH_DIR", os.path.join(os.path.expanduser("~"), "Oldgrowth"))
PICTURES = os.path.join(_ROOT, "icons", "maps", "runes")
SPOTS = os.path.join(_ROOT, "data", "map", "rune_spots.json")
SIZE = 720                      # shown at 280 css px beside the clock, at the page's width on a phone
KINDS = {"dota_item_rune_spawner_bounty": "bounty", "dota_item_rune_spawner_powerup": "power",
         "dota_item_rune_spawner_xp": "wisdom"}
Image.MAX_IMAGE_PIXELS = None


def spots(ver):
    """{kind: [[x, y], ...]} of a map file, in whole game units, west to east."""
    with gzip.open(os.path.join(OG, "versions", ver, "entities.json.gz")) as f:
        entities = json.load(f)
    out = {}
    for e in entities:
        kind = KINDS.get(e.get("classname"))
        if kind:
            o = e["origin"]
            xyz = o.strip("[]").replace(",", " ").split() if isinstance(o, str) else o
            out.setdefault(kind, []).append([round(float(v)) for v in xyz[:2]])
    if len(out.get("bounty", ())) < 2 or len(out.get("power", ())) != 2:
        raise RuntimeError(f"map {ver}: rune spots {out}")
    return {k: sorted(v) for k, v in sorted(out.items())}


def main():
    with open(os.path.join(_ROOT, "data", "rules", "runes.json"), encoding="utf-8") as f:
        maps = list(dict.fromkeys(p["map"] for p in json.load(f)["periods"]))
    os.makedirs(PICTURES, exist_ok=True)
    made = 0
    for ver in maps:
        dest = os.path.join(PICTURES, f"{ver}.webp")
        if not os.path.exists(dest):
            with Image.open(os.path.join(OG, "versions", ver, "map.webp")) as im, atomic_open(dest, "wb") as out:
                im.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(out, "WEBP", quality=80, method=6)
            made += 1
    rows = ",\n".join(f' "{v}": {json.dumps(spots(v))}' for v in maps)
    atomic_write_text(SPOTS, "{\n" + rows + "\n}\n")
    print(f"rune maps: {len(maps)} ({made} new pictures) -> {os.path.relpath(SPOTS, _ROOT)}")


if __name__ == "__main__":
    main()
