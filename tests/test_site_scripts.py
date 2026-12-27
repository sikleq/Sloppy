"""The site's own scripts, run in a real browser on the built pages (test audit 2026-12-19: 44 files of src/js were only
ever read as text, so a broken formula in a script failed no test).

Each test sets an input the way a visitor does and compares what the script shows with a number Python works out on
its own: the Unit Stats upgrade with the builder's timeline columns, Hero Lab with the game's attributes, the table
sorter with the rows' data-sort values. Needs the built site (dist/, CI builds it first) and a browser: CI installs
Playwright's Chromium; locally an installed Edge is enough."""
import functools
import http.server
import math
import os
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PAGES = ("units_stats.html", "hero_lab.html", "mana_items.html")

if not all((DIST / p).exists() for p in PAGES):
    if os.environ.get("CI"):
        raise RuntimeError("the site is not built: CI runs build_site.py before the tests")
    pytest.skip("no built site (python build_site.py)", allow_module_level=True)
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    if os.environ.get("CI"):
        raise
    pytest.skip("playwright is not installed", allow_module_level=True)


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def site():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(DIST)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"
    server.shutdown()


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(headless=True)
        except Exception:
            if os.environ.get("CI"):
                raise
            b = p.chromium.launch(channel="msedge", headless=True, args=["--browser-test"])
        yield b
        b.close()


@pytest.fixture
def page(browser, site):
    pg = browser.new_page(viewport={"width": 1600, "height": 900})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto_site = lambda name: (pg.goto(site + name, wait_until="load"), pg.wait_for_timeout(300))
    yield pg
    pg.close()
    assert not errors, f"script errors on the page: {errors}"


def _type(locator, value):
    locator.fill(str(value))
    locator.dispatch_event("input")
    locator.dispatch_event("change")


# ---- Unit Stats: Upgrade -----------------------------------------------------------------------------------------

UPGRADE_ROWS = """L => [...document.querySelectorAll('.creeps-table tbody tr')]
  .filter(tr => tr.querySelector('td.col-tl_hp_' + L) && tr.offsetParent !== null)
  .map(tr => { const t = k => tr.querySelector('td.col-' + k).textContent.trim();
    return [t('name'), t('hp'), t('tl_hp_' + L), t('armor'), t('tl_armor_' + L), t('dmg_avg'), t('tl_dmg_' + L),
            t('as'), t('tl_as_' + L), t('gold'), t('tl_gold_' + L)]; })"""


@pytest.mark.parametrize("step", [1, 4, 8])
def test_upgrade_matches_the_builders_timeline(page, step):
    """Python writes each neutral's HP / armor / damage / attack speed / gold at upgrades 0-8 into the tl_* columns;
    the script's numbers at that upgrade are the same."""
    page.goto_site("units_stats.html")
    _type(page.locator("#upgrade-step"), step)
    rows = page.evaluate(UPGRADE_ROWS, step)
    assert len(rows) > 20
    bad = [r for r in rows if (r[1], r[3], r[5], r[7], r[9]) != (r[2], r[4], r[6], r[8], r[10])]
    assert not bad, f"upgrade {step}: script != builder for {bad[:3]}"


def test_upgrade_box_clamps_and_shows_the_game_time(page):
    page.goto_site("units_stats.html")
    box = page.locator("#upgrade-step")
    _type(box, 10)
    assert box.get_attribute("data-tooltip") == "75:00"            # 10 x 450 s
    _type(box, 99)
    assert box.input_value() == "30" and box.get_attribute("data-tooltip") == "225:00"
    _type(box, 0)
    first = page.evaluate(UPGRADE_ROWS, 0)
    assert all(r[1] == r[2] for r in first)                          # back to the base numbers


# ---- Hero Lab ------------------------------------------------------------------------------------------------------

def _hero(name):
    from patch.meta import latest_stats_version
    from patch.stats import stat_h
    v = latest_stats_version()
    return {k: float(stat_h(name, k, v)) for k in ("AttributeBaseStrength", "AttributeStrengthGain",
                                                     "AttributeBaseAgility", "AttributeAgilityGain",
                                                     "AttributeBaseIntelligence", "AttributeIntelligenceGain")}


def _pick(page, side, hero_id):
    page.click(f".hl-panel[data-side={side}] [data-open-hero-picker]")
    page.click(f'.hl-hero-tile[data-hero-id="{hero_id}"]')
    page.wait_for_timeout(200)


def test_hero_lab_attributes_grow_with_the_level(page):
    from patch import game_constants as g
    s = _hero("Alchemist")
    page.goto_site("hero_lab.html")
    _pick(page, "a", "alchemist")
    _type(page.locator(".hl-panel[data-side=a] .hl-level-input"), 10)
    base = page.evaluate("""() => [...document.querySelectorAll('.hl-total-list')[0]
        .querySelectorAll('.hl-da-base')].map(e => e.textContent.trim())""")
    strength = math.floor(s["AttributeBaseStrength"] + 9 * s["AttributeStrengthGain"])
    agility = math.floor(s["AttributeBaseAgility"] + 9 * s["AttributeAgilityGain"])
    intellect = math.floor(s["AttributeBaseIntelligence"] + 9 * s["AttributeIntelligenceGain"])
    assert base == [str(strength), str(agility), str(intellect)]
    text = page.evaluate("document.querySelectorAll('.hl-total-list')[0].innerText")
    assert f"= {strength * int(g.hp_per_strength(primary=True))} HP" in text
    assert f"= {agility * g.ARMOR_PER_AGI:.2f} Armor" in text


def test_hero_lab_tinker_item_cooldown_is_one_percent_per_three_intelligence(page):
    """Sonnet check 2026-11-21: Eureka! gave the whole Intelligence, uncapped."""
    s = _hero("Tinker")
    page.goto_site("hero_lab.html")
    _pick(page, "a", "tinker")
    _type(page.locator(".hl-panel[data-side=a] .hl-level-input"), 10)
    intellect = math.floor(s["AttributeBaseIntelligence"] + 9 * s["AttributeIntelligenceGain"])
    row = page.evaluate("""() => [...document.querySelectorAll('.hl-total-list')[0].querySelectorAll('.hl-ds-row')]
        .find(r => r.querySelector('.hl-ds-name').textContent === 'Item CDR').querySelector('.hl-ds-bon-pos')
        .textContent""")
    assert row == f"+{min(intellect // 3, 60)}.0%"


# ---- the table sorter (every Materials table) ---------------------------------------------------------------------

ORDER = """() => [...document.querySelector('.mr-table tbody').rows].map(tr => tr.textContent.trim().slice(0, 40))"""
COLUMN = """i => [...document.querySelector('.mr-table tbody').rows].map(tr => {
    const td = tr.children[i]; const v = td && td.dataset.sort; return v === undefined || v === '' ? null : v; })"""


def test_a_header_sorts_best_first_then_reversed_then_back(page):
    page.goto_site("mana_items.html")
    heads = page.locator(".mr-table thead th.sortable")
    original = page.evaluate(ORDER)
    for i in range(heads.count()):
        th = heads.nth(i)
        if th.evaluate("e => e.classList.contains('sort-asc') || e.classList.contains('sort-desc')"):
            continue                                                  # the default column starts mid-cycle
        col = th.evaluate("e => e.cellIndex")
        values = [v for v in page.evaluate(COLUMN, col) if v is not None]
        if len(values) < 3 or not all(_is_num(v) for v in values):
            continue
        th.click()
        down = [float(v) for v in page.evaluate(COLUMN, col) if v is not None]
        th.click()
        up = [float(v) for v in page.evaluate(COLUMN, col) if v is not None]
        th.click()
        assert down == sorted(down, reverse=True) and up == sorted(up), th.inner_text()
        assert page.evaluate(ORDER) == original, "the third click restores the page's order"
        return
    pytest.fail("no numeric sortable column on Mana Items")


def _is_num(v):
    try:
        float(v)
        return True
    except ValueError:
        return False


def test_hero_stats_page_is_built_with_the_scripts_own_numbers(page):
    """The table as built (its history ends at these numbers) against the script at level 1: the innates of Luna,
    Sven, Ursa, Rubick, Drow and Medusa's Mana Shield were missing from it (2026-12-27)."""
    page.goto_site("heroes_stats.html")
    count, diff = page.evaluate("""async () => {
      const raw = new DOMParser().parseFromString(await (await fetch('heroes_stats.html')).text(), 'text/html');
      const read = d => { const o = {}; d.querySelectorAll('tr[data-hs-stats]').forEach(tr => {
        const s = JSON.parse(tr.dataset.hsStats).slug;
        tr.querySelectorAll('td[data-col]').forEach(td => { o[s + ' ' + td.dataset.col] = td.textContent.trim(); }); });
        return o; };
      const a = read(raw), b = read(document), keys = Object.keys(a);
      return [keys.length, keys.filter(k => a[k] !== b[k]).map(k => `${k}: built ${a[k]}, script ${b[k]}`)];
    }""")
    assert count > 3000 and not diff, diff[:20]
