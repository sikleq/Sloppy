# -*- coding: utf-8 -*-
"""How big Valve's steps usually are: data/rules/step_history.json for patch/hero_row_size.py.

Every "X from A to B" and "X by N" note of every patch (data/<version>_datafeed.json) is typed like a row of the site
(weights.classify) and filed under its place (base stats, talents, abilities). The table keeps 21 quantiles of |%| and,
for base stats, of the absolute step, so a row's size reads as "bigger than p % of what Valve does to this parameter".
The usual step per type has barely moved since 2017, so the table needs no refresh with every patch.

Usage:  python tools/build_step_history.py
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "data", "rules", "step_history.json")
MIN_STEPS = 20          # a rarer type is read against all steps of its place
PCT_CAP = 300.0
_FROM_TO = re.compile(r"\bfrom\s+(.+?)\s+to\s+(.+)$", re.I)
_BY_N = re.compile(r"\bby\s+([-+]?\d+(?:\.\d+)?)(?!\d|\s*%|%)", re.I)
_FIRST_LIST = re.compile(r"[-+]?\d+(?:\.\d+)?%?(?:\s*/\s*[-+]?\d+(?:\.\d+)?%?)*")
_NUM = re.compile(r"\d+(?:\.\d+)?")


def _last_level(text):
    m = _FIRST_LIST.search(text)
    return float(_NUM.findall(m.group())[-1]) if m else None


def step_pct(note):
    """|%| of a "from A to B" note at the last level; None when unreadable, zero or from zero."""
    m = _FROM_TO.search(note)
    a, b = (_last_level(m.group(1)), _last_level(m.group(2))) if m else (None, None)
    if not a or b is None or a == b:
        return None
    return min(abs(b - a) / a * 100, PCT_CAP)


def step_abs(note):
    """N of an "increased by N" note without a %."""
    m = _BY_N.search(note)
    return abs(float(m.group(1))) if m else None


def hero_notes(feed):
    """(place, note text) of every hero note of one datafeed."""
    for hero in feed.get("heroes") or []:
        for place, key in (("base_stat", "hero_notes"), ("talent", "talent_notes")):
            for n in hero.get(key) or []:
                yield place, n["note"]
        for ability in hero.get("abilities") or []:
            for n in ability.get("ability_notes") or []:
                yield "ability", n["note"]
        for sub in hero.get("subsections") or []:
            for n in (sub.get("general_notes") or []) + (sub.get("notes") or []):
                yield "ability", n["note"]
            for ability in sub.get("abilities") or []:
                for n in ability.get("ability_notes") or []:
                    yield "ability", n["note"]


def quantiles(values):
    v = sorted(values)
    return [round(v[round(i / 20 * (len(v) - 1))], 2) for i in range(21)]


def build(files):
    from patch.weights import classify
    pct, absolute = {}, {}
    for path in files:
        with open(path, encoding="utf-8") as f:
            feed = json.load(f)
        for place, note in hero_notes(feed):
            note = re.sub(r"<[^>]+>", " ", note)
            kind = classify(note)
            p, n = step_pct(note), step_abs(note)
            if p:
                for k in (kind, "*"):
                    pct.setdefault(f"{place}|{k}", []).append(p)
            elif n and place == "base_stat":
                absolute.setdefault(f"{place}|{kind}", []).append(n)
    if sum(len(v) for k, v in pct.items() if k.endswith("|*")) < 5000:
        raise SystemExit("step history: under 5000 readable steps, the datafeeds are missing or changed their form")
    return [{k: {"n": len(v), "q": quantiles(v)} for k, v in sorted(t.items()) if len(v) >= MIN_STEPS}
            for t in (pct, absolute)]


def main():
    files = sorted(glob.glob(os.path.join(HERE, "data", "*_datafeed.json")))
    pct, absolute = build(files)
    doc = {"_doc": "Quantiles (0, 5 ... 100 %) of Valve's own steps by place and type; tools/build_step_history.py",
           "patches": len(files), "pct": pct, "abs": absolute}
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)
    print(f"-> {OUT}: {len(files)} patches, {len(pct)} + {len(absolute)} tables")
    return 0


if __name__ == "__main__":
    sys.exit(main())
