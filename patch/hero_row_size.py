# -*- coding: utf-8 -*-
"""Size of one row of a hero (docs/weights.md, "Hero rows by Valve's own steps", 2026-12-27).

size = HERO_SCALE x (type x place x how unusual the step is for Valve) ^ SPREAD

- how unusual: the share of all Valve's steps of that type, in that place, since 7.08 that were smaller
  (data/rules/step_history.json, tools/build_step_history.py);
- a row without a readable number is an ordinary row, less only when little changes in a fight (NOTE_F).
No match data and no hero popularity. Checked on the pros' pick + ban shift after 92 patches (rho 0.27 -> 0.29).
"""
import bisect
import json
import os
import re

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(_HERE, "data", "rules", "step_history.json"), encoding="utf-8") as _f:
    _STEPS = json.load(_f)

HERO_SCALE = 0.68       # the mean hero row weighs what it did before 2026-12-27
SPREAD = 1.5            # 1 = most exact on the pros, small and big rows too alike; from 2.5 on no better than before
STEP_LOW, STEP_RANGE = 0.62, 0.76                       # the smallest step x0.62, the biggest x1.38

PLACE_F = {"ability": 1.1, "innate": 1.05, "facet": 1.0, "base_stat": 0.95, "shard": 0.9, "scepter": 0.85, "talent": 0.55}
TYPE_F = {"mana_cost": 0.75, "slow": 0.85, "stats": 0.85, "cost": 0.85, "cooldown": 1.1, "attack_speed": 1.2,
          "lifesteal": 1.2, "charges": 1.25}
# rows without a number: groups written after reading all 2526 such notes of 7.06d-7.41e; first match wins
NOTE_F = [(f, re.compile(rx, re.I)) for f, rx in (
    (0.1, r"\bvisual|indicator|tooltip|\bsound|renamed|\bfixed (?!damage|amount|speed|attack|movement|distance)|overhead (?:text|bar)|"
          r"model size|health bar|hp bar|hotkey|minimap icon|post-game|animation"),
    (0.5, r"alt-cast|auto-?cast|can (?:now )?be toggled|right-click|vector.target|(?:unit|ground|point).targeted|self-cast|double tap"),
    (0.7, r"\bcreeps?\b|\bbuildings?\b|\btowers?\b|roshan|\bwards?\b|courier|\bden(?:y|ies|ied)\b|ancients?\b|tormentor|"
          r"\b(?:to|against|on|by) illusions?\b|illusion vision|magic stick|outpost"))]
_BY_N = re.compile(r"\bby\s+([-+]?\d+(?:\.\d+)?)(?!\d|\s*%|%)", re.I)


def place_of(ctx):
    """Where in the hero the row stands; the first that applies."""
    if ctx.get("talent"):
        return "talent"
    if ctx.get("base_stat"):
        return "base_stat"
    return next((k for k in ("scepter", "shard", "facet", "innate") if ctx.get(k)), "ability")


def step_share(table, place, kind, value):
    """Share (0..1) of Valve's steps smaller than `value`; None when there is nothing to compare with."""
    group = place if place in ("talent", "base_stat") else "ability"
    rec = _STEPS[table].get(f"{group}|{kind}") or _STEPS[table].get(f"{group}|*")
    if not rec:
        return None
    q = rec["q"]
    lo, hi = bisect.bisect_left(q, value), bisect.bisect_right(q, value)
    if lo == 0 and hi == 0:
        return 0.0
    if lo == hi:                                       # between two quantiles
        a, b = q[lo - 1], q[lo] if lo < len(q) else None
        return 1.0 if b is None else (lo - 1 + (value - a) / (b - a)) / (len(q) - 1)
    return (lo + hi - 1) / 2 / (len(q) - 1)            # Valve's favourite step fills several quantiles: their middle


def row_size(text, kind, ctx, pcts):
    """Unsigned size of a hero's row; `text` without tags, `pcts` = the |%| that define the row."""
    place = place_of(ctx or {})
    share = None
    if pcts and sum(pcts):
        share = step_share("pct", place, kind, sum(pcts) / len(pcts))
    elif place == "base_stat":
        m = _BY_N.search(text)
        share = step_share("abs", place, kind, abs(float(m.group(1)))) if m else None
    if share is not None:
        value = TYPE_F.get(kind, 1.0) * (STEP_LOW + STEP_RANGE * share)
    else:
        value = next((f for f, rx in NOTE_F if rx.search(text)), 1.0)
    return HERO_SCALE * (value * PLACE_F[place]) ** SPREAD
