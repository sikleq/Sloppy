"""The site's look comes from named values (src/css/tokens.css), not numbers typed in place (the owner 2026-12-17:
"токены и всё-всё нужное улучшаем"). One kind of value at a time; each kind gets its guard here.

Layers (z-index): every page-level layer (30 and up) is a --z-* name; small numbers 1-10 that only order the parts of
one element (a stack of icons, a table's sticky cells among themselves) stay numbers. And a name in var(--...) must
exist: a typo there silently drops the whole declaration."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSS = sorted((ROOT / "src" / "css").glob("*.css"))
CODE = sorted((ROOT / "src" / "js").glob("*.js")) + sorted((ROOT / "builders").glob("*.py")) + \
    sorted((ROOT / "patch").glob("*.py"))
LOCAL_LAYER_MAX = 10


def _text(p):
    return re.sub(r"/\*.*?\*/", "", p.read_text(encoding="utf-8"), flags=re.S)


# What each name IS (test audit 2026-12-19): the other tests ask for a name instead of a number, so the main text could
# become 13px, gold red or a 3px corner 9px and no test failed. A value here changes only on the owner's word.
CHOSEN = {
    "--fs-3xs": "9px", "--fs-2xs": "10.5px", "--fs-xs": "11.5px", "--fs-s": "12.5px", "--fs-m": "14px",
    "--fs-l": "15px", "--fs-xl": "18px", "--fs-2xl": "22px", "--fs-3xl": "28px",               # 2026-12-17, B
    "--fw-normal": "400", "--fw-semi": "600", "--fw-bold": "700",
    "--lh-none": "1", "--lh-tight": "1.25", "--lh-normal": "1.5",                               # 2026-12-17, B
    "--r-s": "3px", "--r-m": "6px", "--r-round": "50%", "--r-pill": "999px",                    # 2026-12-17, A
    "--bg-page": "#0d0d0c", "--bg-panel": "#111010", "--bg-panel-2": "#161514", "--bg-panel-3": "#1b1a18",
    "--bg-panel-4": "#262523", "--text-main": "#d6d0c3", "--text-bright": "#f3ecdd", "--text-dim": "#969289",
    "--text-dimmer": "#78756e", "--gold": "#e3c46a", "--gold-strong": "#f0d896", "--gold-dim": "#d6b764",
    "--black": "#000000", "--white": "#ffffff",
}


def test_names_keep_their_chosen_values():
    tokens = _text(ROOT / "src" / "css" / "tokens.css")
    found = dict(re.findall(r"(--[\w-]+):\s*([^;]+);", tokens))
    assert {k: found.get(k, "").strip() for k in CHOSEN} == CHOSEN


def test_scripts_write_colours_by_name():
    """A colour a page script writes into an element is a tokens.css name too (2026-12-19: the home page's stars had
    theirs as numbers). Hero Lab keeps the game's own colours, as its CSS does."""
    bad = []
    for p in sorted((ROOT / "src" / "js").glob("*.js")):
        if p.name.startswith("hero-lab"):
            continue
        # rgb(var(--x-rgb) / a) is a name; rgba(${r}, ${g}, ...) is worked out from named data (Dynamics)
        bad += [f"{p.name}: {m}" for m in COLOUR.findall(_text(p)) if "var(--" not in m and "${" not in m]
    assert not bad, "use var(--name) / rgb(var(--name-rgb) / a) in scripts: " + ", ".join(bad)


def test_page_level_layers_are_named():
    bad = []
    for p in CSS + CODE:
        if p.name in ("tokens.css", "colorblind.generated.css"):
            continue
        for m in re.finditer(r"(?:z-index\s*:\s*|zIndex\s*=\s*['\"])(-?\d+)", _text(p)):
            if int(m.group(1)) > LOCAL_LAYER_MAX:
                bad.append(f"{p.name}: {m.group(0)}")
    assert not bad, "page-level z-index must be a --z-* name from tokens.css: " + ", ".join(bad)


def test_layer_names_keep_their_order():
    tokens = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    values = [int(v) for v in re.findall(r"--z-[\w-]+:\s*(\d+);", tokens)]
    assert values == sorted(values) and len(values) == len(set(values)), "the --z-* ladder is written lowest first"
    assert values[0] > LOCAL_LAYER_MAX


def test_corners_are_named():
    """Corners (owner 2026-12-17, variant A): --r-s 3px, --r-m 6px, --r-round, --r-pill; 0 stays 0."""
    bad = []
    for p in CSS + CODE:
        if p.name in ("tokens.css", "colorblind.generated.css"):
            continue
        for m in re.finditer(r"border(?:-(?:top|bottom)-(?:left|right))?-radius\s*:\s*([^;}\"'`]+)", _text(p)):
            if re.search(r"\d+(?:\.\d+)?(?:px|%|em|rem)", m.group(1)):
                bad.append(f"{p.name}: {m.group(0).strip()}")
    assert not bad, "a corner must be a --r-* name from tokens.css: " + ", ".join(bad)


BORDER_PROP = re.compile(r"(?<![\w-])(?:border(?:-(?:top|right|bottom|left|inline|block)(?:-(?:start|end))?)?(?:-width)?"
                         r"|outline(?:-width)?)\s*:\s*([^;}]+)")


def test_border_widths_are_named():
    """A frame of 1-3 px is --bw-1/2/3 (owner 2026-12-18); fractional and 4px+ draw a shape and stay plain."""
    tokens = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    assert re.findall(r"--bw-(\d):\s*(\d)px;", tokens) == [("1", "1"), ("2", "2"), ("3", "3")]
    bad = []
    for p in CSS:
        if p.name in ("tokens.css", "colorblind.generated.css", "fonts.css"):
            continue
        for m in BORDER_PROP.finditer(_text(p)):
            if re.search(r"(?<![\w.-])[123]px\b(?!\.)", m.group(1)):
                bad.append(f"{p.name}: {m.group(0).strip()}")
    assert not bad, "a 1-3 px border must be a --bw-* name from tokens.css: " + ", ".join(bad[:20])


def test_colour_names_say_their_colour():
    """--blue-18 was beige and --blue-bright-85 gold (renamed 2026-12-18): a --blue* name must be blue."""
    tokens = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    for name, value in re.findall(r"(--blue[\w-]*):\s*([^;]+);", tokens):
        r, g, b = [int(value[i:i + 2], 16) for i in (1, 3, 5)] if value.startswith("#") else \
            [int(x) for x in re.findall(r"\d+", value)[:3]]
        assert b > r + 40, f"{name} is not blue: {value}"


DROP_STEPS = {"xs": (1, 2), "sm": (2, 6), "md": (4, 12), "lg": (5, 16), "xl": (8, 22), "2xl": (12, 44)}  # 2026-12-19, B
SHADOW_PROP = re.compile(r"(?<![\w-])box-shadow\s*:\s*([^;}]+)")
DROP_LAYER = re.compile(r"^\s*(?:0|-?\d*\.?\d+px) (-?\d*\.?\d+)px (\d*\.?\d+)px\b")


def test_drop_shadow_names_are_their_steps():
    tokens = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    named = {n: (int(y), int(b)) for n, y, b in re.findall(r"--drop-(\w+):\s*0 (\d+)px (\d+)px;", tokens)}
    assert named == DROP_STEPS


def test_drop_shadows_are_named():
    """A box-shadow layer that falls below the element (offset down, blurred) is var(--drop-*) + its colour.
    Rings and edges (no blur), glows (no offset), inset layers, Hero Lab and Terrain stay plain."""
    bad = []
    for p in CSS:
        if p.name in ("tokens.css", "colorblind.generated.css") or _own_colours(p):
            continue
        for m in SHADOW_PROP.finditer(_text(p)):
            for layer in re.split(r",(?![^(]*\))", m.group(1)):
                lm = DROP_LAYER.match(layer)
                if lm and "inset" not in layer and float(lm.group(1)) > 0 and float(lm.group(2)) > 0:
                    bad.append(f"{p.name}: {layer.strip()}")
    assert not bad, "a drop shadow must be a --drop-* name from tokens.css: " + ", ".join(bad[:20])


SPACE_STEPS = (2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 28, 32)     # owner 2026-12-18: «B, мелкая»
SPACE_PROP = re.compile(r"(?<![\w-])(?:(?:padding|margin)(?:-(?:top|right|bottom|left|inline|block)(?:-(?:start|end))?)?"
                        r"|(?:row-|column-)?gap)\s*:\s*([^;}]+)")


def test_spacing_names_are_their_steps():
    tokens = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    named = {int(n): int(v) for n, v in re.findall(r"--sp-(\d+):\s*(\d+)px;", tokens)}
    assert named == {s: s for s in SPACE_STEPS}


def test_spacing_is_named():
    """padding / margin / gap of 2-39 px is a --sp-* name; 0, 1px, 40px and up, negative and fractional numbers stay.
    A pair that must stay exact (a gutter and its pull-back) gets its own name in its rule (--mark-gutter)."""
    bad = []
    for p in CSS:
        if p.name in ("tokens.css", "colorblind.generated.css", "fonts.css"):
            continue
        for m in SPACE_PROP.finditer(_text(p)):
            for n in re.findall(r"(?<![\w.-])(\d+)px\b", m.group(1)):
                if 2 <= int(n) < 40:
                    bad.append(f"{p.name}: {m.group(0).strip()}")
    assert not bad, "spacing of 2-39 px must be a --sp-* name from tokens.css: " + ", ".join(bad[:20])


# Text sizes (owner 2026-12-17, variant B): --fs-* in tokens.css. A number is left only where the text is drawn in a pixel
# font (Jersey / Handjet / Radiance — sized to its pixel grid), in two pixel-skin files and in rules whose elements
# get the pixel font from another rule. The count may only go down.
FONT_NUMBERS_MAX = 76
PIXEL_RULE = re.compile(r"font-j|Jersey|Handjet|Radiance|font-dota", re.I)


def test_text_sizes_are_named_outside_the_pixel_fonts():
    numbers = []
    for p in CSS:
        if p.name in ("tokens.css", "colorblind.generated.css", "fonts.css"):
            continue
        for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", _text(p)):
            for v in re.findall(r"(?<![\w-])font-size\s*:\s*(\d+(?:\.\d+)?px)", m.group(2)):
                numbers.append(f"{p.name}: {' '.join(m.group(1).split())[:50]} {v}")
    assert len(numbers) <= FONT_NUMBERS_MAX, (
        f"{len(numbers)} font-size numbers (at most {FONT_NUMBERS_MAX}): use a --fs-* name, or for a pixel font keep "
        "the number and raise nothing — lower FONT_NUMBERS_MAX when you name one")
    for p in CODE:
        for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?px)", _text(p)):
            numbers.append(f"{p.name}: {m.group(0)}")
    code = [n for n in numbers if not n.split(":")[0].endswith(".css")]
    assert not code, "font-size in JS / Python must be a --fs-* name: " + ", ".join(code)


def test_weights_and_line_heights_are_named_outside_the_pixel_fonts():
    """Weight --fw-* (400 / 600 / 700) and line height --lh-* (1 / 1.25 / 1.5), owner 2026-12-17, variant B both. A
    line height in px (fitted to an icon or a box) and 0 stay numbers; pixel-font rules keep their own values."""
    bad = []
    for p in CSS:
        if p.name in ("tokens.css", "colorblind.generated.css", "fonts.css", "pixel-skin.css", "pixel-skin-filters.css"):
            continue
        for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", _text(p)):
            body = m.group(2)
            if PIXEL_RULE.search(body):
                continue
            for v in re.findall(r"(?<![\w-])font-weight\s*:\s*(\d+|bold|normal|lighter|bolder)\b", body):
                bad.append(f"{p.name}: {' '.join(m.group(1).split())[:40]} font-weight {v}")
            for v in re.findall(r"(?<![\w-])line-height\s*:\s*(\d+(?:\.\d+)?)\s*(?:!important)?\s*(?:;|$)", body):
                if float(v):
                    bad.append(f"{p.name}: {' '.join(m.group(1).split())[:40]} line-height {v}")
    assert not bad, "use a --fw-* / --lh-* name: " + ", ".join(bad)


def _declared():
    names = set()
    for p in CSS:
        names |= set(re.findall(r"(--[\w-]+)\s*:", p.read_text(encoding="utf-8")))
    # a per-element value is set in the markup: `style="--pot:63%"` (content/p*.py, tools/patchgen)
    markup = sorted((ROOT / "content").glob("*.py")) + sorted((ROOT / "tools" / "patchgen").glob("*.py"))
    for p in CODE + markup:
        t = p.read_text(encoding="utf-8")
        names |= set(re.findall(r"setProperty\(\s*['\"](--[\w-]+)", t))
        names |= set(re.findall(r"(--[\w-]+)\s*:", t))
    return names


COLOUR = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b|rgba?\([^)]*\)")
COLOUR_SKIP = ("tokens.css", "colorblind.generated.css", "fonts.css")
HAIR_RGB, HAIR_ALPHA = 6, 0.02     # closer than this to a name = the same colour typed by hand


def _rgba(c):
    c = c.lower().replace(" ", "")
    if c.startswith("#"):
        h = c[1:]
        h = "".join(ch * 2 for ch in h) if len(h) in (3, 4) else h
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + ((int(h[6:8], 16) / 255) if len(h) == 8 else 1.0,)
    n = re.findall(r"[\d.]+%?", c)
    if len(n) < 3 or any(x.endswith("%") for x in n):
        return None
    return tuple(int(float(x)) for x in n[:3]) + (float(n[3]) if len(n) > 3 else 1.0,)


def test_colours_that_have_a_name_use_it():
    """Colours: a typed colour equal to a tokens.css name, or within a hair of one, must be that name (2026-12-17).
    Not counted: the tag rules the colour-blind generator recolours (it reads literal colours there) and url(...)."""
    import sys
    sys.path.insert(0, str(ROOT / "scripts" / "gen"))
    from gen_colorblind_css import tag_of
    tok = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    named = {}
    for name, val in re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\))\s*;", tok):
        named.setdefault(_rgba(val), name)
    bad = []
    for p in CSS:
        if p.name in COLOUR_SKIP:
            continue
        t = re.sub(r"url\([^)]*\)", "", _text(p))
        for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", t):
            sel = " ".join(m.group(1).split())
            if sel.startswith("@") or tag_of(sel):
                continue
            for c in COLOUR.findall(m.group(2)):
                v = _rgba(c)
                if v is None:
                    continue
                for w, name in named.items():
                    if _own_colours(p) and PALETTE_NAME.match(name):
                        continue
                    if sum((a - b) ** 2 for a, b in zip(v[:3], w[:3])) ** 0.5 <= HAIR_RGB and abs(v[3] - w[3]) <= HAIR_ALPHA:
                        bad.append(f"{p.name}: {c} -> var({name})")
                        break
    assert not bad, "typed colours that have a name: " + ", ".join(bad[:20])


NEAR_DE = 6     # owner 2026-12-18, variant B: a colour this close (Lab dE76) to a name is that name
# the palette of colours with a meaning (owner 2026-12-18, palette B); Hero Lab (game colours) and Terrain (map layers)
# keep their own colours, so the palette names are not asked of them
PALETTE_NAME = re.compile(r"--(?:green|red|blue|orange|purple|amber|stone|dusk)-\d+$")


def _own_colours(p):
    return p.name.startswith(("hero-lab", "terrain"))


def _lab(c):
    def lin(u):
        u /= 255
        return ((u + 0.055) / 1.055) ** 2.4 if u > 0.04045 else u / 12.92
    r, g, b = map(lin, c)
    x = (r * .4124 + g * .3576 + b * .1805) / .95047
    y = r * .2126 + g * .7152 + b * .0722
    z = (r * .0193 + g * .1192 + b * .9505) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116   # noqa: E731
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def test_colours_near_a_name_use_it():
    """Colours step 4 (owner 2026-12-18, variant B): a solid colour within dE 6 of a solid tokens.css colour, or a
    see-through one within dE 6 of a --x-rgb base, is that name (black and white too: --black / --white). Tag rules
    (read by the colour-blind generator) and url(...) are not counted."""
    import math
    import sys
    sys.path.insert(0, str(ROOT / "scripts" / "gen"))
    from gen_colorblind_css import tag_of
    tok, bases = _bases()
    solid = {n: _rgba(v)[:3] for n, v in re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{3,8})\s*;", tok) if _rgba(v)[3] == 1}
    pools = {True: {n: _lab(c) for n, c in solid.items()}, False: {n: _lab(c) for n, c in bases.items()}}
    bad = []
    for p in CSS:
        if p.name in COLOUR_SKIP:
            continue
        t = re.sub(r"url\([^)]*\)", "", _text(p))
        for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", t):
            sel = " ".join(m.group(1).split())
            if sel.startswith("@") or ":root" in sel or tag_of(sel):
                continue
            for c in COLOUR.findall(m.group(2)):
                v = _rgba(c)
                if v is None or v[3] == 0 or 0.97 <= v[3] < 1:
                    continue
                lv = _lab(v[:3])
                pool = {n: x for n, x in pools[v[3] == 1].items() if not (_own_colours(p) and PALETTE_NAME.match(n))}
                name, d = min(((n, math.dist(lv, x)) for n, x in pool.items()), key=lambda t: t[1])
                if d <= NEAR_DE:
                    bad.append(f"{p.name}: {c} -> {name}")
    assert not bad, "a colour this close to a name must be that name: " + ", ".join(bad[:20])


def test_colours_outside_hero_lab_and_terrain_are_named():
    """Colours step 5 (owner 2026-12-18, palette B): outside Hero Lab (game colours), Terrain (map layers) and the tag
    rules (colour-blind generator) a colour is a tokens.css name; a nearly solid 0.97-0.99 shade may stay typed."""
    import sys
    sys.path.insert(0, str(ROOT / "scripts" / "gen"))
    from gen_colorblind_css import tag_of
    bad = []
    for p in CSS:
        if p.name in COLOUR_SKIP or p.name.startswith(("hero-lab", "terrain")):
            continue
        t = re.sub(r"url\([^)]*\)", "", _text(p))
        for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", t):
            sel = " ".join(m.group(1).split())
            if sel.startswith("@") or ":root" in sel or tag_of(sel):
                continue
            for c in COLOUR.findall(m.group(2)):
                v = _rgba(c)
                if v is not None and v[3] != 0 and not 0.97 <= v[3] < 1:
                    bad.append(f"{p.name}: {c}")
    assert not bad, "a colour must be a tokens.css name (take the nearest palette shade): " + ", ".join(bad[:20])


def _bases():
    tok = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    return tok, {n: tuple(int(x) for x in v.split()) for n, v in re.findall(r"(--[\w-]+)-rgb:\s*(\d+ \d+ \d+);", tok)}


def test_bare_channel_names_equal_their_colours():
    tok, bases = _bases()
    assert len(bases) >= 10
    for name, rgb in bases.items():
        m = re.search(re.escape(name) + r":\s*(#[0-9a-fA-F]{6}|rgba?\([^)]*\))\s*;", tok)
        assert m and _rgba(m.group(1))[:3] == rgb, f"{name}-rgb is not {name}"


def test_see_through_colours_use_their_base_name():
    """A see-through colour whose base is a named colour is rgb(var(--x-rgb) / alpha) (2026-12-17): the gold had 23
    transparencies typed as numbers, so a change of the gold missed every glow."""
    import sys
    sys.path.insert(0, str(ROOT / "scripts" / "gen"))
    from gen_colorblind_css import tag_of
    _tok, bases = _bases()
    bad = []
    for p in CSS:
        if p.name in COLOUR_SKIP:
            continue
        t = re.sub(r"url\([^)]*\)", "", _text(p))
        for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", t):
            sel = " ".join(m.group(1).split())
            if sel.startswith("@") or tag_of(sel):
                continue
            for c in COLOUR.findall(m.group(2)):
                v = _rgba(c)
                if v is None or v[3] >= 1:
                    continue
                for name, rgb in bases.items():
                    if _own_colours(p) and PALETTE_NAME.match(name):
                        continue
                    if sum((a - b) ** 2 for a, b in zip(v[:3], rgb)) ** 0.5 <= HAIR_RGB:
                        bad.append(f"{p.name}: {c} -> rgb(var({name}-rgb) / {v[3]:g})")
                        break
    assert not bad, "see-through colours typed by hand: " + ", ".join(bad[:20])


ALPHA_STEPS = {0.06, 0.12, 0.25, 0.5, 0.75, 0.95}     # owner 2026-12-18: «давай 6»


def test_see_through_shades_are_on_the_six_steps():
    bad = []
    for p in CSS:
        for m in re.finditer(r"rgb\(\s*var\((--[\w-]+-rgb)\)\s*/\s*([\d.]+)\s*\)", _text(p)):
            a = float(m.group(2))
            if a not in ALPHA_STEPS and a < 0.97:
                bad.append(f"{p.name}: {m.group(0)}")
    assert not bad, "transparency off the scale 0.06 0.12 0.25 0.5 0.75 0.95: " + ", ".join(bad[:20])


def test_every_named_value_used_is_declared():
    names = _declared()
    missing = set()
    for p in CSS + CODE:
        for m in re.finditer(r"var\(\s*(--[\w-]+)\s*(,)?", _text(p)):
            if m.group(1) not in names and not m.group(2):       # var(--x, fallback) is allowed to be unset
                missing.add(f"{p.name}: {m.group(1)}")
    assert not missing, "var(--...) of a name declared nowhere: " + ", ".join(sorted(missing))
