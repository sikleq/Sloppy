# Architecture

## Data flow

```
data/<version>_datafeed.json        (Valve datafeed JSON, cached)
data/stats/<version>/               (full per-patch KV+JSON snapshot)
        ↓
tools/generate_patch_code_v2.py           (parser → patch/ helper calls)
        ↓
_generated_p_<version>_v2.py        (intermediate, reviewed by hand)
data/normalized/patches/<ver>.json  (structured artifact, CI-required)
        ↓
content/p<version>.py               (reviewed def build(); auto-discovered)
        ↓
build_site.py                       (single entrypoint, runs all steps)
   └─ builders/build_patches.py     (auto-discovers content/p*.py)
   └─ builders/{creeps,mana_items,heroes_stats,heroes_dyn,
               items_dyn,hero_lab,aoe_increase,runes,formulas,terrain,silent}.py
        ↓
dist/                               (final site, served by GitHub Pages)
```

**One command for the data side** (2026-10-21): `tools/new_patch.py <v> [<date>]` registers the patch, fetches and
slims the game files, runs the top-ups and the writers of the shared tables (`tools/build_abilities_slim.py` →
`data/abilities_slim.json`, `tools/build_herolist.py` → `data/herolist.json`, `fetch_itemlist.py`, `extract_shops.py`),
drafts `content/p<v>.py`, builds and runs `patch_check.py` — see [workflow.md](workflow.md#the-one-command-2026-10-21).
Every shared file has a writer and a freshness gate (`tests/test_snapshots_fresh.py`). Silent Changes
(`builders/silent.py`) diffs the per-hero files and the root `items.txt` / `npc_units.txt` / `npc_abilities.txt` of
consecutive patches, plus the heroes' own numbers (section "Hero stats": attributes, armor, damage, ability slots —
from `npc_heroes.txt` up to 7.41e, from each hero file's `DOTAHeroes` block and `npc_dota_hero_base.txt` since 7.41f).

## The `patch/` package

Helpers are imported in every `content/p*.py` via `from patch.api import *`.

| Module | Purpose |
|---|---|
| `patch/images.py` | CDN constants, `HERO_SLUG` / `ITEM_SLUG`, `_LOCAL_ABIL_ICONS` |
| `patch/badges.py` | `gradient_class()`, `b()`, `br()`, `bf()`, `t()`, `scale_pill()` |
| `patch/elements.py` | HTML helpers: `hero_header()`, `item_header()`, `section()`, `ability()`, `li()` (its steps `_li_text` … `_li_inner`), `info_tip()`, … |
| `patch/enchants.py` | enchantments, cut out of `elements.py` (2026-11-07): `enchant_list_head`, `enchant_row`, `enchant_header` with its tier table, `enchant_tier_box` chips, `souvenir_chip`; `elements` imports `_ench_covered` back at its end |
| `patch/row_scores.py` | the rows' tallies and scores in the patch dynamics (`_dyn_record_li`, `_dyn_record_card`, rows counted once per block: damage, replacements, components panel, signal R), cut out of `elements.py` (2026-11-07) |
| `patch/terrain_notes.py` | a terrain note's words (`note_phrase`, `wrap_phrase`) and, cut out of `elements.py` (2026-11-07), its pictures, button and number chip (`terrain_note`, `terrain_button`, `terrain_num_chip`) |
| `patch/formula_rows.py` | `formula_change`, `li_formula`, cut out of `elements.py` (2026-11-07) |
| `patch/captains_mode.py` | `cm_draft`, cut out of `elements.py` (2026-11-07) |
| `patch/note_boxes.py` | `note_box`, `bug_note`, `subnote`, `section_intro`, cut out of `elements.py` (2026-11-07) |
| `patch/cards_*.py` | the cards, cut out of `elements.py` (audit 2026-10-26 #8): `cards_hero_stats` (hero stat card), `cards_aghs` (Aghanim's), `cards_item_abilities` (`item_abilities_change`), `cards_item_stats` (`properties_change`, `components_change`), `cards_ability_change` (`ability_change`, `new_ability`), `cards_facets` (`new_facet`, `facet_change`, 2026-11-06; `patch/api.py` takes them from it). They import their helpers from `elements` (or the helpers' own modules), which imports the others back at its end; `patch/__init__.py` loads `elements` first |
| `patch/site_common.py`, `kv.py`, `game_files.py`, `loc_history.py`, `terrain_index.py` | the core every builder shares: site header, the KV parser, the game-files store, old tooltips, which patches get a Terrain page. `patch/` imports nothing from `builders/` or `tools/` (`tests/test_layers.py`) |
| `patch/output.py` / `patch/state.py` | `W()` writer accumulator + `_State` build singleton |
| `patch/page.py` | `write_head()` / `write_footer()` / `save_html()`; reads the glued `src/css/*.css` + `src/js/*.js` (`patch/css_bundle.py`, `patch/js_bundle.py`) from disk, minifies into `dist/`, stamps a cache-busting `?v=` |
| `patch/meta.py` | `PATCHES`, `RELEASE_HISTORY`, `latest_stats_version()` |
| `patch/known_exceptions.py` | shared ability/icon allowlists (imported by audits AND builders so they cannot drift) |
| `patch/rosters.py` | hero/item rosters, writes `.cache/_dynamics.json` (copied into `dist/`) |
| `patch/html_util.py` | shared HTML helpers: `div_end`, `strip_tags`, `plain` |
| `patch/versions.py` | `version_key`, the one order of patch versions |
| `patch/index_page.py` / `patch/calendar.py` | landing "inventory book" + calendar/cadence infographic |
| `content/p<version>.py` | per-patch `def build()` — auto-discovered, never imported manually |
| `builders/build_patches.py` | orchestrator — walks `content/p*.py` in chronological order from `RELEASE_HISTORY` |

`python build_site.py` writes everything to `dist/`: one HTML per patch
under `dist/patches/`, plus `index.html`, `calendar.html`, `units_stats.html`
(with `creeps.html` / `neutral_creeps.html` / `materials.html` redirects),
`unit_abilities.html`, `structures.html`, `heroes_stats.html`, `heroes_dyn.html`,
`items_dyn.html`, `hero_lab.html`, `mana_items.html`, `aoe_increase.html`,
`terrain_<code>.html` (one per map-changing patch) + `terrain_stats.html`,
`hero_changes.html` / `item_changes.html` / `unit_changes.html`, the
`dist/patches/silent/*.html` KV-diff pages, `_dynamics.json`, and minified
copies of `styles.css` + `src/scripts-<kind>.js`. `src/css/` and `src/js/`
in the repo are **source files, not outputs**.

### Patch-dynamics widget (dyn-cells)

Each entity header (`hero_header`/`item_header`/`unit_header`/`plain_header`) calls
`_register_entity()`, which emits an `id="dyn-<kind>-<slug>"` and feeds the per-patch
tag tally (`_dynamics.json`); `src/js/patch-dynamics.js` then renders a diamond row on every
`.entity[id^="dyn-"]`. **Exception:** everything under the big **"General Updates"**
section (slug `general` — General Changes, Map Objectives, Terrain Changes, Captains
Mode, …) gets **no dyn-cells**. `_register_entity()` short-circuits when
`_State.current_section_slug == 'general'` (set by `section()`), so no id is emitted
and nothing there is tallied. This is automatic — any `plain_header` placed in
General Updates is covered without per-call flags.

### Ability icons — missing-file fallback

`ABIL_CDN` points at the local mirror `../icons/abilities/`. When a slug's local PNG
is absent (most innate abilities have no public CDN icon), `ability()` renders the
fallback **directly as the `<img src>`** (innate → `innate_icon.png`, else
`missing.svg`) instead of a broken path patched by `onerror` — otherwise the
entity-search dropdown (which reads `img.src`) showed the wrong icon. The set of
present files is cached in `_LOCAL_ABIL_ICONS` at module load.

Confirmed-real innates without public CDN art live in
`patch/known_exceptions.py::KNOWN_INNATE_NO_CDN_ICON`. **Builders must not
silently substitute** `innate_icon.png` for any other missing slug — that
would hide an accidentally-deleted icon from `check_icons.py`. The
established three-state pattern (see `builders/aoe_increase.py`):

```
if local_png_exists:        use it
elif slug in allowlist:     emit innate_icon.png directly
else:                       raise RuntimeError — real missing file
```

## tools/generate_patch_code_v2.py

The canonical scaffold generator (datafeed-aware):

1. Loads the cached datafeed JSON (`data/<version>_datafeed.json`) + `itemlist.json` / `herolist.json`.
2. Walks each top-level section (General → Items → Neutral Creeps → Neutral Items → Heroes) and each entity's note tree, preserving the `indent_level` hierarchy, facet subsections, aghanims markers, and info clarifications.
3. Applies text-heuristic tag inference (BUFF / NERF / REWORK / MISC / QoL / NEW / DEL) + `l=True` for cost / BAT / cooldown / manacost / cast-point keywords + canonical-phrase tags.
4. Emits Python lines like `W(li("Mana cost reduced from 100 to 80", b(100, 80, l=True)))` and writes `_generated_p_<version>_v2.py`.

The autodetector is right ~80% of the time. Tag classification, `l=True` placement, and per-level formula extraction need human review before saving as `content/p<version>.py`.

## How CSS / JS reach the HTML

`src/css/*.css` (glued into `dist/styles.css` in the order of `patch/css_bundle.py` CSS_PARTS: that order is the cascade) and `src/js/*.js` (glued in the order of `patch/js_bundle.py` JS_PARTS into `dist/src/scripts-<kind>.js`, one file per kind of page: JS_PAGES says which parts beyond the common ones it gets, PART_MARKERS what in a page's HTML asks for a part, `tests/test_js_pages.py` checks every built page) are **hand-edited source files**. They are **linked, not embedded**: patch pages reference
`../styles.css?v=…` / `../src/scripts-<kind>.js?v=…`, and root pages (`index.html`,
`calendar.html`, `units_stats.html`, …) reference them relative to root.
`patch/page.py` reads them from disk and stamps a cache-busting `?v=` asset
version — editing happens in one place, no copy is embedded.

## Stats DB

`data/stats/<version>/` holds the relevant subset of `npc_heroes.txt` and `items.txt` parsed into JSON. Coverage is from 7.33 onward (source: muk-as/DOTA2_CLIENT). Pre-7.33 patches fall back to text-tag rendering without a numeric badge.

Key fields:

- `heroes.json`: `ArmorPhysical`, `AttackDamageMin`/`Max`, `AttackRate`, `MovementSpeed`, `AttackRange`, `AttributeBaseStrength`/`Agility`/`Intelligence`, `Attribute*Gain`, `StatusHealth`/`Mana`/`HealthRegen`/`ManaRegen`.
- `items.json`: `ItemCost`, `ItemCooldown`, `AbilityManaCost`, `ItemRequirements`, `ItemRecipe`, `ItemResult`.
- `abilities.json`: neutral creep abilities only (hero abilities live elsewhere).

`bstat_h(hero, field, before_patch, delta)` resolves a base-stat change against the named patch's snapshot and renders the actual `+N%` badge instead of a generic BUFF / NERF tag.

## Где код генератора (`tools/patchgen`, с 2026-11-04)

Запуск и импорт прежние: `python tools/generate_patch_code_v2.py <версия>`, `import tools.generate_patch_code_v2 as g`. Сам код лежит в частях, части импортируют друг друга в одну сторону (`tests/test_patchgen_split.py`).

| Часть | Что в ней |
|:---|:---|
| `common`, `data` | Корень проекта, строки Valve и списки игры |
| `tags` | Какой тег у заметки: канонические фразы, `TAG_OVERRIDES`, ошибки Valve |
| `rows`, `notes` | Одна заметка как строка `W(li(...))`, список заметок: складывание, группировка, порядок |
| `general`, `entities` | General Updates, герой, предмет, нейтральный крип |
| `lines` | Общее для проходов: шаблоны блоков, боссы, мелкие помощники |
| `post_stats`, `post_cards`, `post_facets`, `post_general`, `post_items`, `post_late`, `post_innates`, `post_notes`, `post_tables`, `post_hero`, `post_shared` | Проходы по готовым строкам (`_postprocess_*`); `post_facets` — удалённые грани и способности (вынесено из `post_cards` 2026-11-06), `post_hero` — General героя, `post_shared` — одна строка нескольких способностей |
| `normalize` | Datafeed и нормализованный JSON |
| `pipeline` | `generate(version)`: порядок всех шагов |
| `facets_auto`, `cli` | Новые грани в `patch/badges.py`, командная строка |

Новый проход: добавить в подходящую часть `post_*` и вызвать в `pipeline.generate`. Часть не должна импортировать `pipeline` или более позднюю часть: тест покажет круг.
