# -*- coding: utf-8 -*-
"""Refresh the EXTERNAL data behind the weights (run after every patch, and monthly).

  1. data/rules/ability_priority.json  - how pros skill each hero: last year + per patch, 21 days
                                         before it (the match database only)             tools/fetch_skill_priority.py
  1b. data/rules/item_adoption.json    - how pros bought each item before/after every patch
                                         (the match database; signal R for item REWORK rows)  tools/fetch_item_adoption.py
  2. data/rules/talent_shift.json      - talent replacements: shift of the pro pick share
     data/rules/talent_tiers.json      - + level moves                       (model folder, signal K)
     Needs the research folder outputs/valve-revealed-weights-20260915 (KV history lives there);
     without it the command FAILS (the talent tables would stay old). New patch windows are read from the match database; history is cached.

Usage:  python tools/refresh_weights_data.py            # everything
        python tools/refresh_weights_data.py --fast     # skip the slow talent feature pass (~15 min)
Then:   python build_site.py && python -m pytest tests -q   and commit data/rules/*.json
"""
import os, sys, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(HERE, "outputs", "valve-revealed-weights-20260915")


def run(args, cwd):
    print(">>", " ".join(args)); sys.stdout.flush()
    return subprocess.run([sys.executable] + args, cwd=cwd).returncode == 0


def main():
    ok = run(["tools/fetch_skill_priority.py"], HERE)
    ok = run(["tools/fetch_item_adoption.py"], HERE) and ok
    if not os.path.isdir(MODEL):
        # not a success: the talent tables stay old (audit 2026-12-27)
        print("FAILED: model folder not found - talent tables NOT refreshed:", MODEL)
        return 1
    steps = ["k_talent_picks_fetch.py", "b_talent_pairs.py"]
    if "--fast" not in sys.argv:
        steps.append("k_talent_features.py")
    steps.append("k_talent_tiers.py")
    for s in steps:
        ok = run([s], MODEL) and ok
    subprocess.run(["git", "status", "--short", "data/rules"], cwd=HERE)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
