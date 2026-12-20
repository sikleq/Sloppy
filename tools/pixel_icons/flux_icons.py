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


# The set's palette, frozen (2026-12-19): set_palette() reads icons this script itself redraws (helm, summons,
# swords), so a palette read anew each run could drift; tests/test_index_anims.py checks it still matches the set.
PAL = [(49, 30, 18), (214, 194, 134), (194, 176, 72), (130, 105, 36), (164, 148, 56), (214, 196, 110),
       (153, 124, 44), (103, 73, 25), (125, 91, 35), (179, 162, 64)]       # most used first, as set_palette() gives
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


def _glint(im, k, rows, width=2):
    """A diagonal light band (x + y in [k, k + width)) over the opaque, non-outline pixels of the given rows."""
    out = im.copy()
    light = RAMP[-1]
    for y in rows:
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] and p[:3] != OUTLINE and k <= x + y < k + width:
                out.putpixel((x, y), light + (255,))
    return out


EYES = [(12, 18), (19, 18)]           # one pixel in each eye hole, mirror-symmetric (31 - 12 = 19)
EYE_HOT, EYE_RED, EYE_RADIUS = (255, 150, 110), (225, 34, 24), 2.0


def _eyes(icon, b):
    """Red eyes in the helm at brightness b (0..1): a hot pixel in each eye hole, a round glow (radius 2 px) tinting
    slit and metal alike, so it reads as a glow, not a red bar."""
    import math
    im = icon.copy()
    px = im.load()
    for y in range(14, 23):
        for x in range(8, 24):
            p = px[x, y]
            if not p[3]:
                continue
            d = min(math.hypot(x - ex, y - ey) for ex, ey in EYES)
            if d > EYE_RADIUS:
                continue
            a = b * (1.0 if d == 0 else max(0.0, 1 - d / EYE_RADIUS) ** 1.4 * 0.85)
            target = EYE_HOT if d == 0 else EYE_RED
            px[x, y] = tuple(round(c + (t - c) * a) for c, t in zip(p[:3], target)) + (255,)
    return im


def helm_anim(icon, ms=60):
    """Heroes on hover (owner 2026-12-19, after four rounds: no plume sway, "просто красное свечение глаза", slower,
    even shades, not too close, not sudden): the eyes kindle from dark over ~1.9 s (intro, plays once), then breathe
    between 0.7 and 1.0 (loop, seamless, starts where the intro ends). src/js/index-tiles.js plays intro then loop."""
    import math
    intro = [_eyes(icon, 0.85 * (0.5 - 0.5 * math.cos(math.pi * f / 31)) ** 1.3) for f in range(32)]
    loop = [_eyes(icon, 0.85 + 0.15 * math.sin(2 * math.pi * f / 40)) for f in range(40)]
    return {"intro": intro, "loop": loop}, ms


def _lit_circle(im, rows, centre, radii, strength, angle=None):
    """A glowing summoning circle: its non-outline pixels move toward the light colour by `strength`; with `angle`,
    a bright arc (about 50 degrees) runs at that angle round the rim."""
    import math
    (cx, cy), (rx, ry) = centre, radii
    out = im.copy()
    px = out.load()
    light = RAMP[-1]
    for y in rows:
        for x in range(out.width):
            p = px[x, y]
            if not p[3] or p[:3] == OUTLINE:
                continue
            a = strength
            if angle is not None:
                th = math.atan2((y - cy) / ry, (x - cx) / rx)
                diff = abs((th - angle + math.pi) % (2 * math.pi) - math.pi)
                a = max(0.0, 1 - diff / 0.45) * 0.8 + strength
            if a > 0:
                px[x, y] = tuple(round(c + (t - c) * min(1, a)) for c, t in zip(p[:3], light)) + (255,)
    return out


def summons_anim(icon, ms=70):
    """Summons on hover (owner 2026-12-19, "отлично" after the jaw fix): the skull rises out of the summoning circle,
    sinking behind its near rim while low, the circle kindling (intro); then it floats a pixel while a light runs
    round the circle (loop). The jaw's last row sits on the circle's rim row and moves with the skull."""
    import math
    skull_end, front, chin_row, chin_x = 19, 23, 19, range(10, 22)
    rows = range(skull_end, 32)
    skull = Image.new("RGBA", (32, skull_end + 1), (0, 0, 0, 0))
    skull.alpha_composite(icon.crop((0, 0, 32, skull_end)))
    for x in chin_x:
        skull.putpixel((x, chin_row), icon.getpixel((x, chin_row)))
    circle = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    circle.alpha_composite(icon.crop((0, skull_end, 32, 32)), (0, skull_end))
    for x in chin_x:                                   # behind the chin: the portal's dark depth
        circle.putpixel((x, chin_row), OUTLINE + (255,))
    near = Image.new("RGBA", icon.size, (0, 0, 0, 0))
    near.alpha_composite(icon.crop((0, front, 32, 32)), (0, front))
    geo = ((15.5, 24.5), (15.0, 5.0))

    def frame(dy, glow, angle=None):
        im = _lit_circle(circle, rows, *geo, glow, angle)
        s = Image.new("RGBA", icon.size, (0, 0, 0, 0))
        s.alpha_composite(skull, (0, dy))
        for y in range(front, 32):                     # what sank below the rim stays inside the circle
            for x in range(32):
                s.putpixel((x, y), (0, 0, 0, 0))
        im.alpha_composite(s)
        im.alpha_composite(_lit_circle(near, rows, *geo, glow, angle))
        return im

    intro = []
    for f in range(24):
        t = f / 23
        intro.append(frame(round(12 * (1 - t) ** 3), 0.35 * (0.5 - 0.5 * math.cos(math.pi * t))))
    loop = [frame(-round(0.5 - 0.5 * math.cos(2 * math.pi * f / 32)), 0.2, angle=2 * math.pi * f / 32 - math.pi)
            for f in range(32)]
    return {"intro": intro, "loop": loop}, ms


def lane_anim(icon, ms=60):
    """Lane Creeps on hover (owner 2026-12-19): a glint runs down the sword from the hilt to the tip, then the
    shield's boss flashes (intro); in the loop the glint passes once per cycle and the boss gleams softly. The sword
    is what lies outside the shield's circle."""
    import math
    hilt, tip = (28.0, 1.0), (1.0, 30.0)
    shield, shield_r, boss_r = (14.5, 16.5), 11.0, 3.6
    hot = (255, 248, 220)
    vx, vy = tip[0] - hilt[0], tip[1] - hilt[1]

    def frame(glint_at=None, boss=0.0):
        im = icon.copy()
        px = im.load()
        for y in range(32):
            for x in range(32):
                p = px[x, y]
                if not p[3] or p[:3] == OUTLINE:
                    continue
                a = 0.0
                if glint_at is not None and math.hypot(x - shield[0], y - shield[1]) > shield_r:
                    t = ((x - hilt[0]) * vx + (y - hilt[1]) * vy) / (vx * vx + vy * vy)
                    a = max(0.0, 1 - abs(t - glint_at) / 0.07)
                db = math.hypot(x - shield[0], y - shield[1])
                if boss and db <= boss_r:
                    a = max(a, boss * (1 - db / boss_r * 0.6))
                if a > 0:
                    target = hot if a > 0.85 else RAMP[-1]
                    px[x, y] = tuple(round(c + (t - c) * min(1, a)) for c, t in zip(p[:3], target)) + (255,)
        return im

    intro = [frame(glint_at=-0.1 + 1.2 * f / 11) for f in range(12)]
    intro += [frame(boss=b) for b in (0.4, 0.8, 1.0, 0.8, 0.5, 0.25)]
    loop = [frame(glint_at=-0.1 + 1.2 * (f - 18) / 11 if 18 <= f < 30 else None,
                  boss=0.12 + 0.12 * math.sin(2 * math.pi * f / 36)) for f in range(36)]
    return {"intro": intro, "loop": loop}, ms


ANIMS = {"icon_helm": helm_anim, "icon_summons": summons_anim, "icon_swords": lane_anim}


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
        anim_of = ANIMS.get(name)
        if anim_of or ICONS[name][1] == "dynamics":
            parts, ms = anim_of(Image.open(path).convert("RGBA")) if anim_of else dynamics_anim(ICONS[name][0])
            if not isinstance(parts, dict):
                parts = {"anim": parts}
            for part, frames in parts.items():
                anim = os.path.join(OUT, f"{name}_{part}.png")
                frames[0].save(anim, format="PNG", save_all=True, append_images=frames[1:], duration=ms, loop=0,
                               disposal=1)
                if "--install" in argv:
                    shutil.copyfile(anim, os.path.join(GOTHIC, f"{name}_{part}.png"))
        print(name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
