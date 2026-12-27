# Workflow: adding a new patch

The whole site is built by a single entrypoint:

```powershell
python build_site.py
```

`build_site.py` runs every step (patch pages, tables, calendar, index, terrain,
hero lab, …) and writes output to `dist/`. `builders/build_patches.py`
auto-discovers `content/p*.py` modules and runs them in the chronological
order derived from `patch/meta.py` — there is no manual import list to edit.

## The one command (2026-10-21)

When a patch ships, the whole data side is one command — every page then picks up the new values by itself:

```powershell
python tools/new_patch.py 7.42 21.10.2026                         # files from the local game
python tools/new_patch.py 7.42 21.10.2026 --source gametracking   # no game at hand (--ref <sha> for a given build)
python tools/new_patch.py 7.42 --dry-run                          # the plan only: nothing runs, nothing changes
python tools/new_patch.py 7.42 --from enchant_values              # resume (after proofreading, after a failure)
```

| # | Step | Script | Automatic? |
|:-:|:---|:---|:---|
| 1 | register | `RELEASE_HISTORY` row in `patch/meta.py` (version, date, filename; a new cycle gets its comment) | yes |
| 2 | fetch | `scripts/fetch/extract_patchnotes.py <v> --local` or `fetch_gametracking.py <v> [--ref]` | yes (pick the patch's build: `tests/test_innate_history.py` fails on a snapshot taken before its patch) |
| 3 | slim | `tools/slim_from_kv.py <v>` | yes |
| 4 | meta | `builders/build_patches.py` (site_meta.json — before the top-ups, they map by date) | yes |
| 5 | store | `<store>/tools/build_store.py add <v> [--local]` — the patch's game files into our store (`--local`: from the installed game; with `--source gametracking`: from the archives) | only where the store is on this PC (`DOTA_FILES_DIR`) |
| 6 | client_version | `tools/build_patch_client_versions.py <v>` — the patch's live build, its exact release time | same |
| 7 | publish | `<store>/tools/publish.py` — checks (tags = builds.json, tests), saves the remote to `.cache/backups/`, pushes main and the tags (overwrites them after a rebuild); Claude may run it without asking | same |
| 8–11 | npc_units, heroes_raw, npc_abilities, itemlist | `fetch_npc_history`, `fetch_hero_history`, `fetch_ability_history` (read the store), `fetch_itemlist` (Valve's datafeed) | yes |
| 12 | shops | `scripts/fetch/extract_shops.py` | local game only |
| 13 | camp_table | `scripts/gen/camp_table.py <v>` — which creeps a camp may roll, from server.dll | local game only |
| 14–15 | abilities_slim, herolist | `tools/build_abilities_slim.py`, `tools/build_herolist.py` | yes |
| 16 | innate_history | `tools/build_innate_history.py` (which ability is each hero's innate, per patch) | yes |
| 17–19 | item_stat_lines, item_prices, talent_slots | `tools/build_item_stat_lines.py`, `tools/fit_item_prices.py` (gold per point of a stat, for the weights), `tools/build_talent_slots.py` | only where the store is on this PC (`DOTA_FILES_DIR`) |
| 20–22 | creep_since, neutral_tiers, ability_registry | `scripts/gen/gen_creep_since.py`, `tools/build_neutral_tier_times.py`, `tools/build_ability_registry.py` (~2.5 min, needs the Liquipedia cache `outputs/liquipedia/wikitext`) | only where the store is on this PC (`DOTA_FILES_DIR`) |
| 23 | creep_abilities | `scripts/gen/build_creep_abilities.py <v>` | yes |
| 24 | draft | `tools/generate_patch_code_v2.py <v>` | only while `content/p<code>.py` does not exist |
| 25–26 | enchant_values, enchant_table | `scripts/gen/enchant_values.py`, `enchant_table.py <v>` | when the content file changes an enchantment (tiers from the game's `neutral_items.txt`) |
| 27 | thumbs | `tools/make_thumbs.py` — small WebP copies of new icons | yes |
| 28 | build | `build_site.py` | yes |
| 29 | notes | `tools/notes_refresh.py --latest 4` — did Valve edit the notes of the newest patches; GitHub also checks it every day (`audit-live.yml`) | reports, does not stop the run |
| 30 | check | `tools/patch_check.py <v>` | reports, does not stop the run |

The command's exit code is 1 when a step failed, or when `notes` or `check` found something.
Each step prints what it does; the first failure stops the run and prints the `--from` line to resume.
The store (2026-10-24) is our private git repo of the game's plain-text files, one commit per patch, tag = version
(local clone `~/dota-patch-files`, env `DOTA_FILES_DIR`); what it holds and how each patch's build is
chosen is in its own README (`dota-patch-files/README.md`) — not repeated here. Sloppy reads it only through
`patch/game_files.py` (`read` / `read_bytes` / `path` / `listing` / `npc` / `versions`). The `publish` step sends
the store to GitHub — BEFORE pushing Sloppy: CI lays out the raw files of every patch from it.
**Raw files in `data/stats/<v>/` are not in git** (2026-10-24): `heroes/npc_dota_hero_*.txt` (7.34e+), the root KV
files (7.41c+) and `npc_dota_hero_base.txt` (7.41f+) are git-ignored and written from the store by
`python tools/game_files.py materialize` (rules: `raw_plan`; ~20 s). CI (`build.yml`) checks the
store out with the read-only deploy key in the secret `DOTA_FILES_DEPLOY_KEY` and runs it before the tests. On a new PC:
clone the store, then run `materialize`. Without them `build_site.py` stops at once (exit 2) and prints these two
steps (`game_files.missing_raw`), instead of failing in three builders.
**Still human** (printed at the end): proofread `_generated_p_<v>_v2.py` into `content/p<code>.py` (Steps 4–5 below)
and run the command again `--from enchant_values`; new slugs / icons (Step 5); the map, when the map file changed —
SHA-1 of the game's `maps/dota.vpk` against the previous patch's row in `data/map/patch_maps.json` (GameTracking has
no map file: then it says "not checked") — Terrain and Oldgrowth need the owner's PC (SFM render, Source2Viewer, Steam
depots); the weights 2–3 weeks later (Step 2c). The steps below are what the command runs, for reading and for doing
one by hand.

## Step 1 — Register patch metadata

Add the new version to `patch/meta.py` → `RELEASE_HISTORY`: `version` + `date` (+ `filename`
`patches/<version>.html`) in its chronological place. `PATCHES` (the nav dropdown) is derived from it and from the
`content/p*.py` files automatically; `tests/test_patch_picker.py` fails when a page misses the picker. Nothing
else holds a version: scripts that need one take it as an argument or read the newest patch from `RELEASE_HISTORY`
(the hand-kept `PATCH_ENTRY_COUNTS` table is gone, 2026-10-21: nothing on the site read it).

## Step 2 — Fetch the full data snapshot

The strict CI manifest requires `data/stats/<version>/` to contain every
input that builders + audits consume. Refresh the JSON-derived files via
the fetch scripts in `scripts/fetch/`:

```powershell
python scripts/fetch/fetch_npc_history.py     # npc_units.json (from the store)
python scripts/fetch/fetch_hero_history.py    # heroes_raw.json (from the store)
python scripts/fetch/fetch_ability_history.py # npc_abilities.json (from the store)
python scripts/fetch/fetch_itemlist.py        # itemlist.json (Valve's datafeed)
```

`data/stats/<version>/` must end up with this exact set of files
(otherwise the "latest patch coverage" audit in CI fails):

```
items.txt, items.json
units.json
npc_units.txt, npc_units.json
npc_abilities.txt, npc_abilities.json
npc_heroes.txt
heroes.json, heroes_raw.json
abilities.json, ability_ids.json
heroes/             ← npc_dota_hero_<slug>.txt per hero entry in heroes.json
```

The per-hero KV files in `heroes/` are checked against the hero list in
`heroes.json`; a single missing hero fails the build.

The four scripts above only *top up* an existing `data/stats/<version>/`
directory — they never create it. The base of the snapshot (the raw Valve KV
`.txt` files, their slim JSON parses, and the `heroes/` dir) comes from the game
itself (below: the live VPK, or GameTracking when the game is not at hand); the
parsers are the extractors in `tools/fetch_stats.py` (`extract_heroes` →
`heroes.json`, `extract_items` → `items.json`, `extract_units` → `units.json`,
`extract_abilities` → `abilities.json`, `extract_ability_ids` →
`ability_ids.json`), run by `tools/slim_from_kv.py` — the same parsers that
produced every historical snapshot, so the JSON shape stays stable.

Then add the patch to the store (`build_store.py add <v> [--local]` in the store
repo, then push it: the store step of `tools/new_patch.py`) and run the three
store top-ups (`fetch_npc_history`, `fetch_hero_history`, `fetch_ability_history`);
they read `data/site_meta.json` patch dates and the patch's own build from the
store (`patch/game_files.py`) and fill in `npc_units.json`, `npc_abilities.json`,
`heroes_raw.json`. Until 2026-10-24 they read dotabuff/d2vpkr ("the last commit
before the next patch" — the end-of-patch state, not the patch's own).

Sanity-check the snapshot against the patch notes before trusting it — a
couple of "decreased by N" rows (e.g. a base-armor or base-regen change)
should match the KV diff between the previous version and the new one.

**Fast path (minutes after release):** once Steam has updated the client, write the
raw KV straight from the live VPK (the same paths `scripts/fetch/extract_patchnotes.py` uses; keep
`data/stats/**` LF per `.gitattributes`), then derive the slim JSONs locally:

**Backup when the local game is not at hand** (the owner 2026-10-07): the same files, the same places, from
SteamTracking/GameTracking-Dota2 (it dumps every game build since 2026-10-07; commit subjects start with the build
number). Writes only changed files, pushes nothing; then `slim_from_kv` as below:

```powershell
python scripts/fetch/fetch_gametracking.py 7.42 --dry-run   # what would change against data/stats/7.42
python scripts/fetch/fetch_gametracking.py 7.42             # write them (newest build; --ref <sha> for another)
```

Mind the build: GameTracking's newest build can be LATER than a patch (2026-10-07: client 6946 changed Necronomicon —
cost 2050 → 2700, Staff of Wizardry instead of 2 Sobi Masks, +15/20/25 Intelligence instead of mana regen — with no
patch notes, three weeks after 7.41f). Never refresh an old patch's snapshot with it; pick the build of the patch
(`--ref`).

```powershell
python tools/slim_from_kv.py 7.42          # heroes/items/units/abilities/ability_ids .json from the .txt
python tools/slim_from_kv.py 7.41e --check # self-test: regenerate and diff against the committed files
```

Then run `python build_site.py patch` (writes `data/site_meta.json` with the new version) BEFORE the
four top-up scripts above — they map patches by `site_meta.json` dates; run them first and they
rewrite the PREVIOUS latest patch with live data instead.

## Step 2b — Refresh the GLOBAL snapshots (easy to forget)

Step 2 only fills `data/stats/<version>/`. These repo-wide files live outside that folder and silently go stale
otherwise (7.41e shipped 30.07 and `patchnotes_english.txt` still had 0 of its keys weeks later). `tools/new_patch.py`
refreshes all of them; by hand:

| File | Feeds | How to refresh |
|---|---|---|
| `data/patchnotes_english.txt`, `dota_english.txt`, `abilities_english.txt` | generator section order + `_info` notes, calendar "major patch" counts, OLD-desc lifts, ability / hero / unit names | `python scripts/fetch/extract_patchnotes.py <v> --local` (the live VPK; also writes `data/stats/<v>/` KV; without `--local` it uploads through the GitHub API) or `fetch_gametracking.py <v>` |
| `data/abilities_slim.json` | ability display names, innate detection (`patch/elements.py`), slug audit (CI + `tests/test_ability_slugs.py`) | `python tools/build_abilities_slim.py` — merges the newest snapshot's abilities (`npc_abilities.txt` + `heroes/`, `"Innate" "1"`) with their `abilities_english.txt` names (talent `{s:…}` numbers filled); rows of removed abilities stay, old pages name them |
| `data/herolist.json` | hero name resolution (generator, audits, Hero Stats) | `python tools/build_herolist.py` — the hero files' `HeroID` / `AttributePrimary` / `Complexity` + `npc_dota_hero_<x>:n`, only `"Enabled" "1"`, game order (equals the old datafeed copy) |
| `data/itemlist.json` | item names / Hero Lab item list / neutral pool | `python scripts/fetch/fetch_itemlist.py` (Valve's live datafeed) |
| `data/shops.txt` | shop categories (Item Changes, items_dyn) | `python scripts/fetch/extract_shops.py` (local game) |

Gate: `tests/test_snapshots_fresh.py` fails when `patchnotes_english.txt` has no `DOTA_Patch_<version>_` keys for the
newest patch, when `abilities_slim.json` or `herolist.json` differ from what the writers make of the newest snapshot,
when `itemlist.json` does not list exactly the items of the newest `items.txt`, or `shops.txt` names an item it lacks.

For a patch that ships a new map file, its Terrain page: render the map, add its
picture + mapdata + `data/map/patch_maps.json` / `renders.json` rows, `python scripts/gen/build_terrain_diff.py`
(docs/terrain.md, "One page per patch"), then `python scripts/gen/terrain_audit.py <patch>` against the notes and
add every map change no note mentions to docs/terrain.md's "Map changes no note mentions" (tracked every patch, the
owner 2026-10-02). The Terrain nav link and the index tile find the newest Terrain page themselves
(`site_common.latest_terrain_href` → `terrain.latest_page_file`).

## Step 2c — Refresh the external data behind the weights

Two tables come from how pros actually play, not from Valve's files, and drift with the meta:

```powershell
python tools/refresh_weights_data.py          # everything (~20 min, the talent feature pass is slow)
python tools/refresh_weights_data.py --fast   # skip that pass (enough when no talents were reworked)
```

| File | What | Source |
|---|---|---|
| `data/rules/ability_priority.json` | share of the first 10 skill points per ability → 0.7–1.3 multiplier | **match database** (path in `MATCH_DB` / `.sloppy/match_db.txt`, table `ability_builds`, last 365 days and 21 days before each patch); a hero under 200 skill points stays at 1.0 |
| `data/rules/talent_shift.json`, `talent_tiers.json` | talent replacements: pick-share shift + level moves | research folder `outputs/valve-revealed-weights-20260915` (KV of each patch from the store, `common.game_file`); new patch windows from **the match database**, history cached from OpenDota |

Run it after a patch has been out for 2–3 weeks (there are no picks on day one) and monthly otherwise; a
scheduled task does the monthly run. Then `python build_site.py`, tests, commit `data/rules/*.json`.
Formula and validation: [weights.md](weights.md).

## Step 3 — Generate the scaffold + normalized JSON

```powershell
python tools/generate_patch_code_v2.py 7.42
```

Produces two artifacts in one pass:

- `_generated_p_7.42_v2.py` — Python scaffold built on the `patch/` helper
  API (review and discard after saving as content).
- `data/normalized/patches/7.42.json` — structured per-change artifact
  (required by CI and consumed by `tools/validate_data.py`).

## Step 4 — Review and save as content

Save the reviewed scaffold body as `content/p742.py`. The minimal wrapper:

```python
from patch.api import *

def build():
    write_head("7.42", "DD.MM.YYYY")
    # ... generated body ...
    write_footer()
    save_html('patches/7.42.html')
```

`builders/build_patches.py` auto-discovers this file — **do not** add an
import anywhere.

Review checklist for the scaffold (auto-detector is right ~80% of the time):

- Tag direction (`t("BUFF")` / `t("NERF")` / `t("REWORK")` / `t("NEW")` /
  `t("DEL")` / `t("MISC")` / `t("QoL")`).
- `l=True` on cooldown / mana cost / BAT / penalty rows.
- Formula rows — `bf()` / `li_formula()` lambdas.
- New hero / item / ability slugs (see Step 5).

**Check the rows against the game files** (2026-10-30, owner: "научить генератор подобные предложения проверять и
сравнивать с другими версиями" — a report first, no page edits):

```
python tools/kv_review.py 7.42
```

Needs the site built and the normalized JSON. Three parts: (1) Valve's "from" the game did not have, not yet marked
wrong-word; (2) every row in words (no "from … to") with what changed in its ability's files — the facts for its
"?", and **проверить тег** where a row tagged NEW / BUFF / MISC / QoL sits over a new reduction / penalty key
(7.37d Leech Seed "Now heals creeps for 50% effectiveness" = a new `creep_heal_reduction_pct` 50, a cut); (3) changes
in the files of the page's abilities no row states — that hero's hidden changes. It knows a value moved inside the
file, per tick vs per second, a facet's "+x" on the base, talents inside the ability, numbers written in a row's
text, a new hero's abilities. The meaning (nerf or new) stays with a person. Hidden findings are private: print the
report, do not commit it. Hero abilities only for now (not items). Tests `tests/test_kv_review.py`.

## Step 5 — Register new entities and verify icons

New hero or item with a slug that differs from its display name — add the
mapping in `patch/images.py`:

```python
HERO_SLUG["New Hero"] = "new_hero_slug"
ITEM_SLUG["New Item"] = "new_item_slug"
```

Confirm ability slugs against the authoritative source:

```powershell
python -c "import json; print(json.load(open('data/abilities_slim.json'))['<slug>'])"
```

A slug that does not exist in `abilities_slim.json` (the KV-derived
authoritative source per the `sloppy_kv_files_authoritative` convention) is
a real bug — do not work around it by copying another ability's PNG. If the
slug is real but Valve publishes no public CDN icon, add it to
`KNOWN_INNATE_NO_CDN_ICON` in `patch/known_exceptions.py`; the existing
fallback in `patch/elements.py` will render `innate_icon.png` directly.

Fetch the new icons — from the CDN, and for a CDN 404 from the game files (the KV `AbilityTextureName`, then
`panorama/images/spellicons/` in the client's VPK):

```powershell
python scripts/fetch/fetch_icons.py
```

### "Updated item icons for …" rows

When the patch notes announce redrawn item art, the web CDN is **not** a usable
source for days — it keeps serving the previous art (7.41e: patch on 30.07, CDN
files still stamped 25.03). The game client has the new art immediately, so pull
it out of the VPK instead:

```powershell
python scripts/fetch/extract_vpk_icons.py splintmail hydras_breath
python scripts/fetch/extract_vpk_icons.py --check          # сверить все 459 иконок
python scripts/fetch/extract_vpk_icons.py --check --write  # и записать расхождения
```

The script reads `panorama/images/items/<slug>_png.vtex_c` out of
`pak01_dir.vpk` and decodes both variants Valve uses (DXT5+YCoCg and BGRA8888).
`--check` is also the audit: it reports every local icon whose art drifted from
the client.

## Step 6 — Build and run the gates

```powershell
python -m pytest tests -q
python build_site.py
python tools/validate_data.py
python scripts/audit/check_icons.py
python scripts/audit/audit_all.py
python tools/patch_check.py 7.42      # every step of this routine: OK / MISSING / WARN, exit 1 on MISSING
```

Open `dist/patches/7.42.html` in a browser and verify filters, per-level
expanders, icons, and that no Python exceptions surface during the build.

## Step 7 — Commit and deploy

Push to `main` after every gate is green.

## Hero Changes / Item Changes pages

`builders/entity_changes.py` (build step `echg`, runs after `patch`) lifts every hero/item block verbatim
from the rendered `dist/patches/*.html` and writes `dist/heroes/<slug>.html`, `dist/items/<slug>.html`
(newest patch first, weighted score next to each version, dynamics row on top) plus the index grids
`hero_changes.html` / `item_changes.html` (Materials → Heroes / Items, and tiles on the main page). Entity
headers on patch pages link there (`_entity_link` in `patch/elements.py`). Nothing to do per patch: a new
`content/p*.py` shows up automatically on the next build.

The index pages mirror the game: `hero_changes.html` is the hero picker (Strength / Agility / Intelligence /
Universal columns, vertical portraits from `icons/heroes_vert/<npc>.jpg`, alphabetical row by row), `item_changes.html`
is the shop (Basics | Upgrades | Neutral Items panels, categories from `data/shops.txt` via the Hero Lab `SHOP_ORDER`,
neutral tiers with unlock times and enchantments in KV order; the manifest tier is 0-based). Removed items sit behind
"Show deleted"; a category or column with nothing visible collapses.
Under each attribute column a summary block (`_hero_group_stats`) pins to the bottom: melee/ranged split, the category attribute's highest/lowest base and gain with the hero, and averages (move speed, level-1 HP/mana = 120+22·Str / 75+12·Int, STR/AGI/INT). Universal uses the sum of all three attributes.

Ability chips on a hero page also pull in **talents**: at build time `_tag_talent_rows` marks every row of a
Talents block that names one of the hero's abilities (`data-ec-ab="Nether Ward|Life Drain"`, longest name
wins on overlaps), and the filter in `src/js/changes-filters.js` keeps only those rows while a chip is active. A current
ability changed only through talents (Pugna's Nether Blast) gets a chip of its own. Facets are not matched.

## CI gates

Two workflows live in `.github/workflows/`:

- **`build.yml`** — runs on every push to `main` (and on PRs). Required
  before deploy: pytest, full `build_site.py`, minification verification,
  normalized-JSON validation, content-rule audits (tag direction, BAT
  `l=True`, trailing whitespace, ul balance), the strict current-patch
  manifest check, and `check_icons.py`. A failure here blocks the GitHub
  Pages deploy.
- **`audit-live.yml`** — runs on a daily schedule (and on
  `workflow_dispatch`). Performs `audit_all.py`, which makes ~128 live
  HTTP requests to `dota2.com/datafeed/...` to verify display names against
  Valve's live API. **Deliberately decoupled from the deploy path** — a
  Valve outage or rate limit must not block an otherwise-good deploy.

## Scroll-performance probe

`tools/perf_probe.py` is a reusable Playwright tool that measures real scroll
jank on any set of pages: it loads a page headless, then programmatically
scrolls top-to-bottom while recording per-frame times (p50/p95/max, % of
frames over 16.7ms/33ms), `longtask` entries, CDP `Performance.getMetrics`
deltas (Layout/RecalcStyle/Script duration), and static DOM stats (element
count, depth, images, box-shadow/filter/backdrop-filter/sticky/will-change/
transform counts).

```powershell
# Requires a static server for dist/ on :8799 (python -m http.server 8799 from dist/)
python tools/perf_probe.py                          # default page set, budget p95<=25ms
python tools/perf_probe.py --urls heroes/anti-mage.html hero_changes.html
python tools/perf_probe.py --label before            # writes outputs/perf/<date>_before.json
python tools/perf_probe.py --label after --budget-p95 20
```

It prints a table (p95, %>16.7ms, %>33ms, long tasks, Layout/Recalc/Script ms,
PASS/FAIL) and writes the full JSON to `outputs/perf/<date>[_<label>].json`.
Exit code is non-zero if any page's p95 frame time exceeds the budget, so it
can be wired into CI later.

For root-causing a regression, use `--extra-style <css-file>` /
`--extra-script <js-file>` to A/B-test a suspect rule or listener via
`page.add_style_tag` / `context.add_init_script` before re-running the probe
— compare the JSON before/after to confirm causation instead of guessing.
Known finding (2026-09-23): the giant single-page patch documents
(`patches/7.41.html`, `patches/7.38.html`, 12k-20k+ DOM nodes) still show
multi-second `RecalcStyleDuration` under scroll — proven (via a temporary
`:has()`-stripped stylesheet swapped in through `context.route`) to come from
the ~50 `:has()` selectors in `styles.css` combined with the page size; a full
fix means computing those conditions at build time into plain classes and is
tracked as follow-up work, not yet done.

## Common errors

| Error | Cause |
|---|---|
| `RuntimeError: AoE Increase: missing local icon for ability slug …` | A referenced ability PNG isn't present under `icons/abilities/` and isn't on `KNOWN_INNATE_NO_CDN_ICON`. Restore the file or add it to the allowlist. |
| `Latest patch coverage FAILED for 7.42` | One of the required files in `data/stats/7.42/` is missing, or normalized JSON wasn't generated. See Step 2 + Step 3. |
| `KeyError` in `t()` | Unknown tag — only `BUFF`/`NERF`/`REWORK`/`MISC`/`QoL`/`NEW`/`DEL` are valid. |
| Filter doesn't catch a row | `data-tag` attribute missing — check the `b()` / `t()` call on the row. |
| Per-level table doesn't expand | `bf()` table not threaded through `extra=` on the `li()`. |
| BAT row tagged the wrong direction | Missing `l=True` on `b(old, new)`. |


## Old tooltips of any patch (2026-09-27)

`patch/loc_history.py` reads the game's localization of any patch (abilities, items, talents, facets, hero texts) from
the store — `resource/localization/{abilities,dota}_english.txt` of the patch's own build, before 7.20 the single
`resource/dota_english.txt` (until 2026-10-24: a fetch script (removed) and a git-ignored `outputs/loc_history/`
from d2vpkr — both gone, nothing to run after a new patch: the `store` step of `tools/new_patch.py` covers it). Read a
tooltip as it was: `patch.loc_history.tooltip(key, "7.37e")` — numbers stay as %placeholders%, fill them from that
patch's KV. Old descriptions on the site (ability_change / item_abilities_change) come from here — never invented.

## Liquipedia cache (2026-10-23)

`python tools/liquipedia_cache.py sync heroes items mechanics` keeps the Liquipedia pages of every hero, item and
mechanics article plus their `/Changelogs` in `outputs/liquipedia/` (git-ignored, CC BY-SA). A page is downloaded again
only when its revision changed; the tool keeps Liquipedia's limits by itself (2 s between requests, 30 s for rendered
pages, gzip, stop on 429) — never call the Liquipedia API directly (2026-10-23 a burst got us blocked). Read:
`get "Roshan/Changelogs"` (wikitext), `html "Roshan"` (rendered text with template values), `grep "Glyph" --in Changelogs`
(offline search). Tests: `tests/test_liquipedia_cache.py`.

## Full item data of any patch (2026-10-24)

`data/stats/<v>/items.json` keeps only cost, cooldown and mana fields (full `items.txt` only from 7.41c). For any
other field or the shop category use `python tools/item_history.py <item_x> <version> [...] [--show]` (any patch
since 7.08): it reads `items.txt`, `neutral_items.txt` and `shops.txt` of the patch's own build from the store
(`patch/game_files.py`; until 2026-10-24 from local clones of the GameTracking and DOTA2_CLIENT archives) and prints every
changed field against the previous patch. The patch's build = the first build with its notes and without the next
patch's notes, plus release-day fixes within 24 h (owner 2026-10-24; values reach the notes only there: 7.27, 7.31, 7.41 Batrider talents), and up to 7 days later the last build that brings a value of the patch's own notes from exactly A to exactly B (11 patches, e.g. 7.39c Sand King 28 h, 7.40 Spectre Haunt 44 h; store `builds.json` "notes+late"); how it is chosen
is in the store's README. Patches whose notes never shipped in the game (7.20, 7.20b, 7.23, 7.28) take the first
`items.txt` change of the release day. Checked 2026-10-24 against the slim snapshots: all 118 patches map to a build; the remaining
differences are snapshot errors (7.23, 7.23a, 7.33d, 7.33e, 7.34d items). Tests: `tests/test_item_history.py`.
