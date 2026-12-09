"""Clockwerk's Armor Power (outgoing damage +X% per point of armor) was missing from Hero Stats and Hero Lab (owner
2026-12-01: "в hero lab не вижу innate у clockwerk", "тут тоже нет у clock - /heroes_stats.html"). The owner chose:
the innate marker on both pages, and the damage in Hero Lab's Dummy DPS (with an "Outgoing Damage" row)."""
import pathlib

from builders import innate_rules
from builders.hero_lab import _innate_summary
from builders.heroes_stats import _has_stat_innate

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _factor(version: str) -> float:
    eff = innate_rules.load()["heroes"]["rattletrap"]["effects"][0]
    active = [h for h in eff["history"]
              if innate_rules._vkey(h["since"]) <= innate_rules._vkey(version)
              and ("until" not in h or innate_rules._vkey(version) <= innate_rules._vkey(h["until"]))]
    assert len(active) == 1, (version, active)
    return active[0]["factor"]


def test_factor_follows_the_game_files():
    assert _factor("7.36") == 0.3
    assert _factor("7.37") == 0.25
    assert _factor("7.41f") == 0.25
    assert _factor("7.42") == 0.55845
    assert _factor("7.42a") == 0.55845


def test_hero_stats_shows_the_marker():
    assert _has_stat_innate("rattletrap", "7.42a")
    assert not _has_stat_innate("rattletrap", "7.35d")              # no innate before 7.36


def test_hero_lab_counts_it_in_dps_and_names_it():
    rule = innate_rules.load()["heroes"]["rattletrap"]
    assert _innate_summary(rule, "7.42a") == "+0.55845% outgoing damage per point of Armor"
    js = (ROOT / "src" / "js" / "hero-lab.js").read_text(encoding="utf-8")
    assert "innateEntry(s.slug, 'dmgAmp', 'armor_pct')" in js
    assert "dmg / tHit * (1 + dmgAmp / 100)" in js
    assert "statRow('Outgoing Damage'" in js
