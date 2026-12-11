# -*- coding: utf-8 -*-
"""Objective "how central is this ability" prior from how pros actually skill it.

Source: OpenDota explorer (public SQL over professional matches). For every hero we count the
skill points put into each ability within the FIRST 10 ability upgrades over the last N days.
An ability that is maxed first holds ~4 of those points, a "one point wonder" ~1.

    share(ability)   = its points / points in the hero's basic abilities (ultimates/talents excluded)
    multiplier       = clamp(1 + 1.5 * (share - 1/n_basic), 0.7, 1.3)

so an evenly-skilled kit gives 1.0 everywhere, the maxed-first ability ~1.15-1.3, the value point
~0.7-0.8. Ultimates keep the fixed context multiplier (valve_weights.json "context.ultimate");
innates/facets are not skilled and stay 1.0.

Usage:  python tools/fetch_skill_priority.py [days=365] [auto|db|opendota]
        -> data/rules/ability_priority.json
Default "auto": the match database (Tier 1-2) for every hero it can score, OpenDota for the rest (no builds there, or too few).
"""
import sys, os, re, json, glob, time, urllib.request, urllib.parse, collections

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from patch.meta import latest_stats_version  # noqa: E402
from patch.weights import ultimates          # noqa: E402

SQL = ("SELECT t.hero_id, t.ability, count(*) AS n FROM (SELECT pm.hero_id, a.ability, a.ord "
       "FROM player_matches pm JOIN matches m USING(match_id), "
       "unnest(pm.ability_upgrades_arr) WITH ORDINALITY a(ability, ord) "
       "WHERE m.start_time > extract(epoch from now() - interval '{days} days') AND a.ord <= 10) t "
       "GROUP BY 1,2")


from match_db import match_db_path  # noqa: E402
MATCH_DB = match_db_path()


def rows_from_db(days):
    """Same counts from the Tier 1-2 pro match database: table ability_builds
    holds every ability level-up with a timestamp. The first block of rows of a player (all at the
    minimal ts) is the kit registration, not skill points; linked abilities level together at the
    same ts, so only the first row of a timestamp counts. Returns [(hero_id, ability_slug, n)]."""
    import sqlite3
    con = sqlite3.connect("file:" + MATCH_DB + "?mode=ro", uri=True)
    cur = con.execute(
        "SELECT ab.match_id, ab.slot, mp.hero_id, ab.ability, ab.ts FROM ability_builds ab "
        "JOIN matches m USING(match_id) JOIN match_players mp ON mp.match_id = ab.match_id AND mp.slot = ab.slot "
        "WHERE m.start_time > strftime('%s','now', ?) ORDER BY ab.match_id, ab.slot, ab.lvl", (f"-{int(days)} days",))
    counts, key, t0, seen_ts, n_up = collections.Counter(), None, None, set(), 0
    for mid, slot, hero, ab, ts in cur:
        if (mid, slot) != key:
            key, t0, seen_ts, n_up = (mid, slot), ts, set(), 0
        if ts == t0 or ab.startswith("special_bonus") or ts in seen_ts or n_up >= 10:
            continue
        seen_ts.add(ts); n_up += 1
        counts[(hero, ab)] += 1
    return [(h, a, n) for (h, a), n in counts.items()]


OPENDOTA_TRIES = 4
OPENDOTA_BACKOFF_S = 20


def fetch_opendota_rows(days, opener=urllib.request.urlopen, sleep=time.sleep):
    """Rows of the OpenDota explorer query. Retried with a growing pause: on 2026-12-01 one transient
    HTTP 400 failed the whole monthly refresh. After the last try the error is raised, never [] ."""
    url = "https://api.opendota.com/api/explorer?sql=" + urllib.parse.quote(SQL.format(days=min(int(days), 180)))
    req = urllib.request.Request(url, headers={"User-Agent": "sloppy-skill-priority"})
    for attempt in range(1, OPENDOTA_TRIES + 1):
        try:
            return json.load(opener(req, timeout=180))["rows"]
        except Exception as e:  # HTTP 4xx/5xx from an overloaded explorer, timeouts
            if attempt == OPENDOTA_TRIES:
                raise
            print(f"  OpenDota attempt {attempt} failed: {e}")
            sleep(OPENDOTA_BACKOFF_S * attempt)


_SLOT_RE = re.compile(r'"Ability(\d+)"\s+"([a-z_0-9]+)"')


def kit_abilities(kv_text):
    """The hero's own ability slots: the "AbilityN" keys of the hero block itself. Slots nested deeper are
    not its kit: Doom's KV lists the 32 creep abilities Devour can take, and the match database logs the one
    he took as a level-up (2026-12-10: satyr_soulstealer_mana_burn counted as a 4th Doom ability)."""
    depth, by_depth = 0, {}
    for line in kv_text.splitlines():
        code = line.split("//")[0]
        for _, a in _SLOT_RE.findall(code):
            if not a.startswith("special_bonus"):
                by_depth.setdefault(depth, set()).add(a)
        depth += code.count("{") - code.count("}")
    return by_depth[min(by_depth)] if by_depth else set()


def hero_points(rows, ids, hero_slug, kit, ults):
    """{hero: {ability: skill points}} of the rows, only abilities of the hero's own kit (stolen or
    duplicated ids are ignored), ultimates left out."""
    pts = collections.defaultdict(dict)
    for r in rows:
        slug = r.get("slug") or ids.get(str(r.get("ability")))
        hero = hero_slug.get(r["hero_id"])
        if not slug or not hero or slug not in kit.get(hero, ()) or slug in ults:
            continue
        pts[hero][slug] = pts[hero].get(slug, 0) + int(r["n"])
    return pts


def score(d):
    """{ability: {"share", "mult"}} of one hero's points, or None when there are too few pro games."""
    d = {a: n for a, n in d.items() if n >= 0.03 * sum(d.values())}     # drop noise ids
    tot, nb = sum(d.values()), len(d)
    if tot < 200 or nb < 2:
        return None
    return {a: {"share": round(n / tot, 3),
                "mult": round(min(1.3, max(0.7, 1 + 1.5 * (n / tot - 1.0 / nb))), 3)} for a, n in d.items()}


def merge_sources(db_rows, opendota_rows, ids, hero_slug, kit, ults):
    """Rows for "auto": the match database for every hero it can score, OpenDota for the rest. A hero with a
    few builds in the database is topped up too, not only a hero with none: on 2026-12-10 Arc Warden and
    Wraith King had some rows there, so OpenDota skipped them, then the database's too few points dropped
    them and their abilities fell back to 1.0. Returns (rows, the ids of the heroes taken from OpenDota)."""
    db_pts = hero_points(db_rows, ids, hero_slug, kit, ults)
    scored = {h for h, d in db_pts.items() if score(d)}
    keep = [r for r in db_rows if hero_slug.get(r["hero_id"]) in scored]
    extra = [r for r in opendota_rows() if r["hero_id"] in hero_slug and hero_slug[r["hero_id"]] not in scored]
    return keep + extra, {r["hero_id"] for r in extra}


def main(days=120, source="auto"):
    ver = latest_stats_version()
    ids = json.load(open(os.path.join(HERE, "data", "stats", ver, "ability_ids.json"), encoding="utf-8"))
    hl = json.load(open(os.path.join(HERE, "data", "herolist.json"), encoding="utf-8"))["result"]["data"]["heroes"]
    hero_slug = {h["id"]: h["name"] for h in hl}
    def opendota_rows():
        return fetch_opendota_rows(days)

    ults = ultimates()
    kit = {}
    for f in glob.glob(os.path.join(HERE, "data", "stats", ver, "heroes", "npc_dota_hero_*.txt")):
        kit[os.path.basename(f)[:-4]] = kit_abilities(open(f, encoding="utf-8", errors="replace").read())

    if source == "auto" and not (MATCH_DB and os.path.exists(MATCH_DB)):
        source = "opendota"
    if source in ("auto", "db"):
        rows = [{"hero_id": h, "slug": a, "n": n} for h, a, n in rows_from_db(days)]
        if source == "auto":
            # the match database records skill builds for most heroes but not all (parser gap, tracked
            # separately), and for some too few to score — those are topped up from OpenDota.
            rows, topped = merge_sources(rows, opendota_rows, ids, hero_slug, kit, ults)
            source = "db" if not topped else f"db + opendota for {len(topped)} heroes the db cannot score"
    else:
        rows = opendota_rows()
    pts = hero_points(rows, ids, hero_slug, kit, ults)
    out = {}
    for hero, d in pts.items():
        out.update(score(d) or {})                                        # None: too few pro games
    doc = {"_doc": __doc__.strip().split("\n\n")[0] + " See tools/fetch_skill_priority.py.",
           "source": source, "window_days": int(days),
           "fetched": time.strftime("%Y-%m-%d"), "stats_version": ver, "abilities": dict(sorted(out.items()))}
    p = os.path.join(HERE, "data", "rules", "ability_priority.json")
    json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{p}: {len(out)} abilities, {len(pts)} heroes")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 365, sys.argv[2] if len(sys.argv) > 2 else "auto")
