r"""A new Dota 2 patch on the site — the whole DATA side in one command (the owner 2026-10-21: "when a patch ships,
every page must pick up the new values by itself").

    python tools/new_patch.py 7.42 21.10.2026                    # the local game (default source)
    python tools/new_patch.py 7.42 21.10.2026 --source gametracking [--ref <sha>]
    python tools/new_patch.py 7.42 --dry-run                     # the plan only, nothing runs or changes
    python tools/new_patch.py 7.42 --from enchant_values         # resume at a step (after proofreading, a failure)

Runs, in the order of docs/workflow.md (each step says what it does; the first failure stops everything and says how
to resume):

  register      RELEASE_HISTORY row in patch/meta.py (version, date, filename), in its chronological place
  fetch         raw KV + localisation -> data/stats/<v>/, data/*.txt (local game: extract_patchnotes.py --local;
                backup: fetch_gametracking.py [--ref] — mind the build: GameTracking's newest can be LATER than the patch)
  slim          tools/slim_from_kv.py <v> -> heroes/items/units/abilities/ability_ids .json
  meta          build_site.py patch -> data/site_meta.json knows the new patch
  store         the patch's game files -> our store (dota-patch-files: build_store.py add <v> [--local])
  publish       the store -> GitHub (dota-patch-files: tools/publish.py — checks, backup, push; before Sloppy's push)
  npc_units … itemlist   the store / datafeed top-ups (npc_units.json, heroes_raw.json, npc_abilities.json, itemlist.json)
  shops         scripts/fetch/extract_shops.py -> data/shops.txt (local game only)
  abilities_slim, herolist   the shared tables rebuilt from the new snapshot
  item_stat_lines, item_prices, talent_slots   only where the store is on this PC (old tooltips: patch/loc_history.py, also the store)
  creep_since, neutral_tiers, ability_registry   reference tables read from every patch of the store (audit 2026-12-27:
                they were rebuilt by hand and could be forgotten; patch_check now says when one is behind)
  draft         tools/generate_patch_code_v2.py <v> -> _generated_p_<v>_v2.py + data/normalized/patches/<v>.json, only while
                content/p<code>.py does not exist (a proofread page is never regenerated)
  enchant       scripts/gen/enchant_values.py + enchant_table.py <v>, when content/p<code>.py changes an enchantment
  thumbs        tools/make_thumbs.py: the pages' small WebP icons for any new or changed icon (audit 2026-10-26)
  build         python build_site.py (every page)
  notes         tools/notes_refresh.py --latest 4: did Valve edit the notes of the newest patches after release
  check         tools/patch_check.py <v> (OK / MISSING / WARN)

`notes` and `check` only report: they do not stop the run, but this command's exit code is 1 when either fails.

What stays human is printed at the end: proofreading the draft into content/p<code>.py (then rerun with
--from enchant_values), and the map / Terrain / Oldgrowth steps when the map file changed — those need the owner's PC (SFM
render, Source2Viewer, Steam depots). The map file counts as changed when the SHA-1 of the game's maps/dota.vpk
differs from the previous patch's row in data/map/patch_maps.json (local game), or when patch_maps.json already has
the patch with another SHA-1 than the patch before it.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
META = os.path.join(ROOT, "patch", "meta.py")
DOTA_PATH = os.environ.get("DOTA_PATH", r"C:\Program Files (x86)\Steam\steamapps\common\dota 2 beta\game\dota")
# our store of the game files of every patch (private repo, the owner's PC; patch/game_files.py): the top-ups,
# build_item_stat_lines.py and build_talent_slots.py read the patches from it
STORE = os.environ.get("DOTA_FILES_DIR", os.path.join(os.path.expanduser("~"), "dota-patch-files"))
# the Liquipedia cache build_ability_registry.py tells "old" abilities by (tools/liquipedia_cache.py)
LIQUIPEDIA = os.path.join(ROOT, "outputs", "liquipedia", "wikitext")
REPORT_STEPS = ("notes", "check")            # a non-zero exit is their answer, not a broken run
PY = sys.executable
_VERSION = re.compile(r"^\d+\.\d+[a-z]?$")
_ENTRY = re.compile(r'^\s*\{"version":\s*"([^"]+)",\s*"date":\s*"(\d\d\.\d\d\.\d{4})"')
_CYCLE_COMMENT = re.compile(r"^\s*#\s*(\d+\.\d+) cycle\s*$")


# ── patch/meta.py: the RELEASE_HISTORY row ──────────────────────────────────────────────────────────────────────

def cycle(version):
    """'7.41f' -> '7.41'."""
    return re.match(r"^(\d+\.\d+)", version).group(1)


def _day(dmy):
    return datetime.datetime.strptime(dmy, "%d.%m.%Y").date()


def registered(text, version):
    """The date RELEASE_HISTORY gives `version`, or None."""
    for line in text.splitlines():
        m = _ENTRY.match(line)
        if m and m.group(1) == version:
            return m.group(2)
    return None


def entry_line(version, date):
    """In the file's own layout: `"7.41",  "date"` (versions without a letter get two spaces)."""
    pad = " " * (1 + max(0, 5 - len(version)))
    return f'    {{"version": "{version}",{pad}"date": "{date}", "filename": "patches/{version}.html"}},'


def register(text, version, date):
    """patch/meta.py text with the RELEASE_HISTORY row of `version` added in its chronological place (the list is
    newest first, grouped under "# 7.41 cycle" comments; a new cycle gets its own comment). Unchanged when the
    version is already there."""
    if registered(text, version):
        return text
    lines = text.split("\n")
    start = next(i for i, ln in enumerate(lines) if ln.startswith("RELEASE_HISTORY = ["))
    end = next(i for i in range(start, len(lines)) if lines[i].startswith("]"))
    new_day, new_cycle = _day(date), cycle(version)
    at = end
    for i in range(start + 1, end):
        m = _ENTRY.match(lines[i])
        if m and _day(m.group(2)) < new_day:
            at = i
            break
    older = _ENTRY.match(lines[at]) if at < end else None
    comment = _CYCLE_COMMENT.match(lines[at - 1]) if at - 1 > start else None
    insert = [entry_line(version, date)]
    if comment and comment.group(1) != new_cycle:
        at -= 1                                    # above the older cycle's comment
        above = next((_ENTRY.match(lines[i]) for i in range(at - 1, start, -1) if _ENTRY.match(lines[i])), None)
        if not (above and cycle(above.group(1)) == new_cycle):
            insert = [f"    # {new_cycle} cycle"] + insert
    elif not comment and not (older and cycle(older.group(1)) == new_cycle):
        above = _ENTRY.match(lines[at - 1]) if at - 1 > start else None
        if not (above and cycle(above.group(1)) == new_cycle):
            insert = [f"    # {new_cycle} cycle"] + insert
    return "\n".join(lines[:at] + insert + lines[at:])


# ── conditions ───────────────────────────────────────────────────────────────────────────────────────────────────

def code(version):
    return version.replace(".", "")


def content_path(version):
    return os.path.join(ROOT, "content", f"p{code(version)}.py")


def has_enchant_blocks(version):
    path = content_path(version)
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        src = f.read()
    # any changed enchantment, not only tier boxes: the table's tiers come from the game's neutral_items.txt
    # (owner 2026-10-26, 7.39 "Enchantment Changes" as tables like 7.41)
    return "enchant_tier_box(" in src or bool(re.search(r'enchant_header\("[^"]+"(?![^)]*removed=)', src))


def _sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def map_status(version, source, dota_path=DOTA_PATH, patch_maps=None):
    """('changed' | 'same' | 'unknown', why). The map file is game/dota/maps/dota.vpk; patch_maps.json holds the SHA-1
    every patch shipped."""
    if patch_maps is None:
        with open(os.path.join(ROOT, "data", "map", "patch_maps.json"), encoding="utf-8") as f:
            patch_maps = json.load(f)["patches"]
    order = list(patch_maps)
    if version in patch_maps:
        i = order.index(version)
        if i == 0:
            return "changed", "the first patch in patch_maps.json"
        prev = order[i - 1]
        same = patch_maps[prev]["sha1"] == patch_maps[version]["sha1"]
        return ("same" if same else "changed"), f"patch_maps.json: {version} vs {prev}"
    vpk = os.path.join(dota_path, "maps", "dota.vpk")
    if source != "game" or not os.path.exists(vpk):
        return "unknown", ("no local game here: compare SHA-1 of game/dota/maps/dota.vpk with the last row of "
                           "data/map/patch_maps.json on the owner's PC")
    last = order[-1]
    sha = _sha1(vpk)
    return ("same" if sha == patch_maps[last]["sha1"] else "changed"), \
        f"maps/dota.vpk SHA-1 {sha[:10]} vs {last} {patch_maps[last]['sha1'][:10]}"


# ── the steps ────────────────────────────────────────────────────────────────────────────────────────────────────

class Step:
    def __init__(self, name, what, argv=None, func=None, skip=None):
        self.name, self.what, self.argv, self.func, self.skip = name, what, argv, func, skip


def plan(version, date, source="game", ref=None, dota_path=DOTA_PATH):
    """[Step] in the documented order; `skip` is the reason a step does not apply, or None."""
    content = os.path.exists(content_path(version))
    local_game = os.path.exists(os.path.join(dota_path, "pak01_dir.vpk"))
    history = os.path.isdir(os.path.join(STORE, ".git"))
    fetch = ([PY, "scripts/fetch/extract_patchnotes.py", version, "--local"] if source == "game" else
             [PY, "scripts/fetch/fetch_gametracking.py", version] + (["--ref", ref] if ref else []))
    no_hist = f"the game-files store ({STORE}) is not on this PC"
    store = [PY, os.path.join(STORE, "tools", "build_store.py"), "add", version] + (["--local"] if source == "game" else [])
    with open(META, encoding="utf-8") as f:
        have = registered(f.read(), version)
    return [
        Step("register", f"RELEASE_HISTORY row {version} {date or have or '(date missing!)'} in patch/meta.py",
             func="register", skip=f"already registered ({have})" if have and (not date or date == have) else None),
        Step("fetch", ("game files from the local game" if source == "game" else
                       f"game files from GameTracking-Dota2 ({ref or 'newest build — check it is the patch build'})")
             + f" -> data/stats/{version}/, data/*_english.txt", fetch,
             skip=None if source != "game" or local_game else f"no pak01_dir.vpk under {dota_path} (use --source gametracking)"),
        Step("slim", f"slim JSONs of data/stats/{version}/", [PY, "tools/slim_from_kv.py", version]),
        # only the patch builder: build_site.py patch also runs its dependents (Hero / Item Changes), which need
        # heroes_raw.json, written by a top-up below (7.42, 2026-11-18: the meta step failed on it)
        Step("meta", "data/site_meta.json with the new patch (before the top-ups)", [PY, "builders/build_patches.py"]),
        Step("store", f"the patch's game files -> the store ({'installed game' if source == 'game' else 'archives'})",
             store, skip=None if history else no_hist),
        # the minute the patch went live: its first build with notes -> its ClientVersion (owner 2026-11-11)
        Step("client_version", "data/patch_client_versions.json (the patch's live build: its exact release time)",
             [PY, "tools/build_patch_client_versions.py", version], skip=None if history else no_hist),
        # before Sloppy is pushed: CI lays the raw files out from the store on GitHub (checks + backup inside)
        Step("publish", "the store -> GitHub (tools/publish.py)", [PY, os.path.join(STORE, "tools", "publish.py")],
             skip=None if history else no_hist),
        Step("npc_units", "npc_units.json top-up", [PY, "scripts/fetch/fetch_npc_history.py"]),
        Step("heroes_raw", "heroes_raw.json top-up", [PY, "scripts/fetch/fetch_hero_history.py"]),
        Step("npc_abilities", "npc_abilities.json top-up", [PY, "scripts/fetch/fetch_ability_history.py"]),
        Step("itemlist", "data/itemlist.json from Valve's datafeed", [PY, "scripts/fetch/fetch_itemlist.py"]),
        Step("shops", "data/shops.txt from the game", [PY, "scripts/fetch/extract_shops.py", dota_path],
             skip=None if local_game else "no local game: data/shops.txt stays — rerun on the owner's PC"),
        # which creeps a camp spawner may roll (owner 2026-11-22: sides and frog growth from the game, not by hand)
        Step("camp_table", f"data/rules/camp_table.json[{version}] from the game's server.dll",
             [PY, "scripts/gen/camp_table.py", version],
             skip=None if local_game else "no local game: rerun scripts/gen/camp_table.py on the owner's PC"),
        Step("abilities_slim", "data/abilities_slim.json from the new snapshot", [PY, "tools/build_abilities_slim.py"]),
        Step("herolist", "data/herolist.json from the new snapshot", [PY, "tools/build_herolist.py"]),
        Step("innate_history", "data/rules/innate_history.json (which ability is each hero's innate)",
             [PY, "tools/build_innate_history.py"]),
        Step("item_stat_lines", "data/rules/item_stat_lines.json", [PY, "tools/build_item_stat_lines.py"],
             skip=None if history else no_hist),
        Step("item_prices", "data/rules/item_stat_prices.json (gold per point of a stat: the weights of item rows)",
             [PY, "tools/fit_item_prices.py"], skip=None if history else no_hist),
        Step("talent_slots", "data/rules/talent_slots.json", [PY, "tools/build_talent_slots.py"],
             skip=None if history else no_hist),
        Step("creep_since", "data/rules/creep_since.json (the first patch of each neutral creep)",
             [PY, "scripts/gen/gen_creep_since.py"], skip=None if history else no_hist),
        Step("neutral_tiers", "data/rules/neutral_tier_times.json (when each neutral tier opens)",
             [PY, "tools/build_neutral_tier_times.py"], skip=None if history else no_hist),
        Step("ability_registry", "data/rules/abilities_not_in_game.json (~2.5 min: reads every patch)",
             [PY, "tools/build_ability_registry.py"],
             skip=no_hist if not history else None if os.path.isdir(LIQUIPEDIA) else
             f"no Liquipedia cache ({LIQUIPEDIA}): run tools/liquipedia_cache.py, then tools/build_ability_registry.py"),
        Step("creep_abilities", "data/creep_abilities.json (which ability each creep has: the generator's ability blocks)",
             [PY, "scripts/gen/build_creep_abilities.py", version]),
        Step("draft", f"generator draft _generated_p_{version}_v2.py + data/normalized/patches/{version}.json",
             [PY, "tools/generate_patch_code_v2.py", version],
             skip=f"content/p{code(version)}.py exists (proofread pages are never regenerated)" if content else None),
        Step("enchant_values", f"data/rules/enchant_values.json for {version}",
             [PY, "scripts/gen/enchant_values.py", version],
             skip=None if has_enchant_blocks(version) else "no enchantment changes in the content file"),
        Step("enchant_table", f"data/rules/enchant_tables.json for {version}",
             [PY, "scripts/gen/enchant_table.py", version],
             skip=None if has_enchant_blocks(version) else "no enchantment changes in the content file"),
        Step("thumbs", "small WebP copies of new icons (icons/_t/)", [PY, "tools/make_thumbs.py"]),
        Step("build", "the whole site", [PY, "build_site.py"]),
        Step("notes", "Valve's notes today against the stored ones, four newest patches",
             [PY, "tools/notes_refresh.py", "--latest", "4"]),
        Step("check", f"tools/patch_check.py {version}", [PY, "tools/patch_check.py", version]),
    ]


def new_creep_steps(version):
    """What the site cannot learn about a new creep from the game's files: its name, its camp, its row of the table. Its
    numbers, abilities, patch-page block and own page come by themselves."""
    from patch.unit_numbers import new_neutrals
    from patch.weights import _prev_version
    found = new_neutrals(version, _prev_version(version))
    if found is None:
        return [f"new neutral creeps NOT CHECKED: {version} or the patch before it is not in the game-files store"]
    if not found:
        return []
    names = ", ".join(n.replace("npc_dota_neutral_", "") for n in found)
    return [f"new neutral creeps ({names}): builders/creeps.py CREEP_NAME_TO_NPC, CREEP_DISPLAY_NAMES (the game's name), "
            "CREEP_CAMP, AURA_SELF if its aura counts on itself; a row in data/creeps_raw.csv; fetch_icons.py. "
            "tests/test_unit_sheet.py fails until they are listed"]


def remaining(version, source, map_state):
    """The human steps left after a run."""
    out = []
    if not os.path.exists(content_path(version)):
        out.append(f"proofread _generated_p_{version}_v2.py, save it as content/p{code(version)}.py (the skill's "
                   f"annotate.md gates; python tools/lint_tags.py content/p{code(version)}.py), "
                   f"then: python tools/new_patch.py {version} --from enchant_values")
    state, why = map_state
    if state != "same":
        out.append(f"map file {'CHANGED' if state == 'changed' else 'not checked'} ({why}); patch_check's Map rows "
                   "show what is still missing. On the owner's PC: map store + patch_maps.json row, "
                   "extract_map_entities.py, build_terrain_diff.py, SFM render + renders.json, terrain_audit.py, "
                   "Oldgrowth versions/<v> with the three grids (skill reference map.md)")
    out.append("new heroes/items: HERO_SLUG / ITEM_SLUG in patch/images.py, fetch_icons.py, \"Updated item icons\" via "
               "extract_vpk_icons.py; python scripts/audit/check_icons.py")
    out.append("2-3 weeks later: python tools/refresh_weights_data.py")
    if source == "gametracking":
        out.append("GameTracking: make sure the build fetched is the patch's own (rerun with --ref if not)")
    return out


def step_env(base) -> dict:
    """The steps' environment: UTF-8 output, and SLOPPY_DIR = this checkout, so the store's tools read THIS
    RELEASE_HISTORY (7.42, 2026-11-18: their default was the folder from before the move to E:)."""
    return dict(base, PYTHONIOENCODING="utf-8", SLOPPY_DIR=str(ROOT))


def _run(step, version, date):
    if step.func == "register":
        with open(META, encoding="utf-8", newline="") as f:
            raw = f.read()
        eol = "\r\n" if "\r\n" in raw else "\n"           # keep the checkout's line ends
        text = raw.replace("\r\n", "\n")
        have = registered(text, version)
        if have:
            if date and have != date:
                raise SystemExit(f"  {version} is in RELEASE_HISTORY with {have}, not {date} — fix patch/meta.py by hand")
            print(f"  already registered ({have})")
            return 0
        if not date:
            raise SystemExit(f"  {version} is not in RELEASE_HISTORY: give its release date (dd.mm.yyyy)")
        from patch.atomic_write import atomic_write_bytes
        # all or nothing: a cut-off write would leave half of patch/meta.py, and every build reads it
        atomic_write_bytes(META, register(text, version, date).replace("\n", eol).encode("utf-8"))
        print("  " + entry_line(version, date).strip())
        return 0
    env = step_env(os.environ)
    return subprocess.run(step.argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL).returncode


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):            # the Windows console is cp1251
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version")
    ap.add_argument("date", nargs="?", help="release date dd.mm.yyyy (needed when the patch is not registered yet)")
    ap.add_argument("--source", choices=("game", "gametracking"), default="game")
    ap.add_argument("--ref", help="GameTracking commit (with --source gametracking)")
    ap.add_argument("--from", dest="start", help="start at this step (names: see --dry-run)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, run and change nothing")
    args = ap.parse_args(argv)
    if not _VERSION.match(args.version):
        ap.error(f"version like 7.42 or 7.41g, not {args.version!r}")
    if args.date:
        try:
            _day(args.date)
        except ValueError:
            ap.error(f"date as dd.mm.yyyy, not {args.date!r}")
    steps = plan(args.version, args.date, args.source, args.ref)
    names = [s.name for s in steps]
    if args.start and args.start not in names:
        ap.error(f"--from: one of {', '.join(names)}")
    first = names.index(args.start) if args.start else 0
    print(f"New patch {args.version} ({args.source}){' — DRY RUN, nothing runs' if args.dry_run else ''}")
    failed = []
    for n, step in enumerate(steps, 1):
        label = f"[{n:2}/{len(steps)}] {step.name:15} {step.what}"
        if n - 1 < first:
            print(f"{label}\n         skipped (--from {args.start})")
            continue
        if step.skip:
            print(f"{label}\n         skipped: {step.skip}")
            continue
        cmd = "edit patch/meta.py" if step.func else subprocess.list2cmdline(["python"] + step.argv[1:])
        print(f"{label}\n         $ {cmd}", flush=True)
        if args.dry_run:
            continue
        code_ = _run(step, args.version, args.date)
        if code_ and step.name in REPORT_STEPS:
            failed.append(step.name)
        elif code_:
            print(f"\nFAILED at step '{step.name}' (exit {code_}). Fix it, then resume:\n"
                  f"  python tools/new_patch.py {args.version}{' ' + args.date if args.date else ''} "
                  f"--source {args.source}{' --ref ' + args.ref if args.ref else ''} --from {step.name}")
            return 1
    state = map_status(args.version, args.source)
    print("\nStill human (this command cannot do it):")
    # a dry run touches nothing, git included: its new creeps show on the real run
    creeps = [] if args.dry_run else new_creep_steps(args.version)
    for line in remaining(args.version, args.source, state) + creeps:
        print(f"  - {line}")
    if "notes" in failed:
        print("\nValve's notes differ from ours, or could not be read (step 'notes' above): update the page's rows, then "
              "python tools/notes_refresh.py <v> --write")
    if "check" in failed:
        print("\npatch_check reports MISSING steps (above) — the human steps listed here close them.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
