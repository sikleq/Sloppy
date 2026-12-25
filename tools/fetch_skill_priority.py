# -*- coding: utf-8 -*-
"""Objective "how central is this ability" prior from how pros actually skill it.

Source: the Tier 1-2 pro match database only (the owner 2026-12-12: no other source). For every hero we
count the skill points put into each ability within the FIRST 10 ability upgrades. An ability that is
maxed first holds ~4 of those points, a "one point wonder" ~1.

    share(ability)   = its points / points in the hero's basic abilities (ultimates/talents excluded)
    multiplier       = clamp(1 + 1.5 * (share - 1/n_basic), 0.7, 1.3)

so an evenly-skilled kit gives 1.0 everywhere, the maxed-first ability ~1.15-1.3, the value point
~0.7-0.8. Ultimates keep the fixed context multiplier (valve_weights.json "context.ultimate");
innates/facets are not skilled and stay 1.0.

Two tables: "abilities" over the last N days (patches without their own table), and "by_patch": per patch
how pros skilled the hero in the 21 days BEFORE it (tools/fetch_item_adoption.py windows) — a change is
weighed by how central the ability was when the change came, not by today's builds (the owner 2026-12-12).

Usage:  python tools/fetch_skill_priority.py [days=365]
        -> data/rules/ability_priority.json
"""
import sys, os, re, json, glob, time, collections

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
from patch.meta import latest_stats_version  # noqa: E402
from patch.weights import ultimates          # noqa: E402
from match_db import match_db_path  # noqa: E402
MATCH_DB = match_db_path()

MIN_POINTS = 200      # skill points of a hero in a window (~20 games) for its table
NOISE_SHARE = 0.03    # an ability with less than this share of the hero's points is a stray id


def rows_from_db(con, lo, hi):
    """Skill points in the first 10 upgrades per (hero_id, ability) for matches started in [lo, hi): table
    ability_builds holds every ability level-up with a timestamp. The first block of rows of a player (all at
    the minimal ts) is the kit registration, not skill points; linked abilities level together at the same
    ts, so only the first row of a timestamp counts. Returns [(hero_id, ability_slug, n)]."""
    cur = con.execute(
        "SELECT ab.match_id, ab.slot, mp.hero_id, ab.ability, ab.ts FROM ability_builds ab "
        "JOIN matches m USING(match_id) JOIN match_players mp ON mp.match_id = ab.match_id AND mp.slot = ab.slot "
        "WHERE m.start_time >= ? AND m.start_time < ? ORDER BY ab.match_id, ab.slot, ab.lvl", (lo, hi))
    counts, key, t0, seen_ts, n_up = collections.Counter(), None, None, set(), 0
    for mid, slot, hero, ab, ts in cur:
        if (mid, slot) != key:
            key, t0, seen_ts, n_up = (mid, slot), ts, set(), 0
        if ts == t0 or ab.startswith("special_bonus") or ts in seen_ts or n_up >= 10:
            continue
        seen_ts.add(ts); n_up += 1
        counts[(hero, ab)] += 1
    return [(h, a, n) for (h, a), n in counts.items()]


def table(rows, hero_slug, kit, ults):
    """{ability: {"share", "mult"}} from [(hero_id, slug, n)]; heroes with too few points are left out."""
    pts = collections.defaultdict(dict)
    for hero_id, slug, n in rows:
        hero = hero_slug.get(hero_id)
        if not hero or slug not in kit.get(hero, ()) or slug in ults:
            continue
        pts[hero][slug] = pts[hero].get(slug, 0) + int(n)
    out = {}
    for d in pts.values():
        d = {a: n for a, n in d.items() if n >= NOISE_SHARE * sum(d.values())}
        tot, nb = sum(d.values()), len(d)
        if tot < MIN_POINTS or nb < 2:
            continue
        for a, n in d.items():
            share = n / tot
            out[a] = {"share": round(share, 3), "mult": round(min(1.3, max(0.7, 1 + 1.5 * (share - 1.0 / nb))), 3)}
    return dict(sorted(out.items()))


_SLOT_RE = re.compile(r'"Ability(\d+)"\s+"([a-z_0-9]+)"')

_EMPTY_RE = re.compile(r"_empty\d*$")


def kit_abilities(kv_text):
    """The hero's own ability slots: the "AbilityN" keys of the hero block itself. Slots nested deeper are not its
    kit: Doom's file lists the creep abilities Devour can take, and the match database logs the one he took as a
    level-up (7.41f: satyr_soulstealer_mana_burn counted as a 4th Doom ability). Found by NuraliSahatow, PR 23.
    An empty slot is no ability either (doom_bringer_empty2, where the devoured one goes: 7.35d-7.39c)."""
    depth, by_depth = 0, {}
    for line in kv_text.splitlines():
        code = line.split("//")[0]
        for _, a in _SLOT_RE.findall(code):
            if not a.startswith("special_bonus") and not _EMPTY_RE.search(a):
                by_depth.setdefault(depth, set()).add(a)
        depth += code.count("{") - code.count("}")
    return by_depth[min(by_depth)] if by_depth else set()


def hero_kits():
    """hero npc name -> every basic ability it had in ANY patch snapshot (an old patch's table needs the
    abilities of that time, not only today's)."""
    kit = collections.defaultdict(set)
    for f in glob.glob(os.path.join(HERE, "data", "stats", "*", "heroes", "npc_dota_hero_*.txt")):
        t = open(f, encoding="utf-8", errors="replace").read()
        kit[os.path.basename(f)[:-4]] |= kit_abilities(t)
    return kit


def main(days=365):
    if not (MATCH_DB and os.path.exists(MATCH_DB)):
        raise SystemExit(f"match database not found ({MATCH_DB!r}): set MATCH_DB or .sloppy/match_db.txt")
    import sqlite3
    from fetch_item_adoption import windows
    hl = json.load(open(os.path.join(HERE, "data", "herolist.json"), encoding="utf-8"))["result"]["data"]["heroes"]
    hero_slug = {h["id"]: h["name"] for h in hl}
    kit, ults = hero_kits(), ultimates()
    con = sqlite3.connect("file:" + MATCH_DB + "?mode=ro", uri=True)
    now = int(time.time())
    current = table(rows_from_db(con, now - int(days) * 86400, now), hero_slug, kit, ults)
    if not current:
        raise SystemExit("the match database gave no skill builds for the last %d days" % days)
    by_patch = {}
    for ver, lo, t, _hi in windows():
        tab = table(rows_from_db(con, lo, t), hero_slug, kit, ults)
        if tab:
            by_patch[ver] = tab
    doc = {"_doc": __doc__.strip().split("\n\n")[0] + " See tools/fetch_skill_priority.py.",
           "source": "db", "window_days": int(days), "fetched": time.strftime("%Y-%m-%d"),
           "stats_version": latest_stats_version(), "abilities": current, "by_patch": by_patch}
    p = os.path.join(HERE, "data", "rules", "ability_priority.json")
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
    print(f"{p}: {len(current)} abilities now; {len(by_patch)} patches with their own table "
          f"({', '.join(sorted(by_patch))})")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 365)
