"""Hero Lab's hero and item pickers are the Hero Changes / Item Changes grids themselves (owner 2026-12-01:
"сделай сетку выбора героев в hero_lab как в hero_changes по дизайну, с предметами то же самое из item_changes").
They build the same classes, so a change of those pages' look reaches the pickers too."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
JS = (ROOT / "src" / "js" / "hero-lab.js").read_text(encoding="utf-8")
CSS = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "src" / "css").glob("*.css"))


def _hero_picker_markup() -> str:
    start = JS.index("function heroPickerMarkup(")
    return JS[start:JS.index("\n  }\n", start)]


def test_hero_picker_uses_the_hero_changes_grid():
    m = _hero_picker_markup()
    for cls in ('class="ec-hgrid"', "ec-hcol ec-hcol-", 'class="ec-group-title"', 'class="ec-group-icon"',
                'class="ec-hcards"', "ec-card ec-card-hero"):
        assert cls in m, cls
    assert "hl-hero-grid\"" not in m and "<header>" not in m          # the old Hero Lab grid is gone


def test_old_hero_picker_styles_are_gone():
    assert not re.search(r"\.hl-hero-grid\b(?!-wrap)", CSS)
    assert not re.search(r"\.hl-hero-group-(str|agi|int|uni)\b", CSS)
    assert ".hl-hero-tile:hover img" not in CSS                     # hover is the Changes card's own


def test_item_picker_has_two_categories_per_row_like_item_changes():
    assert 'repeat(3, 1fr)' not in CSS.split('.ec-shop[data-panels="2"] .ec-ipanel-body', 1)[-1][:40]
    assert ".hl-item-picker-card.ec-shop-card.is-wide" in CSS
    assert "ecShopMarkup(panels)" in JS


def test_pickers_fit_a_phone():
    """2026-12-01 check: on a 375px phone the hero picker stuck out 8px (card 100vw - 20px inside the overlay's 28px
    padding) and the shop kept both panels side by side (26px item tiles)."""
    stats_css = (ROOT / "src" / "css" / "hero-lab-stats.css").read_text(encoding="utf-8")   # not glob order: CI's differs
    card = stats_css[stats_css.index("\n.hl-picker-card {"):]
    assert "max-width: 100%" in card[:card.index("}")]
    assert re.search(r"\.hl-overlay\.is-open\s*\{\s*padding:\s*var\(--sp-10\)", CSS)
    assert not re.search(r"^\.ec-shop\[data-panels=\"2\"\]\s*\{\s*grid-template-columns:\s*1fr 1fr", CSS, re.M)
    assert re.search(r"@media \(min-width: 1101px\) \{ \.ec-shop\[data-panels=\"2\"\]", CSS)
    assert re.search(r"\.hl-overlay\.is-open \{[^}]*grid-template-columns: minmax\(0, 1fr\)", CSS)   # else max-width: 100% is moot
    assert "min-width: 380px" not in CSS                                    # the enchant picker on a phone
