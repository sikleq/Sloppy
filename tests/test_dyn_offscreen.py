"""Hero / Item Dynamics: the frozen column widths (dyn-offscreen.js, for skipping off-screen rows) are taken only
after the matrix is laid out, and again after every layout.

2026-12-18: the freeze ran 60 ms after page load, the layout after the data fetch, so in about half the loads it
froze all 120 patch columns (5034px) before "Hide old" hid 90 of them; the 30 shown columns stretched to ~160px with
a sideways scroll in the table. Rounding each frozen width also put Hero Dynamics 7px past its box (30 x 40.77px)."""
import pathlib
import re

JS = pathlib.Path(__file__).resolve().parents[1] / "src" / "js"


def _code(name):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", (JS / name).read_text(encoding="utf-8"), flags=re.S)


def test_widths_are_frozen_on_each_layout_not_on_a_load_timer():
    off = _code("dyn-offscreen.js")
    assert "addEventListener('dyn:laid-out', pin)" in off
    assert "setTimeout" not in off and "'load'" not in off


def test_old_frozen_widths_are_cleared_and_new_ones_kept_exact():
    off = _code("dyn-offscreen.js")
    assert "table.style.width = '';" in off and "h.style.minWidth = '';" in off
    assert "Math.round" not in off


def test_the_layout_says_when_it_is_done():
    dyn = _code("patch-dynamics.js")
    layout = dyn[dyn.index("const layout = () => {"):]
    layout = layout[:layout.index("};")]
    assert "dynLayoutMatrix(table" in layout and "table.dispatchEvent(new CustomEvent('dyn:laid-out'))" in layout
