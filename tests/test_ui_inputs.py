"""Every text / number field of the site wears the one pixel frame (the owner 2026-12-17, variant B of the UI
inventory: the Mana Items price fields were a bare underline, the patch formula fields a thin rounded box, next to
the framed Upgrade field of Unit Stats). The frame: a 2-px border drawn by var(--px-edge), square corners, the
pixel field colour. The text font of each field is its own (B kept it), so only the frame is checked."""
import re

from patch.css_bundle import read_css

# the site's text / number fields (Hero Lab's level circle and bauble counter are in-game pieces, not fields)
FIELDS = (".upg-input", ".mr-price-input", ".formula-input", ".search-box input", ".hl-picker-search")
FRAME = ("border-image: var(--px-edge) 2 stretch", "border-radius: 0", "var(--px-field)")


def _rules(css, selector):
    """Bodies of every rule whose selector list names `selector` exactly (not a longer class)."""
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sels = [s.strip() for s in m.group(1).split(",")]
        if selector in sels:
            out.append(m.group(2))
    return out


def test_every_field_has_the_pixel_frame():
    css = re.sub(r"/\*.*?\*/", "", read_css(), flags=re.S)
    for field in FIELDS:
        body = " ".join(_rules(css, field))
        body = re.sub(r"\s+", " ", body)
        for part in FRAME:
            assert part in body, f"{field}: no `{part}`"


def test_no_field_rule_brings_back_a_rounded_or_underline_box():
    css = re.sub(r"/\*.*?\*/", "", read_css(), flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        sels = m.group(1)
        if not re.search(r"\.(?:upg-input|mr-price-input|formula-input)\b(?![\w-])", sels):
            continue
        body = m.group(2)
        assert not re.search(r"border-radius:\s*[1-9]", body), sels.strip()
        assert not re.search(r"border(?:-bottom)?:\s*1px", body), sels.strip()


def test_card_names_are_in_the_font_of_the_tabs():
    """Owner 2026-12-29: "а почему мы не берём шрифт, как в заголовках вкладок?", then "и в др. страницах тоже"."""
    css = re.sub(r"/\*.*?\*/", "", read_css(), flags=re.S)
    for name in (".ipot-title", ".ipot-rule-h", ".rn-card h4", ".rn-lane-name b", ".fm-head h3", ".fm-list button", ".cal-ig-title"):
        rules = [body for heads, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if name in [h.strip() for h in heads.split(",")]]
        fonts = [f for body in rules for f in re.findall(r"font-family:\s*([^;]+)", body)]
        assert fonts == ["var(--font-j10)"], (name, fonts)
