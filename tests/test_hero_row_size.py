"""Hero rows are sized by Valve's own steps (owner 2026-12-27; docs/weights.md "Hero rows by Valve's own steps")."""
import json
import os

import pytest

from patch import hero_row_size as S
from patch import weights as W
from tools import build_step_history as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERO = {"kind": "hero", "version": "7.42"}


def test_chosen_numbers_stay_as_chosen():
    """Set on the pros' pick + ban shift after 92 patches: change one only with that check run again."""
    assert (S.HERO_SCALE, S.SPREAD, S.STEP_LOW, S.STEP_RANGE) == (0.68, 1.5, 0.62, 0.76)
    assert S.PLACE_F["talent"] == 0.55 and S.PLACE_F["ability"] == 1.1


def test_a_bigger_step_never_weighs_less():
    sizes = [S.row_size("Damage increased", "damage", HERO, [p]) for p in (1, 5, 10, 15, 20, 40, 80, 300)]
    assert sizes == sorted(sizes) and sizes[-1] > 2.5 * sizes[0]


def test_the_usual_step_of_valve_is_in_the_middle():
    for kind in ("damage", "cooldown", "mana_cost"):
        median = S._STEPS["pct"][f"ability|{kind}"]["q"][10]
        assert 0.35 < S.step_share("pct", "ability", kind, median) < 0.65, kind


def test_step_share_ends_and_unknown_type():
    assert S.step_share("pct", "ability", "damage", 0.0001) == 0.0
    assert S.step_share("pct", "ability", "damage", 10 ** 6) == 1.0
    assert S.step_share("pct", "ability", "no such type", 20) == S.step_share("pct", "ability", "*", 20)
    assert S.step_share("abs", "base_stat", "no such type", 20) is None


def test_a_base_stat_step_by_n_is_read_as_a_step():
    one, five = (S.row_size(f"Base Strength increased by {n}", "stats", dict(HERO, base_stat=True), []) for n in (1, 5))
    assert five > 1.5 * one


def test_rows_that_change_little_in_a_fight_weigh_less():
    row = lambda t: S.row_size(t, "other", HERO, [])
    full = row("No longer applies a strong dispel")
    assert row("Added a visual indicator for the radius") < 0.1 * full
    assert row("Can now be put on alt-cast") < 0.5 * full
    assert row("No longer deals bonus damage to creeps") < full
    assert row("Illusions now benefit from Mana Shield") == full          # the hero's own illusions are his kit


def test_how_pros_skill_a_hero_does_not_move_his_rows(monkeypatch):
    ctx = dict(HERO, ability="axe_battle_hunger")
    before = W.row_scores("Damage decreased by a lot", {"nerf"}, "", ctx)
    monkeypatch.setattr(W, "ability_priority", lambda slug, version=None: 1.3)
    assert W.row_scores("Damage decreased by a lot", {"nerf"}, "", ctx) == before


@pytest.mark.parametrize("note,pct", [("Damage increased from 100/200 to 100/250", 25), ("X from 40% + 1% per level to 30% + 1% per level", 25),
                                      ("Cooldown decreased from 20s to 15s", 25), ("X from 0 to 5", None), ("Reworked", None)])
def test_step_of_a_note(note, pct):
    assert T.step_pct(note) == (pct if pct is None else pytest.approx(pct))


def test_the_table_is_what_the_tool_builds_and_empty_feeds_are_an_error(tmp_path):
    with open(os.path.join(ROOT, "data", "rules", "step_history.json"), encoding="utf-8") as f:
        doc = json.load(f)
    assert doc["patches"] >= 120 and doc["pct"]["ability|*"]["n"] > 5000
    for table in (doc["pct"], doc["abs"]):
        for key, rec in table.items():
            assert len(rec["q"]) == 21 and rec["q"] == sorted(rec["q"]) and rec["n"] >= T.MIN_STEPS, key
    empty = tmp_path / "x_datafeed.json"
    empty.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        T.build([str(empty)])
