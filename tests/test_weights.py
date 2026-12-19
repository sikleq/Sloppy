"""Weights (patch/weights.py + the scoring hooks in patch/elements.py) — regression tests for the
2026-09-25 audit (docs/weights.md "Audit 2026-09-25")."""
from patch.js_bundle import read_js
import os
import re

import pytest

import patch.weights as W
from patch.badges import b, t
from patch.state import _State

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def v741():
    _State.current_patch_version = "7.41"
    _State.current_ability_slug = None
    _State.current_ability_innate = False
    yield
    _State.current_ability_slug = None
    _State.current_ability_innate = False


def _cell(key, ver="7.41"):
    return _State.dynamics[key]["patches"][ver]


# ---- context -------------------------------------------------------------------------------

def test_ability_context_does_not_leak_into_the_next_entity(v741):
    """The previous hero's ability slug gave Tormentor rows Wraith King's ultimate x1.3."""
    from patch.elements import ability, hero_header
    from patch.enchants import enchant_header
    from patch.row_scores import _row_ctx
    hero_header("Wraith King")
    ability("Reincarnation", slug="skeleton_king_reincarnation")
    assert _row_ctx("x")["ability"] == "skeleton_king_reincarnation"
    enchant_header("Titanic")
    assert _row_ctx("x")["ability"] is None
    assert W.context_multiplier(_row_ctx("x")) == 1.0


def test_ultimates_read_from_741f_kv_layout():
    """7.41f moved hero abilities under DOTAHeroes -> hero -> AbilityDefinitions."""
    ults = W.ultimates()
    assert {"antimage_mana_void", "skeleton_king_reincarnation", "enigma_black_hole"} <= ults
    assert len(ults) >= 120


# ---- magnitude -----------------------------------------------------------------------------

def test_small_change_floor_uses_the_last_level_that_changed():
    # max rank unchanged (15s -> 15s): the change is 20 -> 18s at level 3, not "0 s"
    assert W._small_change_damp("Cooldown decreased from 30/25/20/15s to 24/21/18/15s") == 1.0
    assert W._small_change_damp("Cooldown decreased from 140/120/100s to 120/110/100s") == 1.0
    assert W._small_change_damp("Duration increased from 1.2s to 1.3s") == pytest.approx(0.35 * 0.6)


def test_short_times_and_niche_numbers_are_not_the_heaviest_rows():
    """2026-09-26: "Morph Replicate sub-ability cooldown 1s -> 2s" (-3.60) and "Skeleton Building Damage
    penalty 25% -> 75%" (-3.63) were the heaviest hero rows of all four patches."""
    assert W._small_change_damp("Linger duration decreased from 2s to 1s") == pytest.approx(0.6 * 0.6)
    assert W._small_change_damp("Duration decreased from 5s to 4s") == pytest.approx(0.6)
    assert W._small_change_damp("Duration decreased from 60s to 18s") == 1.0
    big = W.row_scores("Damage penalty increased from 25% to 75%", {"nerf"}, b(25, 75, l=True))[0]
    niche = W.row_scores("Skeleton Building Damage penalty increased from 25% to 75%", {"nerf"}, b(25, 75, l=True))[0]
    assert niche == pytest.approx(big * W.NICHE_W, abs=0.01)
    assert W._small_change_damp("Damage to Healing rescaled from 20% to 10/15/20/25%") == 1.0


def test_signal_j_is_not_inflated_by_hero_base_stats():
    """J was fitted with hero base-stat events pooled in (tiny % steps -> huge u), then applied to
    spell rows: "Base Damage 270 -> 240" weighed 2.6x "Damage 270 -> 240"."""
    j = W._WJ["J"]
    assert "base_u" in j and j["base_u"]["base_damage"] > 2 * j["u"]["base_damage"]
    badge = b(270, 240)
    spell_base, _ = W.row_scores("Base Damage decreased from 270 to 240", {"nerf"}, badge)
    plain_dmg, _ = W.row_scores("Damage decreased from 270 to 240", {"nerf"}, badge)
    assert spell_base < 0 and plain_dmg < 0
    assert abs(spell_base) / abs(plain_dmg) < 1.5


@pytest.mark.parametrize("text,kind", [
    ("Jex return speed increased from 600 to 800", "move_speed"),
    ("Turn Speed Manipulation increased from 40% to 60%", "turn_rate"),
    ("Cast Speed Manipulation increased from 40% to 60%", "cast_point"),
    ("Health Cost per second decreased from 6% to 5%", "health"),
    ("Katana Base Attack Rate increased from 1.4s to 1.5s", "attack_speed"),
    ("Cost decreased from 250 to 225", "cost"),
])
def test_classifier_fixes(text, kind):
    assert W.classify(text) == kind


# ---- items: gold scale ---------------------------------------------------------------------

def _item_ctx(item, version):
    return {"kind": "item", "item": item, "version": version}


def test_item_gold_prices_only_the_items_own_stat_line():
    # an active's bonus / a dominated creep's speed are not the item's movement speed stat
    assert W._item_gold_fraction("Glimmer Bonus Movement Speed decreased from 40 to 20",
                                 _item_ctx("glimmer_cape", "7.38b")) is None
    assert W._item_gold_fraction("Dominated Creep movement speed decreased from 380 to 370",
                                 _item_ctx("helm_of_the_dominator", "7.39e")) is None
    assert W._item_gold_fraction("Arctic Blast damage increased from 200 to 260",
                                 _item_ctx("shivas_guard", "7.41")) is None
    assert W._item_gold_fraction("Movement Speed bonus decreased from +20 to +15",
                                 _item_ctx("wind_lace", "7.38")) > 0
    assert W._item_gold_fraction("Bonus Mana Regen decreased from +1.4 to +1.25",
                                 _item_ctx("urn_of_shadows", "7.40")) > 0


def test_item_cost_rows_on_the_gold_scale():
    ctx = _item_ctx("bfury", "7.41")
    text = "Recipe cost decreased from 600 to 400. Total cost unchanged at 3900g"
    assert W._item_gold_fraction(text, ctx) == 0.0
    assert W.row_scores(text, {"buff"}, b(600, 400, l=True), ctx) == (0.0, 0.0)
    # a basic item's "Cost" is its total cost: same scale as "Total cost A -> B"
    clarity = _item_ctx("clarity", "7.40")
    assert W._item_gold_fraction("Cost increased from 50 to 60", clarity) == pytest.approx(
        W._item_gold_fraction("Total cost increased from 50 to 60", clarity))


def test_total_cost_unchanged_in_the_inline_note_zeroes_the_row(v741):
    from patch.elements import inline_note, item_header, li
    _State.current_patch_version = "7.41e"
    item_header("Shiva's Guard")
    li("Recipe cost decreased from 1350 to 1250", b(1350, 1250, l=True),
       extra=inline_note("Total cost unchanged at 4500g"))
    cell = _cell("item|shivas-guard", "7.41e")
    assert cell["buff"] == 1 and cell.get("w", 0) == 0 and cell.get("v", 0) == 0


# ---- cards that are not li() rows ----------------------------------------------------------

def test_item_property_panes_are_scored(v741):
    """properties_change rows were tallied with scores (0, 0)."""
    from patch.elements import item_header
    from patch.cards_item_stats import properties_change
    item_header("Blade Mail")
    properties_change(old=[("BUFF", "+6 Armor")], new=[("", "+7 Armor", b(6, 7))])
    cell = _cell("item|blade-mail")
    assert cell["buff"] == 1
    # +1 armor priced in gold against the item cost, like the li() row "Armor bonus +6 -> +7"
    same, _ = W.row_scores("Armor bonus increased from +6 to +7", {"buff"}, b(6, 7),
                           {"kind": "item", "item": "blade_mail", "version": "7.41"})
    assert cell["w"] == pytest.approx(same, abs=1e-3) and cell["w"] > 0


def test_item_property_new_and_del_score_like_new_del_rows(v741):
    from patch.elements import item_header
    from patch.cards_item_stats import properties_change
    item_header("Arcane Boots")
    properties_change(old=[("DEL", "+250 Health")], new=[("NEW", "+125 Mana")])
    cell = _cell("item|arcane-boots")
    assert cell["new"] == 1 and cell["del"] == 1 and cell["v"] > 0


def test_ability_and_facet_cards_add_volume(v741):
    from patch.elements import hero_header
    from patch.cards_ability_change import ability_change
    hero_header("Shadow Fiend")
    ability_change({"name": "Frenzy", "slug": "nevermore_frenzy", "desc": ["old"]},
                   {"name": "Frenzy", "slug": "nevermore_frenzy", "desc": ["new"]}, tag="rework")
    cell = _cell("hero|shadow-fiend")
    assert cell["rework"] == 1 and cell.get("w", 0) == 0 and cell["v"] > 0
    assert _State.current_ability_slug == "nevermore_frenzy"     # rows below belong to it
    ability_change(None, {"name": "Raze", "slug": "nevermore_shadowraze1", "desc": ["x"]}, tag="new")
    cell = _cell("hero|shadow-fiend")
    assert cell["new"] == 1 and cell["w"] > 0


# ---- matrix JS -----------------------------------------------------------------------------

def _row_lines_body():
    js = read_js()
    body = js[js.index("function dynDrawRowLines"):]
    return body[:body.index("\n  }\n")]


def test_matrix_line_ignores_hidden_neighbour():
    """"Hide old": hidden columns must not feed the wave or its scale."""
    assert re.search(r"tds = \[\.\.\.tr\.children\]\.filter\([^;]*getClientRects\(\)\.length > 0", _row_lines_body(), re.S)


def test_matrix_wave_colour_is_the_patch_change_and_never_breaks():
    """Owner 2026-11-24: colour = that patch's buff / nerf (not the side of the axis);
    one continuous line per row, quiet patches a neutral line."""
    body = _row_lines_body()
    assert "const side = v > 0 ? 'up' : 'down'" in body
    assert "class: 'quiet'" in body
    assert "dynSmoothPath([[0, mid]" in body


def test_pull_strength_is_not_the_strength_attribute():
    assert W.classify("Leash pull strength growth increased from 0.5 to 1.5") == "silence"
    assert W.classify("Bonus Strength increased from 10 to 12") == "stats"


def test_a_row_without_numbers_is_not_half_a_numbered_one():
    plain = W.row_scores("Toggling is no longer disabled by silence", {"buff"}, t("BUFF"))[0]
    assert plain == pytest.approx(W.weight_of(W.classify("Toggling is no longer disabled by silence"))
                                  * W.NUMBERLESS_W * W._DIR["buff"], abs=0.01)


# ---- audit 2026-11-10 (docs/weights.md "Audit 2026-11-10") -------------------------------------

def test_chosen_weight_numbers_stay_as_chosen():
    """Numbers set by blind-judge sweeps (docs/weights.md). Doubling the item gold scale or moving the niche factor
    changed every weight on the site and no test failed (test audit 2026-12-19): change one only with a new sweep."""
    assert (W.ITEM_GOLD_K, W.ITEM_GOLD_W, W.ITEM_ROW_CAP, W.ITEM_ABILITY_F) == (10.0, 0.6, 1.0, 0.6)    # 2026-09-26
    assert (W.NICHE_W, W.NUMBERLESS_W, W.MANA_COST_F) == (0.5, 2.0, 0.35)


@pytest.mark.parametrize("x,y", [(0.5, 0.5), (1.0, 1.0), (1.5, 1.41), (2, 1.69), (3, 2.10), (6, 2.79), (10, 2.79)])
def test_one_row_grows_linearly_to_one_then_slowly(x, y):
    """The soft ceiling of one row, the table in _compress's own description."""
    assert W._compress(x) == pytest.approx(y, abs=0.01)


def test_hero_mana_cost_is_scaled_down_on_signal_j():
    """Blind judges rated mana-cost rows at half of what J gave them ("Mana Cost 25 -> 0" was +2.96)."""
    net = W.row_scores("Mana Cost decreased from 100 to 80", {"buff"}, b(100, 80, l=True))[0]
    assert net == pytest.approx(0.473, abs=0.01)       # a number: the formula of the code would follow any change of it
    zero = W.row_scores("Mana Cost decreased from 25 to 0", {"buff"}, b(25, 0, l=True))[0]
    # was the row ceiling 2.79, then 2.22 at x0.5; x0.35 since 2026-11-11 (pro drafts + both judge samples)
    assert W.MANA_COST_F == 0.35 and zero == pytest.approx(1.86, abs=0.01)


def test_mixed_rescale_is_sized_by_its_net_change():
    """Tiny 7.38c "Movement Speed Bonus 10/20/30 -> 15" (+50/-25/-50) was sized by the max rank alone (-50%)."""
    badge = b([10, 20, 30], 15)
    assert W._row_pcts("Movement Speed Bonus rescaled from 10/20/30 to 15", badge) == [pytest.approx(25.0)]
    # the net change wins when it is more than half the max-rank step
    badge = b([20, 30, 40, 50], [60, 70, 80, 45])
    signed = [200, 133, 100, -10]
    assert W._row_pcts("Damage rescaled from 20/30/40/50 to 60/70/80/45", badge) == [
        pytest.approx(sum(signed) / 4, abs=1)]
    # one direction only: unchanged rule (max rank)
    assert W._row_pcts("Damage increased from 10/20/30 to 20/30/40", b([10, 20, 30], [20, 30, 40])) == [33.0]


def test_own_illusions_are_not_niche_but_damage_to_illusions_is():
    badge = b(30, 20)
    core = W.row_scores("Illusion Damage decreased from 30% to 20%", {"nerf"}, badge)[0]
    plain = W.row_scores("Damage decreased from 30% to 20%", {"nerf"}, badge)[0]
    target = W.row_scores("Damage to illusions decreased from 30% to 20%", {"nerf"}, badge)[0]
    assert core == pytest.approx(plain, abs=0.01)
    assert target == pytest.approx(plain * W.NICHE_W, abs=0.01)
    creeps = W.row_scores("Creep damage decreased from 30% to 20%", {"nerf"}, badge)[0]
    assert creeps == pytest.approx(plain * W.NICHE_W, abs=0.01)


@pytest.mark.parametrize("text,kind", [
    ("Trap vision radius decreased from 400 to 250", "vision"),
    ("Vision and True Sight radius increased from 500 to 600", "vision"),
    ("Daytime Vision Range increased from 1600 to 1800", "vision"),
    ("Radius increased from 300 to 400", "range"),
])
def test_vision_radius_is_vision(text, kind):
    assert W.classify(text) == kind


def test_adoption_window_runs_past_a_sub_patch_days_later():
    """7.41a came 4 days after 7.41: 7.41 had no window, so its reworks had no signal R."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import fetch_item_adoption as F
    day = 86400
    rel = [(0, "A"), (30 * day, "B"), (34 * day, "Bb"), (60 * day, "C")]
    got = {v: (lo, t, hi) for v, lo, t, hi in F.windows(rel)}
    assert got["B"] == (9 * day, 30 * day, 51 * day)      # after-window runs on past Bb, 21 days
    assert "Bb" not in got                                # its before-window is the short one


def test_a_talent_number_change_weighs_less_than_the_same_change_of_a_spell():
    """Blind judges grade almost every "Level N Talent: X +A -> +B" row 1 of 5 (audit 2026-11-11)."""
    badge = b(20, 40)
    text = "Level 20 Talent: Crippling Fear DPS increased from +20 to +40"
    talent = W.row_scores(text, {"buff"}, badge, {"kind": "hero", "talent": 20})[0]
    spell = W.row_scores("Crippling Fear DPS increased from 20 to 40", {"buff"}, badge, {"kind": "hero"})[0]
    assert talent == pytest.approx(spell * W.context_multiplier({"talent": 20}) * W.TALENT_VALUE_F, abs=0.01)


def test_signal_r_fit_is_a_robust_line_through_non_rework_cells():
    pytest.importorskip("scipy")
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import math
    import fit_signal_r as F
    dyn = {"hero|a": {"patches": {"7.40": {"w": 2.0}, "7.41": {"w": 1.0, "rework": 1}}},
           "hero|b": {"patches": {"7.40": {"w": -1.0}}}, "hero|c": {"patches": {"7.40": {"w": 0.0}}}}
    adoption = {"7.40": {"games": [1000, 1000], "heroes": {"a": [99, 149], "b": [99, 79], "c": [99, 99]}},
                "7.41": {"games": [1000, 1000], "heroes": {"a": [10, 90]}}}
    pts = F.cell_points(dyn, adoption, "hero", "heroes", 20)
    assert len(pts) == 3                                   # the rework cell is left out
    got = F.fit(pts)
    assert got["drift"] == pytest.approx(0.0, abs=1e-6)
    assert got["slope"] == pytest.approx(math.log(1.5) / 2, abs=0.03)
    # refit 2026-11-11: the old drift 0.095 pulled every hero rework toward a nerf
    assert abs(W.ADOPT_FIT["hero"]["drift"]) < 0.05 and abs(W.ADOPT_FIT["item"]["drift"]) < 0.05


def test_741_has_signal_r_data():
    import json
    for name in ("hero_adoption.json", "item_adoption.json"):
        doc = json.load(open(os.path.join(ROOT, "data", "rules", name), encoding="utf-8"))
        assert "7.41" in doc["versions"]


def test_hero_adoption_counts_picks_and_bans():
    """Signal R for heroes reads the share of drafts that picked OR banned the hero (2026-11-11)."""
    import sqlite3
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import fetch_item_adoption as A
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE matches (match_id INT, start_time INT)")
    con.execute("CREATE TABLE draft_actions (match_id INT, ord INT, team_side INT, is_pick INT, hero_id INT)")
    con.executemany("INSERT INTO matches VALUES (?, ?)", [(1, 100), (2, 200), (3, 900)])
    con.executemany("INSERT INTO draft_actions VALUES (?, ?, 0, ?, ?)",
                    [(1, 0, 0, 7), (1, 1, 1, 8), (2, 0, 1, 7), (3, 0, 1, 7)])
    games, n = A.hero_counts(con, 0, 500, {7: "pudge", 8: "axe"})
    assert games == 2                       # drafts in the window, not player-games
    assert n == {"pudge": 2, "axe": 1}      # banned in match 1, picked in match 2
    import json
    doc = json.load(open(os.path.join(ROOT, "data", "rules", "hero_adoption.json"), encoding="utf-8"))
    v = doc["versions"]["7.41"]
    assert sum(b for b, _ in v["heroes"].values()) > 15 * v["games"][0]   # ~24 picks+bans per draft
