"""Home page icons drawn from FLUX concepts or from a game icon (owner 2026-12-19: Mechanics, Structures, Terrain
Stats, Unit Abilities, Dormant Curio from FLUX; Item Potency from the game's own lightning, icons/stats/).

A concept (tools/pixel_icons/flux_src/<name>.png, 256 px, made with the flux-image skill in the set's style) becomes
a 32x32 icon: the object is cut from the flat background, boxed to 30 px, coloured in the gothic gold set's own
palette (its 10 most used colours), lone speckles cleaned, a 1 px dark outline added. A transparent game icon keeps
its shape and has its shading mapped by brightness onto the same palette. Change the source or the settings here,
never the PNG.

    python tools/pixel_icons/flux_icons.py            # -> tools/pixel_icons/out/*.png
    python tools/pixel_icons/flux_icons.py --install  # also copy to icons/ui/gothic/
"""
import os
import shutil
import sys
from collections import Counter

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GOTHIC = os.path.join(ROOT, "icons", "ui", "gothic")
OUT = os.path.join(HERE, "out")
SET = ("icon_abacus", "icon_cauldron", "icon_helm", "icon_patch", "icon_calendar", "icon_creeps", "icon_aoe",
       "icon_star", "icon_swords", "icon_summons", "icon_kofi", "icon_telegram")
# icon -> (source, kind, mirror the left half for a symmetric shape)
ICONS = {
    "icon_mechanics": ("flux_src/mechanics.png", "concept", False),
    "icon_structures": ("flux_src/structures.png", "concept", False),
    "icon_terrain_stats": ("flux_src/terrain_stats.png", "concept", False),
    "icon_dormant_curio": ("flux_src/dormant_curio.png", "concept", False),
    "icon_unit_abilities": ("flux_src/unit_abilities.png", "concept", True),     # owner: the paw stood crooked
    "icon_item_potency": ("../../icons/stats/item_potency.png", "shape", False),
    # round 5 (owner 2026-12-19): Heroes 1, Summons 2, Lane Creeps 1, Changes (units) 2; the other Changes and both
    # Dynamics are built from one ring / one bar chart with the helm or the gem
    "icon_helm": ("flux_src/heroes.png", "concept", True),
    "icon_summons": ("flux_src/summons.png", "concept", False),
    "icon_swords": ("flux_src/lane_creeps.png", "concept", False),
    "icon_changes_unit": ("flux_src/changes_unit.png", "concept", False),
    "icon_changes_hero": ("flux_src/heroes.png", "changes", False),
    "icon_changes_item": ("flux_src/gem_1.png", "changes", False),
    "icon_dynamics_heroes": ("flux_src/heroes.png", "dynamics", False),
    "icon_dynamics_items": ("flux_src/gem_1.png", "dynamics", False),
}


def _pixels(im):
    return [im.getpixel((x, y)) for y in range(im.height) for x in range(im.width)]


def set_palette(n=10):
    c = Counter()
    for name in SET:
        im = Image.open(os.path.join(GOTHIC, name + ".png")).convert("RGBA")
        c.update(p[:3] for p in _pixels(im) if p[3] > 200)
    return [rgb for rgb, _ in c.most_common(n)]


PAL = set_palette()
OUTLINE = min(PAL, key=sum)
RAMP = sorted((c for c in PAL if c != OUTLINE), key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])


def _nearest(rgb):
    return min(PAL, key=lambda p: sum((a - b) ** 2 for a, b in zip(p, rgb)))


def _clean_and_outline(out):
    size = out.width
    px = out.load()
    for _ in range(2):                         # a lone pixel whose neighbours mostly agree takes their colour
        fix = []
        for y in range(1, size - 1):
            for x in range(1, size - 1):
                if px[x, y][3] == 0:
                    continue
                nb = [px[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if px[x, y] not in nb:
                    best = max(set(nb), key=nb.count)
                    if nb.count(best) >= 3 and best[3] == 255:
                        fix.append((x, y, best))
        for x, y, c in fix:
            px[x, y] = c
    edge = [(x, y) for y in range(size) for x in range(size) if px[x, y][3] == 0 and any(
        0 <= x + dx < size and 0 <= y + dy < size and px[x + dx, y + dy][3] == 255
        and px[x + dx, y + dy][:3] != OUTLINE for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in edge:
        px[p] = OUTLINE + (255,)
    return out


def from_concept(path, size=32, art=30):
    im = (path if isinstance(path, Image.Image) else Image.open(path)).convert("RGB")
    bg = im.getpixel((2, 2))
    mask = Image.new("L", im.size)
    mask.putdata([255 if sum(abs(a - b) for a, b in zip(p, bg)) > 60 else 0 for p in _pixels(im)])
    box = mask.getbbox()
    if box is None:
        raise ValueError(f"{path}: no object on the background")
    obj, m = im.crop(box), mask.crop(box)
    k = art / max(obj.size)
    tw, th = max(1, round(obj.width * k)), max(1, round(obj.height * k))
    small, ms = obj.resize((tw, th), Image.BOX), m.resize((tw, th), Image.BOX)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox, oy = (size - tw) // 2, (size - th) // 2
    for y in range(th):
        for x in range(tw):
            if ms.getpixel((x, y)) > 110:
                out.putpixel((ox + x, oy + y), _nearest(small.getpixel((x, y))) + (255,))
    return _clean_and_outline(out)


def from_shape(path, size=32, art=30):
    im = Image.open(path).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    im = im.crop(box)
    k = art / max(im.size)
    tw, th = max(1, round(im.width * k)), max(1, round(im.height * k))
    small = im.resize((tw, th), Image.BOX)
    lum = lambda p: 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]
    lums = [lum(p) for p in _pixels(small) if p[3] > 128]
    lo, hi = min(lums), max(lums)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox, oy = (size - tw) // 2, (size - th) // 2
    for y in range(th):
        for x in range(tw):
            p = small.getpixel((x, y))
            if p[3] > 128:
                t = (lum(p) - lo) / ((hi - lo) or 1)
                out.putpixel((ox + x, oy + y), RAMP[min(len(RAMP) - 1, int(t * len(RAMP)))] + (255,))
    return _clean_and_outline(out)


RING_IN = 9                     # Changes ring: pixels at least this far from the centre belong to the ring
SYMBOL = 14                     # the symbol inside the ring / above the bars, before its outline


CROP_TOP = {"flux_src/heroes.png": 0.30}     # the small helm drops its tall plume, or it shrinks to a sliver


def _symbol(src, art=SYMBOL):
    path = os.path.join(HERE, src)
    cut = CROP_TOP.get(src)
    if cut:
        im = Image.open(path).convert("RGB")
        path = im.crop((0, int(im.height * cut), im.width, im.height))
    icon = from_concept(path, art=art)
    return icon.crop(icon.getchannel("A").getbbox())


def changes(symbol_src):
    """One ring for every Changes button (owner 2026-12-19: "просто иконка внутри круга как у unit changes"): the ring
    of Unit Changes, its paw replaced by the symbol."""
    base = from_concept(os.path.join(HERE, "flux_src/changes_unit.png"))
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    c = (base.width - 1) / 2
    for y in range(base.height):
        for x in range(base.width):
            if ((x - c) ** 2 + (y - c) ** 2) ** 0.5 >= RING_IN:
                out.putpixel((x, y), base.getpixel((x, y)))
    sym = _symbol(symbol_src)
    out.alpha_composite(sym, (round(c + 0.5 - sym.width / 2), round(c + 0.5 - sym.height / 2)))
    return out


BARS = (9, 14, 19)              # Dynamics bar heights at rest


def dynamics(symbol_src, heights=BARS):
    """Dynamics of heroes and of items in one format (owner 2026-12-19): three rising bars, the symbol over the
    tallest."""
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dark, mid, top, light = RAMP[1], RAMP[len(RAMP) // 2], RAMP[-2], RAMP[-1]
    base, width = 30, 6
    for i, h in enumerate(heights):
        x0 = 3 + i * (width + 3)
        for y in range(base - h, base):
            for x in range(x0, x0 + width):
                col = light if x == x0 else dark if x == x0 + width - 1 else top if y == base - h else mid
                out.putpixel((x, y), col + (255,))
    out = _clean_and_outline(out)
    sym = _symbol(symbol_src, art=11)
    x_tall = 3 + 2 * (width + 3) + width / 2
    out.alpha_composite(sym, (min(32 - sym.width, round(x_tall - sym.width / 2)),
                              max(0, base - heights[2] - 1 - sym.height)))
    return out


def dynamics_anim(symbol_src, frames=12, ms=110):
    """The hover animation of a Dynamics button (an APNG): the same three bars grow and shrink out of step and the
    symbol rides on the tallest; the old GIF was drawn for the old icon."""
    import math
    out = []
    for f in range(frames):
        t = f / frames * 2 * math.pi
        hs = tuple(round(h + 3 * math.sin(t + ph)) for h, ph in zip(BARS, (0.0, 2.1, 4.2)))
        out.append(dynamics(symbol_src, hs))
    return out, ms


def build(name):
    src, kind, mirror = ICONS[name]
    if kind == "changes":
        return changes(src)
    if kind == "dynamics":
        return dynamics(src)
    icon = (from_concept if kind == "concept" else from_shape)(os.path.join(HERE, src))
    if mirror:
        icon.paste(ImageOps.mirror(icon.crop((0, 0, icon.width // 2, icon.height))), (icon.width // 2, 0))
    return icon


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    for name in ICONS:
        path = os.path.join(OUT, name + ".png")
        build(name).save(path)
        if "--install" in argv:
            shutil.copyfile(path, os.path.join(GOTHIC, name + ".png"))
        if ICONS[name][1] == "dynamics":
            frames, ms = dynamics_anim(ICONS[name][0])
            anim = os.path.join(OUT, name + "_anim.png")
            frames[0].save(anim, format="PNG", save_all=True, append_images=frames[1:], duration=ms, loop=0,
                           disposal=1)
            if "--install" in argv:
                shutil.copyfile(anim, os.path.join(GOTHIC, name + "_anim.png"))
        print(name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
