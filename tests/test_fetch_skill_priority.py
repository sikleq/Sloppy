"""Skill priority comes from the pro match database only (the owner 2026-12-12: no OpenDota), with a table per
patch — how pros skilled the hero in the 21 days before it — so a change is weighed by how central the ability
was then, not by today's builds."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import fetch_skill_priority as fsp  # noqa: E402
from patch import weights as W  # noqa: E402


def test_no_opendota_left():
    src = open(fsp.__file__, encoding="utf-8").read().lower()
    assert "opendota" not in src and "urllib" not in src


def test_table_shares_and_multipliers():
    kit = {"npc_dota_hero_x": {"x_a", "x_b", "x_c"}}
    rows = [(1, "x_a", 160), (1, "x_b", 80), (1, "x_c", 60), (1, "x_ult", 30), (1, "x_stray", 1)]
    out = fsp.table(rows, {1: "npc_dota_hero_x"}, kit, {"x_ult"})
    assert set(out) == {"x_a", "x_b", "x_c"}                       # the ultimate and a stray id are not counted
    assert out["x_a"] == {"share": 0.533, "mult": 1.3}             # maxed first
    assert out["x_c"]["mult"] == 0.8                               # 1 + 1.5 * (0.2 - 1/3)
    few = [(1, "x_a", 100), (1, "x_b", 90)]
    assert fsp.table(few, {1: "npc_dota_hero_x"}, kit, set()) == {}        # under MIN_POINTS: no table


def test_patch_table_wins_over_the_last_year(monkeypatch):
    monkeypatch.setattr(W, "_PRIO", {"x_a": {"mult": 1.2}, "x_b": {"mult": 0.9}})
    monkeypatch.setattr(W, "_PRIO_BY_PATCH", {"7.36": {"x_a": {"mult": 0.75}}})
    assert W.ability_priority("x_a", "7.36") == 0.75               # how it was skilled before 7.36
    assert W.ability_priority("x_b", "7.36") == 0.9                # not in that patch's table: the last year
    assert W.ability_priority("x_a", "7.20") == 1.2                # before the match database: the last year
    assert W.ability_priority("unknown", "7.36") == 1.0
