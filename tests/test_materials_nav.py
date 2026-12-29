"""Materials groups open their Changes page and list it first (owner 2026-10-21)."""
import os
import sys
from pathlib import Path

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

from patch import site_common as site


def test_each_group_opens_its_changes_page_and_lists_it_first():
    groups = {g[0]: g for g in site.MATERIALS_GROUPS}
    for key, page in (("heroes_grp", "hero_changes.html"), ("items_grp", "item_changes.html"),
                      ("creeps_grp", "unit_changes.html")):
        _key, _label, href, children = groups[key]
        assert href == page and children[0][2] == page


def test_materials_tab_opens_hero_changes():
    # Owner 2026-11-16: Materials opens Hero Changes, groups Heroes, Creeps, Items, Terrain, Structures.
    assert dict((k, h) for k, _l, h in site.NAV_TABS)["materials"] == "hero_changes.html"
    # Owner 2026-11-19: AoE Increase and Item Potency under a Mechanics tab; Structures marked beta
    assert [g[1] for g in site.MATERIALS_GROUPS] == ["Heroes", "Creeps", "Items", "Terrain", "Mechanics", "Structures"]
    html = site.render_materials_subnav("hero_changes")
    assert html.index('href="hero_changes.html">Hero Changes') < html.index('href="heroes_stats.html">Hero Stats')
    mech = dict((g[0], g) for g in site.MATERIALS_GROUPS)["mechanics_grp"][3]
    assert [c[0] for c in mech] == ["aoe_increase", "item_potency", "dormant_curio", "runes", "formulas"]
    assert '>Structures<span class="nav-soon-tag nav-beta-tag">beta</span>' in html


def _pages(groups):
    for _key, _label, href, children in groups:
        yield href
        for child in children or ():
            yield child[2]
            yield from (c[2] for c in (child[3] if len(child) > 3 else ()))


def test_every_page_of_the_site_menu_has_a_button_on_the_home_page(tmp_path, monkeypatch):
    """Owner 2026-12-19 (the home page's folders had fallen behind the menu: no Mechanics, Unit Abilities, Terrain
    Stats, Structures): every page the Materials menu lists is a link on index.html; Lane Creeps / Summons open
    Unit Stats on their group."""
    from patch import index_page
    monkeypatch.setattr(site, "DIST_DIR", str(tmp_path))
    index_page.save_index_html()
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    pages = {site.latest_terrain_href() if p == site.TERRAIN_LATEST else p for p in _pages(site.MATERIALS_GROUPS)}
    missing = sorted(p for p in pages if f'href="{p}"' not in html)
    assert not missing, f"no home page button for {missing}"
    assert 'href="units_stats.html#lane"' in html and 'href="units_stats.html#summon"' in html
    assert "support-btn support-soon" not in html           # no dead "soon" buttons left
    for panel in ("creeps", "items", "heroes", "mechanics", "terrain", "support"):
        assert f'data-panel="{panel}"' in html and f'data-panel-open="{panel}"' in html
    import re
    for icon in set(re.findall(r'src="(icons/ui/gothic/[^"]+)"', html)):
        assert (Path(_ROOT) / icon).exists(), icon


def test_index_creeps_panel_links_unit_changes():
    # The Creeps tile on the main page opens Unit Changes, like Heroes / Items open their Changes (owner 2026-10-21).
    from pathlib import Path
    src = Path(__file__).resolve().parents[1].joinpath("patch", "index_page.py").read_text(encoding="utf-8")
    panel = src[src.index("creeps_panel = ("):src.index("heroes_panel = (")]
    assert "'unit_changes.html', 'icon_changes_unit.png'" in panel
    assert Path(__file__).resolve().parents[1].joinpath("icons", "ui", "gothic", "icon_changes_unit.png").exists()
