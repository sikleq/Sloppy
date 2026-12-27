"""What a patch still misses on the site — the steps of the new-patch routine (docs/workflow.md, the project skill
sloppy-patch), checked one by one (the owner 2026-10-08: the skill describes the order but nothing checked it).

    python tools/patch_check.py            # the newest patch in patch/meta.py RELEASE_HISTORY
    python tools/patch_check.py 7.41f      # a given one

Each line: OK, MISSING (a step not done — exit code 1) or WARN (can't be checked here, e.g. a file only on the
owner's PC, or a reminder). Nothing is written.
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OLDGROWTH = os.environ.get("OLDGROWTH_DIR", os.path.join(os.path.expanduser("~"), "Oldgrowth"))
STATS_FILES = ("items.txt", "items.json", "units.json", "npc_units.txt", "npc_units.json", "npc_abilities.txt",
               "npc_abilities.json", "npc_heroes.txt", "heroes.json", "heroes_raw.json", "abilities.json",
               "ability_ids.json")


def _p(*parts):
    return os.path.join(ROOT, *parts)


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _code(ver):
    return ver.replace(".", "")


def check_meta(ver):
    from patch.meta import RELEASE_HISTORY
    entry = next((e for e in RELEASE_HISTORY if e["version"] == ver), None)
    yield ("Registration", "RELEASE_HISTORY (patch/meta.py)",
           ("OK", entry["date"]) if entry else ("MISSING", "add version + date"))


def _latest():
    from patch.meta import RELEASE_HISTORY
    return RELEASE_HISTORY[0]["version"]


def _strict(ver, note):
    """CI demands the full file set and the normalized JSON of the NEWEST patch only; older ones only warn."""
    return ("MISSING", note) if ver == _latest() else ("WARN", note + " (older patch: not required by CI)")


def check_stats(ver):
    folder = _p("data", "stats", ver)
    if not os.path.isdir(folder):
        yield ("Game data", f"data/stats/{ver}/", ("MISSING", "no folder: extract_patchnotes / fetch_gametracking"))
        return
    missing = [f for f in STATS_FILES if not os.path.exists(os.path.join(folder, f))]
    yield ("Game data", "the required file set", _strict(ver, ", ".join(missing)) if missing else ("OK", f"{len(STATS_FILES)} files"))
    heroes_dir = os.path.join(folder, "heroes")
    have = {f[len("npc_dota_hero_"):-4] for f in os.listdir(heroes_dir)} if os.path.isdir(heroes_dir) else set()
    try:
        heroes = _json(os.path.join(folder, "heroes.json"))
        names = [h if isinstance(h, str) else h.get("name", "") for h in (heroes if isinstance(heroes, list) else heroes.keys())]
        # npc_dota_hero_base is the parent template, not a hero (extract_patchnotes skips its file)
        want = {re.sub(r"^npc_dota_hero_", "", n) for n in names if n} - {"base"}
    except (OSError, ValueError, AttributeError):
        want = set()
    lost = sorted(want - have) if want else []
    yield ("Game data", "heroes/ — a file per hero",
           ("MISSING", ", ".join(lost[:6])) if lost else ("OK", f"{len(have)} files") if have else ("MISSING", "no heroes/"))


def check_globals(ver):
    key = "DOTA_Patch_" + ver.replace(".", "_") + "_"
    try:
        with open(_p("data", "patchnotes_english.txt"), encoding="utf-8-sig", errors="replace") as f:
            n = f.read().count(key)
    except OSError:
        n = 0
    yield ("Game data", "patchnotes_english.txt has its keys", ("OK", f"{n} keys") if n else ("MISSING", "refresh it"))
    feed = _p("data", f"{ver}_datafeed.json")
    yield ("Game data", "Valve datafeed cached", ("OK", "") if os.path.exists(feed) else ("WARN", "generate_patch_code_v2 fetches it"))


def check_content(ver):
    content = _p("content", f"p{_code(ver)}.py")
    if not os.path.exists(content):
        yield ("Patch page", f"content/p{_code(ver)}.py", ("MISSING", "generate + proofread"))
        return
    with open(content, encoding="utf-8") as f:
        text = f.read()
    yield ("Patch page", f"content/p{_code(ver)}.py", ("OK", ""))
    yield ("Patch page", "no TODO[ markers left", ("MISSING", f"{text.count('TODO[')} left") if "TODO[" in text else ("OK", ""))
    yield ("Patch page", "save_html at its end", ("OK", "") if "save_html(" in text else ("MISSING", "the page is never written"))
    yield ("Patch page", "normalized JSON", ("OK", "") if os.path.exists(_p("data", "normalized", "patches", f"{ver}.json"))
           else _strict(ver, "generate_patch_code_v2 writes it"))
    page = _p("dist", "patches", f"{ver}.html")
    yield ("Patch page", "dist page built", ("OK", "") if os.path.exists(page)
           else ("WARN", "run python build_site.py") if not os.path.isdir(_p("dist")) else ("MISSING", "build did not write it"))


def check_map(ver):
    patches = _json(_p("data", "map", "patch_maps.json"))["patches"]
    if ver not in patches:
        yield ("Map", "patch_maps.json row", ("MISSING", "map file of the patch"))
        return
    order = list(patches)
    i = order.index(ver)
    new_file = i == 0 or patches[order[i - 1]]["sha1"] != patches[ver]["sha1"]
    if not new_file:
        yield ("Map", "map file", ("OK", f"same as {order[i - 1]} — nothing to do"))
        return
    yield ("Map", "map file", ("OK", "a new map file"))
    yield ("Map", f"mapdata_{_code(ver)}.json", ("OK", "") if os.path.exists(_p("data", "map", f"mapdata_{_code(ver)}.json"))
           else ("MISSING", "extract_map_entities.py --store"))
    yield ("Map", f"terrain_diff_{ver}.json", ("OK", "") if os.path.exists(_p("data", "terrain", f"terrain_diff_{ver}.json"))
           else ("MISSING", "build_terrain_diff.py"))
    pics = _json(_p("data", "map", "renders.json")).get("pictures", {})
    from patch.versions import version_key
    if version_key(ver) < version_key(min(pics, key=version_key)):
        return                          # older than the first Terrain page: no picture is meant to be here
    yield ("Map", "own picture (renders.json + icons/maps)",
           ("OK", pics[ver]) if ver in pics and os.path.exists(_p("icons", "maps", f"map_{ver}.webp")) else ("MISSING", "render + map_<ver>.webp"))
    folder = os.path.join(OLDGROWTH, "versions", ver)
    if not os.path.isdir(os.path.join(OLDGROWTH, "versions")):
        yield ("Map", "Oldgrowth", ("WARN", "the Oldgrowth folder is not here"))
        return
    want = ["info.json", "mapdata.json", "entities.json.gz", "gridnav.bin.gz", "elev.bin.gz", "fow.bin.gz"]
    lost = [f for f in want if not os.path.exists(os.path.join(folder, f))]
    yield ("Map", "Oldgrowth: data + entities + 3 grids",
           ("MISSING", ", ".join(lost) + " — oldgrowth_mapdata.py") if lost else ("OK", ""))


def _new_neutrals(ver):
    """Neutral creeps in npc_units.json of `ver` that the patch before it does not have; None without both files."""
    from patch.meta import RELEASE_HISTORY
    order = [e["version"] for e in RELEASE_HISTORY]
    if ver not in order or ver == order[-1]:
        return None
    found = []
    for v in (ver, order[order.index(ver) + 1]):
        path = _p("data", "stats", v, "npc_units.json")
        if not os.path.exists(path):
            return None
        found.append({u for u in _json(path) if u.startswith("npc_dota_neutral_")})
    return found[0] - found[1]


def check_reference(ver):
    """The tables read from every patch of the store: nothing on a page shows that one stopped at an older patch
    (audit 2026-12-27)."""
    from patch.game_constants import _vkey
    if _vkey(ver) >= _vkey("7.38"):
        have = ver in _json(_p("data", "rules", "neutral_tier_times.json"))["versions"]
        yield ("Reference", "neutral tier times", ("OK", "") if have else ("MISSING", "tools/build_neutral_tier_times.py"))
    rows = _json(_p("data", "rules", "abilities_not_in_game.json"))["abilities"].values()
    last = max((r["last"] for r in rows), key=_vkey)
    yield ("Reference", "abilities not in the game", ("OK", f"through {last}") if _vkey(last) >= _vkey(ver)
           else ("MISSING", f"stops at {last}: tools/build_ability_registry.py"))
    new = _new_neutrals(ver)
    if new is not None:
        lost = sorted(new - set(_json(_p("data", "rules", "creep_since.json"))))
        yield ("Reference", "first patch of each neutral creep",
               ("MISSING", f"{', '.join(lost[:4])}: scripts/gen/gen_creep_since.py") if lost else ("OK", f"{len(new)} new"))


def weights_status(ver, day, today, priority, adoption, neutral):
    """(status, note) of the match data behind the weights: the pros' matches after a patch are only there two weeks
    later. Judged by the tables' own dates, never the file's: a hand fix or a fresh clone makes any file look new
    (audit 2026-12-27: "updated 25.12" for data fetched 12.12)."""
    fetched = datetime.date.fromisoformat(priority["fetched"])
    due = day + datetime.timedelta(days=14)
    if today < due:
        return "OK", f"fetched {fetched}, next refresh from {due}"
    behind = [] if fetched >= due else [f"skill builds fetched {fetched}, due since {due}"]
    if ver not in adoption["versions"]:
        behind.append("no item purchases of this patch")
    base = re.match(r"\d+\.\d+", ver).group(0)
    if base not in neutral["versions"]:
        behind.append(f"no neutral item picks of {base} (tools/build_neutral_share.py, needs an export)")
    return ("WARN", "; ".join(behind)) if behind else ("OK", f"fetched {fetched}")


def check_release(ver):
    from patch.meta import RELEASE_HISTORY
    entry = next((e for e in RELEASE_HISTORY if e["version"] == ver), None)
    if not entry:
        return
    day = datetime.datetime.strptime(entry["date"], "%d.%m.%Y").date()
    if ver != _latest():
        return                                  # the tables follow the newest patch
    tables = [_json(_p("data", "rules", f)) for f in ("ability_priority.json", "item_adoption.json",
                                                      "neutral_pick_share.json")]
    yield ("Release", "weights data (refresh_weights_data.py)", weights_status(ver, day, datetime.date.today(), *tables))


CHECKS = (check_meta, check_stats, check_globals, check_content, check_reference, check_map, check_release)


def run(ver):
    rows = []
    for check in CHECKS:
        rows += list(check(ver))
    return rows


def main(argv):
    from patch.meta import RELEASE_HISTORY
    ver = argv[0] if argv else RELEASE_HISTORY[0]["version"]
    rows = run(ver)
    width = max(len(r[1]) for r in rows)
    print(f"Patch {ver}")
    for group, what, (status, note) in rows:
        print(f"  {status:8} {group:13} {what:{width}}  {note}")
    missing = sum(1 for r in rows if r[2][0] == "MISSING")
    print(f"{missing} missing, {sum(1 for r in rows if r[2][0] == 'WARN')} warnings")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
