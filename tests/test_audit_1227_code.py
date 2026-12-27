"""Guards of the line-by-line reading of the code (2026-12-27): each test fails on the code as it was before."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.test_roster_guards import LATEST, _abilities, _units  # noqa: E402

SUMMONS_CHECKED = "7.42a"      # the patch data/rules/summon_units.json was gathered from


def _read(path):
    return (ROOT / path).read_text(encoding="utf-8")


# ---------------------------------------------------------------- weights, tables, Changes pages

def test_the_folded_levels_of_a_long_row_count_in_its_weight():
    """7.37e: 35 -> 15/20/25/30/35 is a nerf on four levels of five; only the last one (0%) was read."""
    from patch import weights
    from patch.badges import b
    html = b(35, [15, 20, 25, 30, 35])
    rows = weights._row_pcts("Damage changed from 35 to 15/20/25/30/35", html)
    assert rows == [14.0], html          # the last level that changed, as for a row of four levels
    # the first level has no % (from 0): the last one still counts, not a folded one
    assert weights._row_pcts("Damage increased", b((0, 10, 20, 30, 40), (5, 15, 25, 35, 60))) == [50.0]


def test_an_item_in_two_rows_has_a_history_of_each_row():
    """Arcane Boots: 1.25 without the mana it restores; the history of that row ended at 4.25."""
    from builders import mana_items as m
    hist = m.load_metric_history("regen") if hasattr(m, "load_metric_history") else None
    fn = m._flat_metric
    d = {"mana_regen": 0, "bonus_mana_regen": 1, "replenish_amount": 150, "AbilityCooldown": 50}
    assert fn(d, "regen", "x", None, True) > fn(d, "regen", "x", None, False)
    assert hist is None or any(k.endswith("__active") for k in hist)


def test_every_mana_field_is_kept_in_the_item_files():
    from builders import mana_items as m
    from tools import fetch_stats
    want = set(m.INT_FIELDS) | set(m.ALL_STATS_FIELDS) | set(m.MAX_MANA_FIELDS) | set(m.PASSIVE_REGEN_FIELDS)
    assert "mana_regen_aura" in want                                     # Vladmir's Offering
    assert not want - set(fetch_stats.DEEP_ITEM_FIELDS)


def test_two_blocks_of_one_patch_are_wrapped_apart():
    from builders import entity_changes as ec
    two = '<div class="a"><div>1</div></div>\n<div class="b">2</div>'
    assert ec._top_blocks(two) == ['<div class="a"><div>1</div></div>', '\n<div class="b">2</div>']


# ---------------------------------------------------------------- values written by hand

def _changed(name, old, new):
    return f"{name}: {'new' if old is None else 'gone' if new is None else 'changed'}" if old != new else None


def test_the_summons_table_is_checked_against_the_newest_patch():
    from builders import creeps_summons as cs
    if SUMMONS_CHECKED == LATEST:
        return
    problems = set()
    for e in cs.entries():
        problems.add(_changed(e["npc"], _units(SUMMONS_CHECKED).get(e["npc"]), _units(LATEST).get(e["npc"])))
        a = e["ability"]
        problems.add(_changed(a, _abilities(SUMMONS_CHECKED).get(a), _abilities(LATEST).get(a)))
    problems.discard(None)
    assert not problems, (f"changed between {SUMMONS_CHECKED} and {LATEST}: check these rows of data/rules/summon_units.json "
                          f"(how: summon_units.md), then set SUMMONS_CHECKED = '{LATEST}': {sorted(problems)}")


def test_a_creep_shown_with_its_own_aura_still_has_it():
    from builders import creeps as c
    for short, auras in c.AURA_SELF.items():
        unit = _units(LATEST)[c.CREEP_NAME_TO_NPC[short]]
        own = {unit.get(f"Ability{i}") for i in range(1, 17)}
        for stat, (_op, ability, _key) in auras.items():
            assert ability in own, f"{short} {stat}: {ability} is no longer its ability (creeps.AURA_SELF)"


def test_the_computed_radii_stand_on_these_game_values():
    from builders import aoe_increase as ao
    want = {("viper_nethertoxin", "radius_increase"): [("radius", "value", "400"), ("duration", "value", "6.5 7 7.5 8"),
                                                       ("radius_increase", "special_bonus_unique_viper_nethertoxin_radius", "+25"),
                                                       ("expand_interval", "special_bonus_unique_viper_nethertoxin_radius", "+0.5")],
            ("slardar_slithereen_crush", "puddle_radius"): [("puddle_radius", "value", "325"),
                                                            ("puddle_radius", "special_bonus_scepter", "+75")],
            ("slardar_amplify_damage", "puddle_radius"): [("puddle_radius", "value", "100"),
                                                          ("puddle_radius", "special_bonus_scepter", "x1.8")],
            ("centaur_return", "aura_radius"): [("aura_radius", "value", "1200"),
                                                ("aura_enabled", "special_bonus_unique_centaur_1", "=1")]}
    assert set(ao.COMPUTED_UPGRADE) == set(want), "a new hand-computed radius needs its game values here"
    for (ability, _key), facts in want.items():
        values = _abilities(LATEST)[ability]["AbilityValues"]
        for field, sub, val in facts:
            assert values[field].get(sub) == val, f"{ability}.{field}.{sub}: recompute COMPUTED_UPGRADE"


# ---------------------------------------------------------------- the generator and the new-patch tools

def test_a_mana_cost_row_is_not_the_items_price():
    from tools.patchgen.post_items import _COST_ROW_RE
    assert not _COST_ROW_RE.search('W(li("Disarm Mana Cost decreased from 75 to 25", b(75, 25, l=True)))')
    for text in ("Total cost decreased from 3500 to 2600", "Recipe cost increased from 500 to 600", "Cost decreased by 50"):
        assert _COST_ROW_RE.search(f'W(li("{text}", t("BUFF")))'), text


def test_notes_of_a_hero_of_two_words_are_found():
    from tools.patchgen.data import _load_patchnotes_loc
    if not (ROOT / "data" / "patchnotes_english.txt").exists():
        pytest.skip("no patchnotes_english.txt")
    loc = _load_patchnotes_loc("7.42")
    assert {"crystal_maiden", "ancient_apparition"} <= set(loc) and "crystal" not in loc
    assert any("crystal_maiden_freezing_field" in (v or ()) for v in loc["crystal_maiden"].values())


def test_a_stat_given_twice_keeps_both_rows():
    from tools.patchgen.post_stats import _shared_props_first
    old, new = _shared_props_first([("NERF", "+5 Armor"), ("DEL", "+3 Armor")], [("BUFF", "+7 Armor")])
    assert sorted(t for _k, t in old) == ["+3 Armor", "+5 Armor"] and [t for _k, t in new] == ["+7 Armor"]


def test_the_infographic_reads_todays_icons():
    pytest.importorskip("PIL")            # not in CI
    from tools import patch_infographic as pi
    with pytest.raises(ValueError):
        pi.parse_page("<html></html>")
    assert "(?:_t/)?" in _read("tools/patch_infographic.py") and "swap" in pi.TAG and "swap" in pi.TAG_LABEL


@pytest.mark.parametrize("name", ["build_talent_slots", "build_item_stat_lines", "fit_item_prices"])
def test_a_table_is_not_rebuilt_without_the_game_files(monkeypatch, name):
    import importlib
    from patch import game_files
    if name != "build_talent_slots":
        pytest.importorskip("scipy")      # not in CI
    mod = importlib.import_module(f"tools.{name}")
    monkeypatch.setattr(game_files, "available", lambda: False)
    with pytest.raises(SystemExit) as e:
        mod.main()
    assert e.value.code


def test_the_commands_in_the_docs_name_real_steps():
    from tools import new_patch
    names = {s.name for s in new_patch.plan("9.01", "01.01.2099", "gametracking")}
    assert "item_prices" in names
    for f in ("README.md", "docs/workflow.md", "docs/agent-rules/pages-and-pipeline.md", "tools/new_patch.py"):
        for step in re.findall(r"--from ([a-z_]+)", _read(f)):
            assert step in names, f"{f}: --from {step}"
    table = _read("docs/workflow.md").split("| # | Step |")[1].split("\n\n")[0]
    listed = {n.strip() for row in table.splitlines()[2:] for n in row.split("|")[2].split(",")}
    assert listed == names


# ---------------------------------------------------------------- page scripts and workflows

@pytest.mark.parametrize("part", ["hero-lab.js", "hero-stats.js"])
def test_the_scripts_order_patches_past_7(part):
    js = _read(f"src/js/{part}")
    assert r"match(/^7\." not in js and r"match(/^(\d+)\.(\d+)([a-z]?)/)" in js


def test_scripts_redraw_what_a_filter_moved():
    filters = _read("src/js/changes-filters.js")
    assert "sloppyDrawConnectors()" in filters
    assert "!blocks.length && !abilities.size" in filters       # Flagbearer's General Updates came back
    page = _read("src/js/patch-page.js")
    assert ".observe(document.body)" in page
    assert "drawAbilityChangeConnectors(); " in page.split("function applyFilter")[0]
    assert "dynDrawRowLines(table);" in _read("src/js/patch-dynamics.js").split("applyRowFilters")[1]
    assert "clearInterval(beamInterval); return" not in _read("src/js/index-wall.js")
    assert "groupRows(rows);" not in _read("src/js/creeps-table.js")


def test_new_builds_are_remembered_only_after_they_are_pushed():
    wf = _read(".github/workflows/branch-builds.yml")
    assert wf.index("git push origin data-branch-builds") < wf.index("actions/cache/save")
    assert "ls-remote --exit-code" in wf and "ls-remote --exit-code" in _read(".github/workflows/build.yml")


def test_map_pictures_are_the_listed_ones():
    """A picture no page shows weighs megabytes in the repository (7.36, 7.37c, 7.37d: 15 MB)."""
    listed = set(json.loads(_read("data/map/renders.json"))["pictures"])
    have = {m.group(1) for p in (ROOT / "icons" / "maps").glob("map_*.webp")
            if (m := re.fullmatch(r"map_(.+?)(?:_2k)?\.webp", p.name))}
    assert have == listed


def test_hero_stats_history_has_no_row_without_a_change():
    page = ROOT / "dist" / "heroes_stats.html"
    if not page.exists():
        pytest.skip("site not built")
    rows = [r.split("|") for h in re.findall(r'data-(?:base-)?hist="([^"]*)"', page.read_text(encoding="utf-8"))
            for r in h.split(";") if "|" in r]
    same = [r for r in rows if len(r) > 4 and r[2] in "VC" and r[3] == r[4]]
    assert len(rows) > 1000 and not same, same[:5]
