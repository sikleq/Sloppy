"""Hero Changes / Item Changes — every change of one hero or item across all annotated patches.

Single source of truth: the ALREADY RENDERED patch pages (dist/patches/<ver>.html). Each entity
block is lifted verbatim (badges, formula tables, note boxes, icons, Aghanim markers, facets), so a
change looks exactly as it does on its patch page and nothing is re-derived.

Output:
  dist/heroes/<slug>.html, dist/items/<slug>.html   one page per entity, newest patch first
  dist/hero_changes.html, dist/item_changes.html    searchable index grids (Materials > Heroes / Items)
Patch pages link their entity headers here (patch/elements.py: _entity_link).

Run AFTER the patch step:  python build_site.py patch echg
"""
from __future__ import annotations

import html as _html
import json as _json
import re as _re
import sys as _sys
from pathlib import Path
from urllib.parse import quote as _quote

_HERE = Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_HERE))
_sys.path.insert(0, str(_HERE / "builders"))

import patch.site_common as _site          # noqa: E402
from patch.html_util import strip_tags      # noqa: E402
from patch.meta import PATCHES, RELEASE_HISTORY        # noqa: E402
from patch.atomic_write import atomic_write_text  # noqa: E402

DIST = _HERE / "dist"
KINDS = {"hero": ("heroes", "Hero Changes", "hero_changes", "heroes"),
         "item": ("items", "Item Changes", "item_changes", "items"),
         # enchantments live with the items (file enchantment-<slug>.html, same index page)
         "enchant": ("items", "Item Changes", "item_changes", "items"),
         # neutral creeps / summoned units get their own pages + Unit Changes index
         "unit": ("units", "Unit Changes", "unit_changes", "units"),
         # a creep-hero (Spirit Bear) is hero-side — merges into the Hero Changes index
         "creep-hero": ("heroes", "Hero Changes", "hero_changes", "heroes"),
         # buildings / map objectives — a static reference catalogue, no change pages
         "structure": ("structures", "Structures", "structures", "structures")}


def _file_slug(e: dict) -> str:
    return ("enchantment-" if e["kind"] == "enchant" else "") + e["slug"]
_BLOCK_OPEN_RE = _re.compile(r'<div class="entity-block[^"]*"[^>]*>')
_HEADER_RE = _re.compile(r'<div class="entity (?:hero|item|unit)-entity"[^>]*\bid="dyn-(creep-hero|hero|item|enchant|unit)-([a-z0-9-]+)"[^>]*>')
_esc = lambda s: _html.escape(str(s), quote=True)


from patch.html_util import div_end as _balanced_div      # noqa: E402  (the </div> closing the <div at `start`)


def _blocks(page: str):
    """Yield (kind, slug, name, icon_src, body_html) for every hero/item block of a patch page."""
    for m in _BLOCK_OPEN_RE.finditer(page):
        end = _balanced_div(page, m.start())
        block = page[m.start():end]
        h = _HEADER_RE.search(block)
        if not h:
            continue
        h_end = _balanced_div(block, h.start())
        header = block[h.start():h_end]
        name = _re.search(r'<div class="entity-name">(.*?)</div>', header, _re.S)
        icon = _re.search(r'<img[^>]*\bsrc="([^"]+)"', header)
        label = _re.search(r'<span class="entity-(?:new|changed)-type">.*?</span>', header, _re.S)
        # the price on a new item's icon: the item's page has the icon once, so the price goes with the patch's label
        price = _re.search(r'<span class="item-icon-cost"[^>]*>.*?</span>', header, _re.S)
        price_html = price.group(0) if price else ""
        body = block[:h.start()] + (f'<div class="ec-entity-note">{label.group(0)}{price_html}</div>' if label else "") + block[h_end:]
        # the header may carry labels ("Returning Tier 4 Artifact", "NEW", "Recipe changed") —
        # the icon's alt text is the clean display name
        alt = _re.search(r'<img[^>]*\balt="([^"]+)"', header)
        clean_name = _html.unescape(alt.group(1)) if alt else (
            strip_tags(name.group(1)).strip() if name else h.group(2))
        yield h.group(1), h.group(2), clean_name, (icon.group(1) if icon else ""), body


def _collect():
    dates = {r["version"]: r["date"] for r in RELEASE_HISTORY}
    # only the patch pages this build produces (content/p*.py) — a stale file left in
    # dist/patches/ from an old build (e.g. 7.31) must not add entities to the indexes
    built = {p["version"] for p in PATCHES}
    order = [r["version"] for r in RELEASE_HISTORY if r["version"] in built]   # newest first
    ents: dict[tuple, dict] = {}
    also: dict[tuple, list] = {}          # rows other entities' blocks / General Updates link here (data-also)
    for ver in order:
        f = DIST / "patches" / f"{ver}.html"
        if not f.exists():
            continue
        page = f.read_text(encoding="utf-8")
        last_hero = None
        for kind, slug, name, icon, body in _blocks(page):
            e = ents.setdefault((kind, slug), {"kind": kind, "slug": slug, "name": name, "icon": icon, "patches": []})
            if e["patches"] and e["patches"][-1]["version"] == ver:      # same entity twice on one page
                e["patches"][-1]["body"] += body
            else:
                e["patches"].append({"version": ver, "date": dates.get(ver, ""), "body": body})
            if kind == "hero":
                last_hero = e
            elif kind == "creep-hero" and last_hero is not None:
                # the patch page folds a creep-hero (Spirit Bear) into its hero's section; the hero page does too —
                # 7.41d changed only the Bear, and Lone Druid's page showed an empty "Patch 7.41d" (audit 2026-10-05)
                last_hero["patches"][-1]["body"] += (
                    f'<div class="ec-sub-entity"><img src="{_esc(icon)}" alt="" loading="lazy">{_esc(name)}</div>'
                    + body)
            else:
                last_hero = None
        for keys, section, row in _also_rows(page):
            for key in keys:
                kind, _, slug = key.partition("|")
                also.setdefault((kind, slug), []).append((ver, section, row))
    _add_also_rows(ents, also, dates, order)
    return ents


_LI_TAG_RE = _re.compile(r"<(/?)li\b[^>]*>")        # not _LI_RE: that name is taken further down
_ALSO_RE = _re.compile(r'<li\b[^>]*\bdata-also="([^"]+)"[^>]*>')
# the first header also holds the patch's date plate (patch/page.py patch_info_html): only the title counts
_SECTION_RE = _re.compile(r'<h2 class="section[^"]*"[^>]*>(.*?)(?:<span class="sec-pinfo">.*?)?</h2>', _re.S)


def _also_rows(page: str):
    """Yield (entity keys, section title, row html) for every row the patch page links to other entities
    (li(also_dyn=...) -> data-also: the 7.41 lane creep rows of General Updates, a neutral's spell under
    Invulnerability Targeting)."""
    for m in _ALSO_RE.finditer(page):
        depth, end = 0, len(page)
        for t in _LI_TAG_RE.finditer(page, m.start()):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                end = t.end()
                break
        heads = _SECTION_RE.findall(page, 0, m.start())
        section = strip_tags(heads[-1]).strip() if heads else ""
        yield m.group(1).split(), section, page[m.start():end]


def _add_also_rows(ents: dict, also: dict, dates: dict, order: list) -> None:
    """Put the linked rows on their entities' pages, under the row's patch (owner 2026-10-06: "Flagbearer Creep
    Experience Bounty increased from 57 to 60" sat in General Updates, the Flagbearer card had no page). A lane
    creep gets its entity here; any other key must already have a page (else the row only feeds its squares)."""
    lane = {_unit_slug(basename): (basename, name) for basename, name in _LANE_UNITS}
    rank = {v: i for i, v in enumerate(order)}
    for (kind, slug), rows in also.items():
        e = ents.get((kind, slug))
        if e is None and kind == "unit" and slug in lane:
            basename, name = lane[slug]
            e = ents[(kind, slug)] = {"kind": kind, "slug": slug, "name": name,
                                      "icon": f"../icons/units/{basename}.png", "patches": []}
        if e is None:
            continue
        by_ver = {p["version"]: p for p in e["patches"]}
        groups: dict[tuple, list] = {}                         # (patch, section) -> rows, in page order
        for ver, section, row in rows:
            p = by_ver.get(ver)
            if p is not None and row in p["body"]:            # already in the entity's own block
                continue
            groups.setdefault((ver, section or "General Updates"), []).append(row)
        for (ver, section), sec_rows in groups.items():
            p = by_ver.get(ver)
            if p is None:
                p = by_ver[ver] = {"version": ver, "date": dates.get(ver, ""), "body": ""}
                e["patches"].append(p)
            p["body"] += (f'<div class="entity-block ec-also"><h4 class="subgroup">{_esc(section)}</h4>'
                          f'<ul class="changes">{"".join(sec_rows)}</ul></div>')
        e["patches"].sort(key=lambda p: rank.get(p["version"], len(rank)))


def _head(title: str, asset: str, prefix: str, body_cls: str) -> str:
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            f'<title>s/kle - {_esc(title)}</title>\n' + _site.head_common(prefix=prefix) +
            f'<link rel="stylesheet" href="{prefix}styles.css?v={asset}">\n</head>\n<body class="{body_cls}"')


def _rail(scopes: str, abilities: str) -> str:
    """The filters as the patch pages' framed card at the right edge (owner 2026-11-24: "сделай теги, как на странице
    патчей"): tags in two columns, then the sections with a square box each (Shard / Scepter too, without the word
    Aghanim), then the abilities as a grid of their icons, the removed ones under their own line."""
    from patch.page import FILTER_TAGS
    tags = "".join(f'<button class="badge {cls} filter-btn" data-filter="{key}" type="button">'
                   f'<span class="fp-word">{word}</span></button>' for key, cls, word in FILTER_TAGS)
    return ('<div class="filter-pop ec-rail" id="filter-pop"><div class="filter-rail ec-filters">'
            f'<div class="legend-tags">{tags}</div><div class="legend-categories">{scopes}</div>{abilities}</div></div>\n')


def _scope_btn(key: str, label: str) -> str:
    return (f'<button type="button" class="cat-filter-btn ec-scope-btn" data-ec-scope="{key}">'
            f'<span class="fp-word">{label}</span></button>')


_SUBGROUP_RE = _re.compile(r'<h4 class="subgroup(?: subgroup-named)?">([^<]+)</h4>')
_SCOPE_ORDER = ["general", "abilities", "talents", "facets", "other"]
_SCOPE_LABEL = {"general": "General", "abilities": "Abilities", "talents": "Talents",
                "facets": "Facets", "other": "Other"}


_INNATE_TITLE_RE = _re.compile(r'<div class="ability-block[^"]*is-innate[^"]*">'
                               r'(?:(?!<div class="ability-block).)*?<h4 class="ability-title">(.*?)</h4>', _re.S)
_AB_ICON_RE = _re.compile(r'<div class="ability-icon-wrap[^"]*"><img[^>]*?src="([^"]+)"[^>]*></div>'
                         r'<h4 class="ability-title">([^<]+)</h4>')


def _scope_key(title: str) -> str:
    k = title.strip().lower()
    return k if k in ("general", "abilities", "talents", "facets") else "other"


_DIV_RE = _re.compile(r"<div\b|</div>")


def _top_blocks(body: str) -> list[str]:
    """The body cut after each top-level <div>…</div>: a hero's patch may hold two blocks (Lone Druid and his Spirit
    Bear). Text between blocks goes with the next one."""
    out, start, depth = [], 0, 0
    for m in _DIV_RE.finditer(body):
        depth += 1 if m.group(0) != "</div>" else -1
        if depth == 0:
            out.append(body[start:m.end()])
            start = m.end()
    if body[start:]:
        out.append(body[start:])
    return out


def _wrap_scopes(body: str):
    """_wrap_block for every top-level block of a patch's body: one wrapper across two blocks left the second nested in
    the first and cut off, and no filter could hide it (audit 2026-12-27)."""
    parts = [_wrap_block(b) for b in _top_blocks(body)] or [_wrap_block(body)]
    return ("".join(p[0] for p in parts), *([x for p in parts for x in p[i]] for i in (1, 2, 3)))


def _wrap_block(body: str):
    """Wrap every subgroup of a hero block (GENERAL / Abilities / Talents / Facets / …) in
    <div class="ec-scope" data-scope="…"> so the page can filter by it.
    Returns (html, scopes, ability_titles, facet_titles). Facet titles are kept
    apart so a facet never becomes an ability chip (the FACETS scope filters them)."""
    ms = list(_SUBGROUP_RE.finditer(body))
    if not ms:
        return body, [], _titles(body), []
    tail = body.rfind("</div>")                       # the entity-block's own closing tag
    out, scopes, titles, facet_titles = [body[:ms[0].start()]], [], [], []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else tail
        key = _scope_key(m.group(1))
        scopes.append(key)
        seg = body[m.start():end]
        if key == "facets":
            facet_titles += _titles(seg)              # not ability chips
        else:
            titles += _titles(seg)
        out.append(f'<div class="ec-scope" data-scope="{key}">{seg}</div>')
    out.append(body[tail:])
    return "".join(out), scopes, titles, facet_titles


_AB_BLOCK_RE = _re.compile(r'<div class="ability-block([^"]*)">(?:(?!<div class="ability-block).)*?'
                           r'<h4 class="ability-title">(.*?)</h4>', _re.S)


def _titles(html: str) -> list[str]:
    """Ability names of the NON-innate ability blocks (innates have their own Show filter).
    A renamed block "Old→New" counts as "New"."""
    out = []
    for m in _AB_BLOCK_RE.finditer(html):
        cls, t = m.group(1), m.group(2)
        t = strip_tags(t).strip().split("→")[-1].strip()
        if "is-innate" in cls and t not in _active_innates():
            continue
        slug = _re.search(r'data-slug="([a-z_0-9]+)"', m.group(0))
        if t:
            _TITLE_SLUG.setdefault(t, slug.group(1) if slug else "")
            out.append(t)
    return out


_TITLE_SLUG: dict[str, str] = {}      # ability display name -> engine slug seen on the pages
_ACTIVE_INNATES: set = set()


def _active_innates() -> set:
    """Innates that sit in an ability slot and are cast (Invoke, Stone Remnant, Summon Spirit Bear, Blur):
    they get an ability chip like any other spell (owner 2026-09-26: "Invoke is missing"); passive
    innates stay under the INNATE filter only."""
    if not _ACTIVE_INNATES:
        from patch.meta import latest_stats_version
        slim = _json.loads((_HERE / "data" / "abilities_slim.json").read_text(encoding="utf-8"))
        for f in (_HERE / "data" / "stats" / latest_stats_version() / "heroes").glob("npc_dota_hero_*.txt"):
            txt = _code(f.read_text(encoding="utf-8", errors="replace"))
            for slug in _re.findall(r'"Ability\d+"\s+"([a-z_0-9]+)"', txt):
                if not (slim.get(slug) or {}).get("is_innate"):
                    continue
                blk = _re.search(rf'(?ms)^			"{slug}"\s*$(.*?)^			\}}', txt)
                beh = _re.search(r'"AbilityBehavior"\s+"([^"]+)"', blk.group(1) if blk else "")
                if beh and "PASSIVE" not in beh.group(1):
                    _ACTIVE_INNATES.add(slim[slug]["dname"])
        _ACTIVE_INNATES.add("")                      # computed (even if empty)
    return _ACTIVE_INNATES


_KIT_CACHE: dict[str, list[str]] = {}
_KIT_FACET: dict[str, set] = {}      # npc -> display names of abilities granted by a facet
_KIT_BASIC: dict[str, set] = {}      # npc -> display names of the current NON-Aghanim abilities
_KIT_DEAD: dict[str, list] = {}       # npc -> display names of abilities left in the KV but no longer the hero's
_KIT_EXTRA: dict[str, tuple] = {}      # npc -> (current innate names, slugs defined in the KV, all known slugs)


def _hero_kit(npc: str) -> list[str]:
    """Display names of the hero's CURRENT non-innate abilities in in-game order: basic abilities
    by slot, the ultimate(s), then abilities granted by Aghanim's Scepter / Shard. Every ability
    DEFINED in the hero's KV file counts as current even when it has no slot (granted ones often
    do not), so Aghanim abilities never land in the "old" group. Source: latest KV + abilities_slim."""
    if npc in _KIT_CACHE:
        return _KIT_CACHE[npc]
    from patch.meta import latest_stats_version
    kv = _HERE / "data" / "stats" / latest_stats_version() / "heroes" / f"npc_dota_hero_{npc}.txt"
    slim = _json.loads((_HERE / "data" / "abilities_slim.json").read_text(encoding="utf-8"))
    basics, ults, aghs, seen = [], [], [], set()
    slotted, defs, txt = [], {}, ""                 # a hero with no KV file has no kit (was an UnboundLocalError)
    if kv.exists():
        txt = kv.read_text(encoding="utf-8", errors="replace")
        defs = {}                                   # slug -> its KV block text
        parts = _re.split(r'(?m)^\t\t\t"([a-z_0-9]+)"\s*$', txt)
        for i in range(1, len(parts) - 1, 2):
            defs[parts[i]] = parts[i + 1]
        # the hero's own slots only (two tabs deep): the nested AbilityDraftAbilities list put Invoker's
        # Deafening Blast third (owner 2026-09-26)
        slotted = [a for _, a in sorted(((int(n), a) for n, a in
                                         _re.findall(r'(?m)^\t\t"Ability(\d+)"\s+"([a-z_0-9]+)"', txt)),
                                        key=lambda x: x[0])]
        for slug in slotted + [d for d in defs if d not in slotted]:
            info = slim.get(slug) or {}
            name = info.get("dname")
            if (not name or slug in seen or slug.startswith("special_bonus") or "hidden" in slug
                    or slug.endswith("_empty") or (info.get("is_innate") and name not in _active_innates())):
                continue
            seen.add(slug)
            granted = bool(_re.search(r'"IsGrantedBy(?:Scepter|Shard)"\s+"1"', defs.get(slug, "")))
            # slot order: an ultimate stays where its slot is (Invoke = slot 6, before the invoked spells in
            # 7-16; owner 2026-09-26); only Scepter / Shard grants go to the end
            (aghs if granted else basics).append(name)
    _KIT_BASIC[npc] = set(basics)
    innates = [(slim.get(d) or {}).get("dname") for d in (slotted + list(defs)) if (slim.get(d) or {}).get("is_innate")]
    live = _live_abilities(txt, defs, slotted) if kv.exists() else set()
    live |= {d for d in _granted_in_code().get(npc, []) if d in defs}
    _KIT_CACHE[npc] = [n for n in basics + ults + aghs if n in {(slim.get(d) or {}).get("dname") for d in live}]
    _KIT_EXTRA[npc] = ([n for n in dict.fromkeys(innates) if n], live, set(slim))
    # abilities whose block is still in the KV but which the hero no longer has (Tar Bomb)
    _KIT_DEAD[npc] = [n for n in dict.fromkeys((slim.get(d) or {}).get("dname") for d in defs
                                               if d not in live and not d.startswith("special_bonus")
                                               and not (slim.get(d) or {}).get("is_innate")) if n]
    # abilities a facet grants (removed facets too): no chip of their own, the FACETS filter covers them
    # (owner 2026-09-26: Nature's Profit, Duelist, Time Zone, Spectral Blade)
    fac = _re.search(r'(?ms)^\t\t"Facets"\s*\{(.*?)^\t\t\}', _code(txt)) if kv.exists() else None
    _KIT_FACET[npc] = {(slim.get(a) or {}).get("dname") for a in
                       _re.findall(r'"AbilityName"\s+"([a-z_0-9]+)"', fac.group(1) if fac else "")} - {None}
    return _KIT_CACHE[npc]


_UNITS_CODE: list = []
EMPTY_ABILITY_ICON = "../icons/_t/abilities/doom_bringer_empty1.webp"
_SLIM: dict = {}


def _ability_slug(npc: str, title: str):
    """Engine slug of an ability by its display name: the page map, else the hero's own prefix in
    abilities_slim, else a name only one ability has (Nature's Profit -> furion_natures_profit)."""
    if not _SLIM:
        _SLIM.update(_json.loads((_HERE / "data" / "abilities_slim.json").read_text(encoding="utf-8")))
    if _TITLE_SLUG.get(title):
        return _TITLE_SLUG[title]
    named = [k for k, v in _SLIM.items() if (v or {}).get("dname") == title]
    return next((k for k in named if k.startswith(npc + "_")), None) or (named[0] if len(named) == 1 else None)


def _ability_icon(npc: str, title: str) -> str:
    """Icon of an ability that has no block of its own on the page (Summon Raptors changed only through
    talents): its engine slug from the page map or from abilities_slim, then the local thumbnail."""
    if not _SLIM:
        _SLIM.update(_json.loads((_HERE / "data" / "abilities_slim.json").read_text(encoding="utf-8")))
    named = [k for k, v in _SLIM.items() if (v or {}).get("dname") == title]
    # the hero's own prefix first; else a name only one ability has (Wraith King = skeleton_king_*)
    for slug in (_TITLE_SLUG.get(title), next((k for k in named if k.startswith(npc + "_")), None),
                 named[0] if len(named) == 1 else None):
        if slug and (_HERE / "icons" / "_t" / "abilities" / f"{slug}.webp").exists():
            return f"../icons/_t/abilities/{slug}.webp"
    # no icon of its own (Nature's Profit: an ability a facet opened, hidden inside the hero): the game's
    # own empty ability slot, as on Doom before he eats a creep (owner 2026-09-26)
    return EMPTY_ABILITY_ICON


def _code(text: str) -> str:
    return "\n".join(line.split("//")[0] for line in text.split("\n"))


_DEPRECATED_RE = _re.compile(r'"Deprecated"\s+"(?:true|1)"', _re.I)


def _drop_deprecated(code: str) -> str:
    """The KV text without blocks marked "Deprecated" "true" at their own level (a removed facet still
    names its ability: Nature's Prophet 7.41f, facet furion_natures_profit -> Nature's Profit is old)."""
    lines, out, i = code.split("\n"), [], 0
    while i < len(lines):
        if not (lines[i].strip().startswith('"') and i + 1 < len(lines) and lines[i + 1].strip() == "{"):
            out.append(lines[i])
            i += 1
            continue
        depth, j = 0, i + 1
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if depth <= 0:
                break
            j += 1
        own, d = [], 0                        # lines at the block's OWN level (not nested blocks)
        for ln in lines[i + 2:j]:
            if d == 0:
                own.append(ln)
            d += ln.count("{") - ln.count("}")
        if not any(_DEPRECATED_RE.search(ln) for ln in own):
            out += lines[i:i + 2] + [_drop_deprecated("\n".join(lines[i + 2:j]))] + lines[j:j + 1]
        i = j + 1
    return "\n".join(out)


def _granted_in_code() -> dict:
    """Hero -> abilities the game gives from its code (Chen's Zealot gets Martyrdom): data/rules/abilities_granted_in_code.json."""
    p = _HERE / "data" / "rules" / "abilities_granted_in_code.json"
    return {k: v for k, v in _json.loads(p.read_text(encoding="utf-8")).items() if not k.startswith("_")}


def _live_abilities(txt: str, defs: dict, slotted: list) -> set:
    """Abilities the hero really has now (owner 2026-09-26: Anti-Mage's Counterspell Ally was shown as
    current). A block that is merely left in the hero's KV file is not enough: it must sit in a slot,
    be granted by Aghanim's Scepter / Shard, or be named by another ability or by a unit (Spirit Bear,
    Brewmaster spirits) OUTSIDE comments. Counterspell Ally 7.41f: "IsGrantedByShard" and its facet line
    are both commented out -> old."""
    from patch.meta import latest_stats_version
    if not _UNITS_CODE:
        u = _HERE / "data" / "stats" / latest_stats_version() / "npc_units.txt"
        _UNITS_CODE.append(_code(u.read_text(encoding="utf-8", errors="replace")) if u.exists() else "")
    code, units = _drop_deprecated(_code(txt)), _UNITS_CODE[0]
    live = set(slotted)
    for d, blk in defs.items():
        if d in live:
            continue
        if (_re.search(r'"IsGrantedBy(?:Scepter|Shard)"\s+"1"', _code(blk))
                or len(_re.findall(rf'"{d}"', code)) > 1 or f'"{d}"' in units):
            live.add(d)
    return live


_TALENT_BLOCK_RE = _re.compile(r'<div class="ability-block talents-block">')
_INNATE_BLOCK_RE = _re.compile(r'<div class="ability-block[^"]*\bis-innate\b[^"]*">')
_LI_RE = _re.compile(r'<li\b([^>]*)>(.*?)</li>', _re.S)
_TALENT_MARK_RE = _re.compile(r'Level\s+\d+\s+Talent', _re.I)


def _load_talent_aliases() -> dict:
    """slug -> {keyword: 'Ability Chip Name'} for talents that reference an
    ability by a summoned unit / effect name (Eidolon -> Demonic Summoning)."""
    p = Path(__file__).resolve().parent.parent / "data" / "talent_ability_aliases.json"
    try:
        with open(p, encoding="utf-8") as f:
            d = _json.load(f)
        return {k: v for k, v in d.items() if not k.startswith("_")}
    except FileNotFoundError:
        return {}


_TALENT_ALIASES = _load_talent_aliases()


def _tag_talent_rows(body: str, names: list[str], hero_slug: str | None = None) -> str:
    """Mark every talent row that names one of the hero's abilities with
    data-ec-ab="Name|Name" so the ability chips can pull it in: clicking Decrepify then
    shows the talents that upgrade Decrepify next to the direct changes. Longest name wins
    when one ability name contains another (e.g. "Nether Ward" vs "Ward").

    Three ways a talent gets linked to an ability:
      1. the ability's display name appears in the text (plural tolerated: a
         "Plague Wards" talent answers the "Plague Ward" chip);
      2. an alias keyword appears — a summoned unit / effect whose name differs
         from the ability (Eidolon -> Demonic Summoning), from
         data/talent_ability_aliases.json, applied only when that ability is a
         real chip on this hero;
      3. the talent lives OUTSIDE the talents block (folded into a facet/ability
         block) — a second pass catches any "Level N Talent" row anywhere."""
    names_set = set(names)
    pats = sorted(names, key=len, reverse=True)
    # plural-tolerant word match: "Plague Ward" also matches "Plague Wards"
    rx = [(n, _re.compile(r"(?<![A-Za-z'])" + _re.escape(n) + r"(?:s|es)?(?![A-Za-z'])", _re.I))
          for n in pats]
    arx = []
    for kw, canon in (_TALENT_ALIASES.get(hero_slug or "", {}) or {}).items():
        if canon in names_set:
            arx.append((canon, _re.compile(r"(?<![A-Za-z'])" + _re.escape(kw) + r"(?:s|es)?(?![A-Za-z'])", _re.I)))
    if not rx and not arx:
        return body

    def tag_li(m, require_talent=False):
        attrs, inner = m.group(1), m.group(2)
        if "data-ec-ab=" in attrs:
            return m.group(0)
        text = _re.sub(r"<[^>]+>", " ", inner)
        if require_talent and not _TALENT_MARK_RE.search(text):
            return m.group(0)
        hits, covered = [], []
        for n, r in rx:
            for h in r.finditer(text):
                if not any(a <= h.start() and h.end() <= b for a, b in covered):
                    covered.append((h.start(), h.end()))
                    if n not in hits:
                        hits.append(n)
        for canon, r in arx:
            if canon not in hits and r.search(text):
                hits.append(canon)
        if not hits:
            return m.group(0)
        return f'<li{attrs} data-ec-ab="{_esc("|".join(hits))}">{inner}</li>'

    # pass 1: everything inside a talents block (original coverage)
    out, pos = [], 0
    for m in _TALENT_BLOCK_RE.finditer(body):
        if m.start() < pos:
            continue
        end = _balanced_div(body, m.start())
        out.append(body[pos:m.start()])
        out.append(_LI_RE.sub(tag_li, body[m.start():end]))
        pos = end
    out.append(body[pos:])
    body = "".join(out)
    # pass 2: talent rows folded into a facet/ability block (a "Level N Talent"
    # <li> that pass 1 never saw). Only rows that look like a talent are touched.
    body = _LI_RE.sub(lambda mm: tag_li(mm, require_talent=True), body)
    # pass 3: rows of an INNATE block that name another ability ("Leveling up Ball Lightning no longer
    # grants 3 Galvanized charges", Storm Spirit 7.40): the Ball Lightning chip shows that row too
    # (owner 2026-09-26)
    out, pos = [], 0
    for m in _INNATE_BLOCK_RE.finditer(body):
        if m.start() < pos:
            continue
        end = _balanced_div(body, m.start())
        out.append(body[pos:m.start()])
        out.append(_LI_RE.sub(tag_li, body[m.start():end]))
        pos = end
    out.append(body[pos:])
    return "".join(out)


# owner 2026-11-24 (variant A, layout 1): the strength curve - a running sum of the patches' weights - under the name in
# the header. Hidden below 3 changed patches (one or two points say nothing). Drawn by src/js/entity-curve.js.
CURVE_MIN_PATCHES = 3


def _curve_box(rec: dict, dyn: dict) -> str:
    mine = rec.get("patches", {})
    order = [p["version"] for p in reversed(dyn.get("patches", [])) if p["version"] in mine]
    if len(order) < CURVE_MIN_PATCHES:
        return ""
    pts = [[v, round(float(mine[v].get("w", 0) or 0), 3)] for v in order]
    return f'<div class="ec-curve" data-curve="{_esc(_json.dumps(pts, separators=(",", ":")))}"></div>'


def _entity_page(e: dict, asset: str, latest: str, dyn: dict) -> str:
    folder, label, key, _ = KINDS[e["kind"]]
    nav = _site.render_top_nav("materials", f"../patches/{latest}.html", patch_context=True, subtabs_active=key)
    rec = dyn.get("entities", {}).get(f'{e["kind"]}|{e["slug"]}', {})
    eid = f'dyn-{e["kind"]}-{e["slug"]}'
    icon_cls = "item-icon" if e["kind"] in ("item", "enchant") else "hero-icon"
    ent_cls = "hero" if e["kind"] == "hero" else ("item" if e["kind"] in ("item", "enchant") else "unit")
    seen = []
    for p in e["patches"]:
        body, sc, tt, _ = _wrap_scopes(p["body"])
        p["_body"] = body
        p["_titles"] = tt
        seen += [s for s in sc if s not in seen]
    scopes_html = ""
    if len(seen) > 1:
        has_innate = any('class="ability-block is-innate' in p["_body"] or "is-innate" in p["_body"] for p in e["patches"])
        scopes_html = ("".join(_scope_btn(s, _SCOPE_LABEL[s]) for s in _SCOPE_ORDER if s in seen)
                       + (_scope_btn("innate", "Innate") if has_innate else "")
                       + "".join(_scope_btn(k, k.title()) for k in ("shard", "scepter")
                                 if any(f"aghanim-{k}" in p["_body"] for p in e["patches"])))
    # every ability that was ever changed (most often changed first) -> one-click filter
    ab_count: dict[str, int] = {}
    for p in e["patches"]:
        for t in set(p["_titles"]):
            ab_count[t] = ab_count.get(t, 0) + 1
    abilities_html = ""
    if ab_count:
        npc = _re.sub(r"^.*/|\.(?:png|webp)$", "", e["icon"]) if e["kind"] == "hero" else ""
        kit = _hero_kit(npc) if npc else []
        low = {}                                    # FIRST slot of a name: Elder Titan's Astral Spirit repeats
        for i, k in enumerate(kit):                 # Echo Stomp / Natural Order later in the kit (owner 2026-09-26)
            low.setdefault(k.lower(), i)
        current = sorted((t for t in ab_count if t.lower() in low), key=lambda t: low[t.lower()])
        rest = [t for t in ab_count if t.lower() not in low]
        innate_now, defined, known = _KIT_EXTRA.get(npc, ([], set(), set()))
        inn = {n.lower() for n in innate_now}
        # OLD = a real engine ability (known slug) that the hero's current KV no longer defines.
        # Anything else stays current: a former ability that is the innate now (Inner Beast,
        # Necromastery), unit / synthetic sub-blocks (Brewlings, Drunken Brawler stances).
        old = sorted(t for t in rest if t.lower() not in inn
                     and (_ability_slug(npc, t) or "") in known and _ability_slug(npc, t) not in defined)
        current += sorted(t for t in rest if t not in old)
        if not kit:                                    # items: no kit, keep everything visible
            current, old = sorted(ab_count), []
        # talents that upgrade an ability answer to its chip; a current ability changed ONLY through
        # talents (Nether Blast for Pugna) gets a chip too, sorted into the kit order
        for p in e["patches"]:
            p["_body"] = _tag_talent_rows(p["_body"], list(dict.fromkeys(current + old + kit + _KIT_DEAD.get(npc, []))),
                                          hero_slug=e["slug"])
        via_talent = {a for p in e["patches"] for m in _re.finditer(r'data-ec-ab="([^"]*)"', p["_body"])
                      for a in _html.unescape(m.group(1)).split("|")}
        extra = [k for k in kit if k in via_talent and k not in current and k not in old]
        # a former ability that only talents name (Tar Bomb) -> OLD chip
        old += [k for k in _KIT_DEAD.get(npc, []) if k in via_talent and k not in current and k not in old]
        # ...but a facet's ability (Nature's Profit, Time Zone) or a former innate (Duelist, Blinding Sun)
        # gets no chip at all: the FACETS / INNATE filters cover them (owner 2026-09-26)
        innate_titles = {part.strip() for p in e["patches"] for m in _INNATE_TITLE_RE.finditer(p["_body"])
                         for part in _html.unescape(_re.sub(r"<[^>]+>", "→", m.group(1))).split("→") if part.strip()}
        no_chip = (_KIT_FACET.get(npc, set()) - set(kit)) | (innate_titles - set(kit))
        # an ability Aghanim's Shard / Scepter grants (Crystal Clone, Cold Blooded) gets its own chip too — its
        # rows also answer the SHARD / SCEPTER filter (owner 2026-09-28: "Crystal Clone has no filter";
        # 2026-09-26 it had only the Shard / Scepter one)
        old = [k for k in old if k not in no_chip]
        current = [k for k in current if k not in no_chip]
        if extra:
            current = sorted(dict.fromkeys(current + extra), key=lambda t: low.get(t.lower(), 10_000))

        # Facets get no chips: the FACETS scope button already filters them, and a
        # facet mostly changes an existing ability (which has its own chip).
        # the chip is the ability's own icon (owner 2026-09-26: long names made the row too wide), same
        # height as the tag badges; a removed ability stays visible, greyed. The name is the tooltip.
        icons = {}
        for p in e["patches"]:
            for m in _AB_ICON_RE.finditer(p["_body"]):
                icons.setdefault(_html.unescape(m.group(2)).split("→")[-1].strip(), m.group(1))

        def chip(t, is_old=False):
            cls = "badge ec-ab-btn" + (" ec-ab-old" if is_old else "")
            src = icons.get(t) or _ability_icon(npc, t)
            if not src:
                return f'<button type="button" class="{cls}" data-ec-ability="{_esc(t)}">{_esc(t)}</button>'
            return (f'<button type="button" class="{cls} ec-ab-icon" data-ec-ability="{_esc(t)}" '
                    f'data-tooltip="{_esc(t)}{" (removed)" if is_old else ""}" aria-label="{_esc(t)}">'
                    f'<img src="{_esc(src)}" alt="" loading="lazy" decoding="async"></button>')
        # removed abilities after their own separator, on the right (owner 2026-09-26)
        abilities_html = ('<div class="ec-ab-grid">' + "".join(chip(t) for t in current) + '</div>'
                          + ('<div class="ec-ab-old-label">Removed</div><div class="ec-ab-grid">'
                             + "".join(chip(t, True) for t in old) + '</div>' if old else ""))
    _from_kind = {"hero": "hero", "item": "item", "enchant": "item"}.get(e["kind"], "unit")
    from_tok = f'{_from_kind}:{_file_slug(e)}'
    # tag-marks: the rows' tags as tiles, as on the patch pages (owner 2026-11-19, Melee Creep's page: "тут на
    # страницах юнитов старые теги нарисованы" — patch/page.py adds the class to the patch pages only)
    out = [_head(e["name"], asset, "../", "patch-page entity-page tag-marks"),
           f' data-dyn-prefix="../patches/" data-dyn-from="{from_tok}" data-ec-eid="{eid}">\n\n', nav,
           f'\n<a class="nav-back-arrow visible" href="../{key}.html" aria-label="All {label.lower()}" title="All {label.lower()}"></a>\n',
           (_rail(scopes_html, abilities_html) if e["patches"] else ""),
           '<div class="container">\n',
           '<section class="cat-panel ec-head-panel"><div class="entity-block ec-head">'
           f'<div class="entity {ent_cls}-entity" id="{eid}">'
           f'<div class="entity-icon {icon_cls}"><img src="{_esc(e["icon"])}" alt="{_esc(e["name"])}"></div>'
           f'{_name_block(e)}</div>{_curve_box(rec, dyn)}</div></section>\n']
    if not e["patches"]:
        # name the annotated patches: "since 7.08" read as "unchanged since 7.08", but 7.09-7.37 have no pages
        # (owner 2026-10-06, Kobold Foreman: Liquipedia lists 14 changes, the site's patches hold one)
        ranges = _annotated_ranges()
        where = f" ({_esc(ranges)})" if ranges else ""
        stats = (' Its values in every patch since 7.08: <a href="../units_stats.html">Unit Stats</a>.'
                 if e["kind"] == "unit" and _npc_of(e["icon"]).startswith("npc_dota_neutral_") else "")
        out.append('<section class="cat-panel ec-patch ec-nochange"><p class="ec-nochange-note">'
                   f'No changes to {_esc(e["name"])} in the patches this site annotates{where}.{stats}'
                   '</p></section>\n')
    for p in e["patches"]:
        bucket = rec.get("patches", {}).get(p["version"], {})
        score = ""
        if "w" in bucket or "v" in bucket:
            w = bucket.get("w", 0.0)
            cls = "pos" if w > 0 else ("neg" if w < 0 else "zero")
            score = (f'<span class="ec-score {cls}" title="weighted score: net (volume)">'
                     f'{"+" if w > 0 else ""}{w:.2f}<i> ({bucket.get("v", 0.0):.2f})</i></span>')
        body = _re.sub(r'href="(7\.\d+[a-z]?\.html)(?:\?[^"#]*)?', rf'href="../patches/\1?from={from_tok}', p["_body"])
        # the header label ("New Tier 1 Artifact", "Recipe changed") sits in the banner, styled as on the patch page
        note = _re.search(r'<div class="ec-entity-note">(.*?)</div>', body, _re.S)
        label = ""
        if note:
            body = body.replace(note.group(0), "", 1)
            label = f'<span class="ec-ver-label">{note.group(1)}</span>'
        # same panel + banner as a category section on the patch page; the banner IS the patch
        out.append(f'<section class="cat-panel ec-patch" id="p-{_esc(p["version"])}">'
                   f'<h2 class="section ec-ver"><a href="../patches/{_esc(p["version"])}.html?from={from_tok}#{eid}" '
                   f'title="Open {_esc(e["name"])} in patch {_esc(p["version"])}">Patch {_esc(p["version"])}</a>'
                   f'<span class="ec-date">{_esc(p["date"])}</span>{label}{score}</h2>\n{body}\n</section>\n')
    # no hover tips on the corner buttons, as on the patch pages (owner 2026-09-28)
    # the corner buttons in one framed panel as on the patch pages: top, filters (when there are any), weights
    from patch.page import FILTER_FAB, SEARCH_FAB, SEARCH_POP
    out.append('<div class="corner-dock"><button class="back-to-top at-top btt-wait" aria-label="Back to top" '
               'onclick="window.scrollTo({top:0, behavior:\'instant\'})"></button>'
               + (FILTER_FAB + SEARCH_FAB if e["patches"] else "")
               + '<button class="dyn-w-fab" id="dyn-weights-btn" type="button" aria-label="Weighted scores"></button></div>'
               + (SEARCH_POP if e["patches"] else "")
               + f'<script defer src="../src/scripts-entity.js?v={asset}"></script>\n</div></body></html>\n')
    return "".join(out)


# Hero pages: 10 small item slots, 5 a row (owner 2026-09-28; was 6) between the name and the patch-dynamics row. The picked items' own change blocks are
# pulled from items/<slug>.html into the matching patch sections (scripts.js).
_ITEM_SLOTS = 10


def _name_block(e: dict) -> str:
    if e["kind"] != "hero":
        return f'<div class="entity-name">{_esc(e["name"])}</div>'
    # class, not CSS `:has(+ .ec-islots)`: a sibling :has on every .entity-name made each
    # lazily inserted dynamics row re-match styles all over the patch pages (perf)
    name = f'<div class="entity-name ec-name-slots">{_esc(e["name"])}</div>'
    slots = "".join(
        f'<button type="button" class="ec-islot is-empty" data-ec-islot="{i}" '
        f'aria-label="Choose item {i + 1}"></button>'
        for i in range(_ITEM_SLOTS))
    # a sibling of the name, so it sits on the same line as the patch-dynamics row
    return name + f'<div class="ec-islots" data-ec-hero="{_esc(_file_slug(e))}">{slots}</div>'


def _unchanged_items(have: list[dict], dyn: dict) -> list[dict]:
    """Every item of the roster (Item Dynamics manifest) that no annotated patch changed yet —
    as a regular entity with no patch sections, so it gets its own page, a clickable card and
    a pickable slot on hero pages ("No changes yet" instead of a greyed, dead icon)."""
    got = {(e["kind"], e["slug"]) for e in have}
    out = []
    for i in (dyn or {}).get("items", []):
        kind, slug = i["key"].split("|", 1)
        slug = slug.replace("_", "-")
        if (kind, slug) in got or ("item" if kind == "enchant" else kind, slug) in got:
            continue
        out.append({"kind": kind, "slug": slug, "name": i["name"], "icon": f'../icons/items/{i["icon"]}.png',
                    "patches": [], "_nochange": True})
    return out


def _unit_slug_for(name: str) -> str:
    return _re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _unchanged_units(have: list[dict]) -> list[dict]:
    """Every neutral creep of the camp roster and every removed unit that no annotated patch changed — a page with
    "no changes" and a clickable card, as items have (owner 2026-10-06: "чтобы можно было нажать уже"). Slug from
    the display name ("hellbear-smasher"), like the units the patch pages name."""
    got_npc = {_npc_of(e["icon"]) for e in have}
    got_slug = {e["slug"] for e in have}
    names = _creep_display_names()
    out = []
    roster = [(npc, names.get(npc) or _re.sub(r"^npc_dota_neutral_", "", npc).replace("_", " ").title(), True)
              for npc in _unit_camp_map()]
    roster += [(basename, name, False) for basename, name, _bucket in _REMOVED_UNITS]
    for npc, name, current in roster:
        slug = _unit_slug_for(name)
        if npc in got_npc or slug in got_slug or npc in _UNIT_NOT_LISTED:
            continue
        out.append({"kind": "unit", "slug": slug, "name": name, "icon": f"../icons/units/{npc}.png",
                    "patches": [], "_nochange": True, "_current": current})
        got_slug.add(slug)
    return out


def _annotated_ranges() -> str:
    """The patches this site annotates, as ranges of the release history: "7.08, 7.38–7.41f"."""
    ann = set(_annotated())
    runs, cur = [], []
    for r in reversed(RELEASE_HISTORY):                 # oldest first
        if r["version"] in ann:
            cur.append(r["version"])
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return ", ".join(run[0] if len(run) == 1 else f"{run[0]}–{run[-1]}" for run in runs)


def _write_item_picker(items: list[dict], dyn: dict) -> None:
    """dist/items/picker.json — every item that has a Changes page, laid out exactly like
    item_changes.html (Basics | Upgrades | Neutral Items panels, titled categories) — the whole
    roster, an item without a Changes page flagged has_page=0 (shown greyed, not pickable):
    {"panels": [{"title", "one"?, "neutral"?, "groups": [{"title", "extra"?,
                 "items": [[slug, name, icon, current, has_page], …]}]}]}"""
    by = {g: lst for g, _, lst in _item_groups(items, dyn)}

    def group(title, lst, extra=None):
        row = [[_file_slug(e), e["name"], e["icon"].replace("../", "", 1), 1 if e["_current"] else 0,
                0 if e.get("_nopage") else 1] for e in lst]
        return {"title": title, "items": row, **({"extra": extra} if extra else {})} if row else None

    panels = [{"title": name, "groups": [x for c in cats if (x := group(c, by.get(c, [])))]}
              for name, cats in _SHOP_PANELS]
    neutral = [group(f"Tier {t}", by.get(f"Neutral · Tier {t}", []), _TIER_TIME[t]) for t in range(1, 6)]
    neutral += [group("Removed neutrals", by.get("Neutral · Other", [])),
                group("Neutral Enchantments", by.get("Enchantments", []))]
    panels.append({"title": "Neutral Items", "one": True, "neutral": True, "groups": [x for x in neutral if x]})
    atomic_write_text((DIST / "items" / "picker.json"), _json.dumps({"panels": panels}, ensure_ascii=False, separators=(",", ":")))


_ANN = None


def _annotated():
    global _ANN
    if _ANN is None:
        _ANN = [r["version"] for r in RELEASE_HISTORY if (DIST / "patches" / f'{r["version"]}.html').exists()]
    return _ANN


_ATTR = [("DOTA_ATTRIBUTE_STRENGTH", "Strength", "icons/strength.webp"),
         ("DOTA_ATTRIBUTE_AGILITY", "Agility", "icons/agility.webp"),
         ("DOTA_ATTRIBUTE_INTELLECT", "Intelligence", "icons/intelligence.webp"),
         ("DOTA_ATTRIBUTE_ALL", "Universal", "icons/universal.webp")]


def _hero_groups(ents):
    """Heroes as in the in-game grid: Strength / Agility / Intelligence / Universal by the primary
    attribute in the LATEST stats snapshot, alphabetical inside a group."""
    from patch.meta import latest_stats_version
    hs = _json.loads((_HERE / "data" / "stats" / latest_stats_version() / "heroes.json").read_text(encoding="utf-8"))
    groups = {k: [] for k, _, _ in _ATTR}
    for e in ents:
        npc = _re.sub(r"^.*/|\.(?:png|webp)$", "", e["icon"])
        attr = (hs.get(f"npc_dota_hero_{npc}") or {}).get("AttributePrimary", "DOTA_ATTRIBUTE_ALL")
        groups.setdefault(attr, groups["DOTA_ATTRIBUTE_ALL"]).append(e)
    return [(label, icon, sorted(groups[k], key=lambda x: x["name"].lower())) for k, label, icon in _ATTR if groups[k]]


def _shop_order() -> dict[str, list[str]]:
    """The in-game shop order of every category, from the game's shops.txt (patch/shop_layout.py; owner 2026-11-23:
    the hand-kept list had drifted from the game)."""
    from patch.shop_layout import shop_order
    return shop_order()


def _item_groups(ents, dyn):
    """Items as in the shop: category order of Item Dynamics, item order of the Hero Lab picker;
    then neutral tiers and enchantments. Same roster flags as Item Dynamics: `class`
    (regular / neutral / enchant) and `current` (removed / cycled-out items sit behind
    "Show deleted")."""
    meta = {}
    for i in (dyn or {}).get("items", []):
        kind, slug = i["key"].split("|", 1)
        meta[(kind, slug.replace("_", "-"))] = i
    order = list((dyn or {}).get("item_categories", []))
    shop = _shop_order()
    # the full roster (Item Dynamics manifest): items without a Changes page yet are shown greyed
    have = {(e["kind"], e["slug"]) for e in ents}
    ents = list(ents)
    for (kind, slug), m in meta.items():
        if (kind, slug) in have or ("item" if kind == "enchant" else kind, slug) in have:
            continue
        ents.append({"kind": kind, "slug": slug, "name": m["name"], "icon": f'../icons/items/{m["icon"]}.png',
                     "patches": [], "_nopage": True})
    buckets: dict[str, list] = {}
    for e in ents:
        m = meta.get((e["kind"], e["slug"])) or meta.get(("item", e["slug"])) or {}
        e["_current"] = bool(m.get("current", True))
        cls = "enchant" if e["kind"] == "enchant" else (m.get("class") or "regular")
        e["_class"] = cls
        if cls == "neutral":
            t = m.get("tier")                          # manifest tier is the KV index: 0..4 = Tier 1..5
            g = f"Neutral · Tier {int(t) + 1}" if t is not None and 0 <= int(t) <= 4 else "Neutral · Other"
        elif cls == "enchant":
            g = "Enchantments"
        else:
            g = m.get("category") or "Removed"
        e["_icon_slug"] = m.get("icon") or _re.sub(r"^.*/|\.(?:png|webp)$", "", e["icon"])
        buckets.setdefault(g, []).append(e)
    names = ([c for c in order if c in buckets]
             + sorted(g for g in buckets if g.startswith("Neutral"))
             + [g for g in ("Enchantments",) if g in buckets]
             + sorted(g for g in buckets if g not in order and not g.startswith("Neutral") and g != "Enchantments"))

    kv = _kv_rank()
    from patch.shop_layout import neutral_tiers
    tiers = neutral_tiers()

    def key(g):
        rank = {s: i for i, s in enumerate(shop.get(g, []))}
        t = _re.fullmatch(r"Neutral · Tier (\d)", g)
        if t and int(t.group(1)) in tiers:                             # the tier's pools, in the game's order
            rank = {s: i for i, s in enumerate(tiers[int(t.group(1))]["items"])}
        elif g.startswith("Neutral") or g == "Enchantments":           # the game lists these in KV order
            rank = kv
        return lambda e: (0 if e["_current"] else 1, rank.get(e["_icon_slug"], 10_000), e["name"].lower())
    return [(g, None, sorted(buckets[g], key=key(g))) for g in names]


# In-game shop layout (screenshot of the shop, 7.41f): three panels, categories in this order,
# icons 4 per row; neutral tiers with their unlock times; enchantments last.
# Neither the panel layout (game UI) nor the unlock times (neutral_items.txt, not fetched) are in our game
# files; tests/test_roster_guards.py fails when a shop category has no panel or the patch notes announce
# a tier time ("Tier 1 availability changed from 5:00 to 0:00") that differs from _TIER_TIME.
_SHOP_PANELS = [
    ("Basics",   ["Consumables", "Attributes", "Equipment", "Miscellaneous", "Secret Shop", "Other"]),
    ("Upgrades", ["Accessories", "Support", "Magical", "Armor", "Weapons", "Armaments"]),
]
def _tier_times():
    """{tier: "30:00+"} from the game's neutral_items.txt (owner 2026-11-23: 25:00 / 35:00 had been written by hand,
    the game says 30:00 / 50:00)"""
    from patch.shop_layout import neutral_tiers
    return {t: v["time"] + "+" for t, v in neutral_tiers().items()}


class _TierTime(dict):
    def __missing__(self, t):
        self.update(_tier_times())
        return dict.get(self, t, "")


_TIER_TIME = _TierTime()


def _kv_rank() -> dict[str, int]:
    """Position of every item in the latest items KV — the order the game uses for neutral
    tiers and enchantments (shops.txt only covers the regular shop)."""
    from patch.meta import latest_stats_version
    ks = list(_json.loads((_HERE / "data" / "stats" / latest_stats_version() / "items.json").read_text(encoding="utf-8")))
    return {k[5:]: i for i, k in enumerate(ks)}                    # strip "item_"


def _hero_card(e: dict) -> str:
    return (f'<a class="ec-card ec-card-hero" data-current="1" href="heroes/{_file_slug(e)}.html" '
            f'data-name="{_esc(e["name"].lower())} {_esc(e["slug"].replace("-", " "))}">'
            f'<img src="{_esc(e["icon"].replace("../", "", 1))}" alt="{_esc(e["name"])}" loading="lazy"></a>')


_UNIT_CAMP_CACHE = None
_UNIT_ORDER = ["Small", "Medium", "Large", "Ancient", "Lane Creeps", "Summons", "Wards/Objects", "Other"]
# Map units with their own Changes page but no camp: Roshan -> "Other"; the Tormentor is
# reached from its card on structures.html, not listed among the units.
_UNIT_BUCKET = {"npc_dota_roshan": "Other", "npc_dota_courier": "Other"}
_UNIT_NOT_LISTED = {"npc_dota_miniboss"}

# Summoned / split units that have a portrait icon in icons/units/ but belong to
# no neutral camp, so the camp-roster loop never adds them. Listed here as
# (icon basename without .png, display name) and shown greyed in the Summons
# column — same reference treatment as unchanged camp creeps.
# tests/test_roster_guards.py: every icons/units/ portrait must be in one of
# these lists (or a camp creep), and every listed unit still in npc_units.txt.
_SUMMON_UNITS = [
    ("npc_dota_warlock_golem", "Golem (Warlock)"),
    ("npc_dota_lycan_wolf", "Wolf (Lycan)"),
    ("npc_dota_furion_treant", "Treant (Nature's Prophet)"),
    ("npc_dota_broodmother_spiderling", "Spiderling (Broodmother)"),
    ("npc_dota_venomancer_plague_ward", "Plague Ward (Venomancer)"),
    ("npc_dota_shadow_shaman_ward", "Serpent Ward (Shadow Shaman)"),
    ("npc_dota_visage_familiar", "Familiar (Visage)"),
    ("npc_dota_eidolon", "Eidolon (Enigma)"),
    ("npc_dota_invoker_forged_spirit", "Forged Spirit (Invoker)"),
    ("npc_dota_beastmaster_boar", "Boar (Beastmaster)"),
    ("npc_dota_unit_undying_zombie", "Zombie (Undying)"),
    ("npc_dota_dark_troll_warlord_skeleton_warrior", "Skeleton Warrior"),
    ("brewmaster_fire_unit", "Brewmaster: Fire"),
    ("brewmaster_earth_unit", "Brewmaster: Earth"),
    ("brewmaster_storm_unit", "Brewmaster: Storm"),
    ("brewmaster_void_unit", "Brewmaster: Void"),
    # owner 2026-11-26: every hero / item summon of the game files (Spirit Bear is a hero on Hero Stats; Dire Eidolons
    # repeat the Radiant ones; Elder Titan's Astral Spirit is not wanted (owner); units no hero has any more —
    # Stasis / Snare Trap, Frozen Sigil, Ofrenda, Greater Treant — left out; Revenant, Swarm, Sticky Bomb, Stone
    # Remnant and Death Ward are an ability's effect, not a unit (owner 2026-11-26))
    ("npc_dota_beastmaster_hawk", "Raptor (Beastmaster)"),
    ("npc_dota_beastmaster_thunderhide", "Ancient Thunderhide (Beastmaster)"),
    ("npc_dota_broodmother_spiderite", "Spiderite (Broodmother)"),
    ("npc_dota_chen_zealot", "Zealot (Chen)"),
    ("npc_dota_clinkz_skeleton_archer", "Skeleton Archer (Clinkz)"),
    ("npc_dota_warlock_minor_imp", "Imp (Warlock)"),
    ("npc_dota_wraith_king_skeleton_warrior", "Skeleton (Wraith King)"),
    # Book of the Dead (7.42 tier-4 neutral) summons "2 demonic warriors and 2 demonic archers" — the game's names of
    # the necronomicon units, which were under "Removed" until 2026-11-26
    ("npc_dota_necronomicon_warrior", "Demonic Warrior (Book of the Dead)"),
    ("npc_dota_necronomicon_archer", "Demonic Archer (Book of the Dead)"),
    # wards and turrets
    ("npc_dota_pugna_nether_ward", "Nether Ward (Pugna)"),
    ("npc_dota_juggernaut_healing_ward", "Healing Ward (Juggernaut)"),
    ("npc_dota_unit_tombstone", "Tombstone (Undying)"),
    ("npc_dota_tinker_turret", "Keen Cannon (Tinker)"),
    # objects an ability places
    ("npc_dota_rattletrap_cog", "Power Cog (Clockwerk)"),
    ("npc_dota_techies_land_mine", "Proximity Mine (Techies)"),
    ("npc_dota_techies_innate_mine", "M.A.D. (Techies)"),
    ("npc_dota_templar_assassin_psionic_trap", "Psionic Trap (Templar Assassin)"),
    ("npc_dota_lich_ice_spire", "Ice Spire (Lich)"),
    ("npc_dota_zeus_cloud", "Nimbus (Zeus)"),
    ("npc_dota_phoenix_sun", "Sun (Phoenix)"),
    ("npc_dota_grimstroke_ink_creature", "Phantom (Grimstroke)"),
    ("npc_dota_treant_eyes", "Eyes in the Forest (Treant Protector)"),
    ("npc_dota_gyrocopter_homing_missile", "Homing Missile (Gyrocopter)"),
    ("npc_dota_ignis_fatuus", "Ignis Fatuus (Keeper of the Light)"),
    ("npc_dota_unit_tidehunter_anchor", "Anchor (Tidehunter)"),
]

# The game has no portrait for most summons (icons/units/ only holds the VPK's panorama/images/heroes and
# heroes/selection ones): the card shows the unit's model art where another unit shares it, else the summoning
# ability's icon (dota2-ida-researcher, 2026-11-26).
_SUMMON_ICON = {
    # these share a model with a neutral / another summon, so a portrait would repeat: the ability's icon tells them apart
    "npc_dota_beastmaster_thunderhide": "../icons/abilities/beastmaster_summon_thunderhide.png",
    "npc_dota_broodmother_spiderite": "../icons/abilities/broodmother_spawn_spiderlings.png",
    "npc_dota_wraith_king_skeleton_warrior": "../icons/abilities/skeleton_king_bone_guard.png",  # not the Dark Troll skeleton: the two must differ
    "npc_dota_beastmaster_hawk": "../icons/abilities/beastmaster_summon_raptor.png",
    "npc_dota_clinkz_skeleton_archer": "../icons/abilities/clinkz_burning_army.png",
    "npc_dota_warlock_minor_imp": "../icons/abilities/warlock_imp_explode.png",
    "npc_dota_pugna_nether_ward": "../icons/abilities/pugna_nether_ward.png",
    "npc_dota_juggernaut_healing_ward": "../icons/abilities/juggernaut_healing_ward.png",
    "npc_dota_unit_tombstone": "../icons/abilities/undying_tombstone.png",
    "npc_dota_tinker_turret": "../icons/abilities/tinker_deploy_turrets.png",
    "npc_dota_rattletrap_cog": "../icons/abilities/rattletrap_power_cogs.png",
    "npc_dota_techies_land_mine": "../icons/abilities/techies_land_mines.png",
    "npc_dota_techies_innate_mine": "../icons/abilities/techies_mutually_assured_destruction.png",
    "npc_dota_lich_ice_spire": "../icons/abilities/lich_ice_spire.png",
    "npc_dota_zeus_cloud": "../icons/abilities/zuus_cloud.png",
    "npc_dota_phoenix_sun": "../icons/abilities/phoenix_supernova.png",
    "npc_dota_grimstroke_ink_creature": "../icons/abilities/grimstroke_ink_creature.png",
    "npc_dota_treant_eyes": "../icons/abilities/treant_eyes_in_the_forest.png",
    "npc_dota_gyrocopter_homing_missile": "../icons/abilities/gyrocopter_homing_missile.png",
    "npc_dota_ignis_fatuus": "../icons/abilities/keeper_of_the_light_will_o_wisp.png",
    "npc_dota_unit_tidehunter_anchor": "../icons/abilities/tidehunter_dead_in_the_water.png",
}
# column of a summon card (owner 2026-11-26: "по этим категориям"); not listed = "Summons" (units that fight).
# owner 2026-11-27: Phantom (Grimstroke) and Ignis Fatuus stay here, the column is named "Wards/Objects"
WARDS = "Wards/Objects"
_SUMMON_BUCKET = {b: WARDS for b in (
    "npc_dota_venomancer_plague_ward", "npc_dota_shadow_shaman_ward", "npc_dota_pugna_nether_ward",
    "npc_dota_juggernaut_healing_ward", "npc_dota_unit_tombstone",
    "npc_dota_tinker_turret")}
# owner 2026-11-26: planted / effect units (cog, mine, trap, spire, nimbus, sun ...) are wards too, no "Objects" column
_SUMMON_BUCKET.update({b: WARDS for b in (
    "npc_dota_rattletrap_cog", "npc_dota_techies_land_mine",
    "npc_dota_techies_innate_mine", "npc_dota_templar_assassin_psionic_trap", "npc_dota_lich_ice_spire",
    "npc_dota_zeus_cloud", "npc_dota_phoenix_sun", "npc_dota_grimstroke_ink_creature",
    "npc_dota_treant_eyes", "npc_dota_gyrocopter_homing_missile",
    "npc_dota_ignis_fatuus",
    "npc_dota_unit_tidehunter_anchor")})

# A summon has no change page of its own — its balance changes are documented on
# its parent's change page (the hero's ability section, or the neutral that
# spawns it), under a specific ability. Map its icon to (parent page, ability
# chip name) so the card links there with ?from=unit_changes (back arrow) and
# &ability=<name> (pre-applies that ability filter, showing only its changes).
# ability=None → link without a filter (no matching chip / neutral page).
_SUMMON_PARENT = {
    "npc_dota_warlock_golem": ("heroes/warlock.html", "Chaotic Offering"),
    "npc_dota_lycan_wolf": ("heroes/lycan.html", "Summon Wolves"),
    "npc_dota_furion_treant": ("heroes/natures-prophet.html", "Nature's Call"),
    "npc_dota_broodmother_spiderling": ("heroes/broodmother.html", "Spawn Spiderlings"),
    "npc_dota_venomancer_plague_ward": ("heroes/venomancer.html", "Plague Ward"),
    "npc_dota_shadow_shaman_ward": ("heroes/shadow-shaman.html", "Mass Serpent Ward"),
    "npc_dota_visage_familiar": ("heroes/visage.html", "Summon Familiars"),
    "npc_dota_eidolon": ("heroes/enigma.html", "Demonic Summoning"),
    "npc_dota_invoker_forged_spirit": ("heroes/invoker.html", "Forge Spirit"),
    "npc_dota_beastmaster_boar": ("heroes/beastmaster.html", "Summon Razorback"),
    "npc_dota_unit_undying_zombie": ("heroes/undying.html", "Tombstone"),
    "npc_dota_dark_troll_warlord_skeleton_warrior": ("units/dark-troll-summoner.html", None),
    "brewmaster_fire_unit": ("heroes/brewmaster.html", "Fire Brewling"),
    "brewmaster_earth_unit": ("heroes/brewmaster.html", "Earth Brewling"),
    "brewmaster_storm_unit": ("heroes/brewmaster.html", "Storm Brewling"),
    "brewmaster_void_unit": ("heroes/brewmaster.html", "Void Brewling"),
    "npc_dota_beastmaster_hawk": ("heroes/beastmaster.html", "Summon Raptors"),
    "npc_dota_beastmaster_thunderhide": ("heroes/beastmaster.html", "Summon Ancient Thunderhide"),
    "npc_dota_broodmother_spiderite": ("heroes/broodmother.html", "Spawn Spiderlings"),
    "npc_dota_chen_zealot": ("heroes/chen.html", None),
    "npc_dota_clinkz_skeleton_archer": ("heroes/clinkz.html", "Burning Army"),
    "npc_dota_warlock_minor_imp": ("heroes/warlock.html", "Eldritch Summoning"),
    "npc_dota_wraith_king_skeleton_warrior": ("heroes/wraith-king.html", "Bone Guard"),
    "npc_dota_necronomicon_warrior": ("items/book-of-the-dead.html", None),
    "npc_dota_necronomicon_archer": ("items/book-of-the-dead.html", None),
    "npc_dota_pugna_nether_ward": ("heroes/pugna.html", "Nether Ward"),
    "npc_dota_juggernaut_healing_ward": ("heroes/juggernaut.html", "Healing Ward"),
    "npc_dota_unit_tombstone": ("heroes/undying.html", "Tombstone"),
    "npc_dota_tinker_turret": ("heroes/tinker.html", "Deploy Turrets"),
    "npc_dota_rattletrap_cog": ("heroes/clockwerk.html", "Power Cogs"),
    "npc_dota_techies_land_mine": ("heroes/techies.html", "Proximity Mines"),
    "npc_dota_techies_innate_mine": ("heroes/techies.html", "M.A.D."),
    "npc_dota_templar_assassin_psionic_trap": ("heroes/templar-assassin.html", "Psionic Trap"),
    "npc_dota_lich_ice_spire": ("heroes/lich.html", "Ice Spire"),
    "npc_dota_zeus_cloud": ("heroes/zeus.html", "Nimbus"),
    "npc_dota_phoenix_sun": ("heroes/phoenix.html", "Supernova"),
    "npc_dota_grimstroke_ink_creature": ("heroes/grimstroke.html", "Phantom's Embrace"),
    "npc_dota_treant_eyes": ("heroes/treant-protector.html", "Eyes In The Forest"),
    "npc_dota_gyrocopter_homing_missile": ("heroes/gyrocopter.html", "Homing Missile"),
    "npc_dota_ignis_fatuus": ("heroes/keeper-of-the-light.html", "Will-O-Wisp"),
    "npc_dota_unit_tidehunter_anchor": ("heroes/tidehunter.html", "Dead in the Water"),
}

# Lane creeps (Radiant portraits are the shared reference art for both teams).
_LANE_UNITS = [
    ("npc_dota_creep_goodguys_melee", "Melee Creep"),
    ("npc_dota_creep_goodguys_ranged", "Ranged Creep"),
    ("npc_dota_creep_goodguys_flagbearer", "Flagbearer Creep"),
    ("npc_dota_goodguys_siege", "Siege Creep"),
]
# a lane creep with a change page (rows linked from General Updates, li(also_dyn=...)) stays in its column
_UNIT_BUCKET.update({basename: "Lane Creeps" for basename, _ in _LANE_UNITS})

# Units removed from the game — shown only under the "Show deleted" toggle,
# as (icon basename, display name, column bucket).
_REMOVED_UNITS = []   # Necronomicon's warrior / archer came back with Book of the Dead (7.42): now in _SUMMON_UNITS


# a lane creep's page is named after the creep, not its Radiant model (owner 2026-10-16: "не надо писать
# goodguys/badguys — мы не подразделяем на стороны"); the old addresses redirect (_write_lane_redirects)
_LANE_SLUG = {basename: _unit_slug_for(name) for basename, name in _LANE_UNITS}


def _unit_slug(basename: str) -> str:
    if basename in _LANE_SLUG:
        return _LANE_SLUG[basename]
    return basename.replace("npc_dota_neutral_", "").replace("npc_dota_", "").replace("_", "-")


def _write_lane_redirects() -> None:
    """units/creep-goodguys-flagbearer.html etc. (the pages' names until 2026-10-16) -> the creep's page now."""
    for basename, _name in _LANE_UNITS:
        old = basename.replace("npc_dota_", "").replace("_", "-")
        new = _LANE_SLUG[basename]
        atomic_write_text((DIST / "units" / f"{old}.html"), '<!DOCTYPE html><html><head><meta charset="UTF-8">'
            # keeps ?from=… / #… (the back arrow and the patch the link opened on); the meta refresh is the fallback
            f'<script>location.replace("{new}.html" + location.search + location.hash)</script>'
            f'<meta http-equiv="refresh" content="0; url={new}.html"><link rel="canonical" href="{new}.html">'
            f'<title>Sloppy — moved</title></head><body><p>This page moved to <a href="{new}.html">{new}.html</a>.'
            '</p></body></html>')


# Small camp-difficulty badge shown beside a column title (icons/camps/creepcamp_*).
_CAMP_TITLE_ICON = {"Small": "small", "Medium": "mid", "Large": "big", "Ancient": "ancient"}

# Structures page — a static catalogue of buildings / map objectives, grouped by
# type, as (icon basename in icons/structures/, display name).
_STRUCTURE_DEF = [
    ("Towers", [("tower_radiant", "Tower (Radiant)"), ("tower_dire", "Tower (Dire)")]),
    # the game has no barracks portrait: its tutorial picture materials/vgui/hud/tutorial/barracks (pak01), cropped
    # to the towers' 128x72 (2026-11-08; a gold square stood there before)
    ("Barracks", [("barracks", "Barracks")]),
    # one Tormentor: the Radiant / Dire models only differ in colour
    ("Tormentors", [("tormentor_radiant", "Tormentor")]),
]


_STRUCTURE_PAGE = {"tormentor_radiant": "units/tormentor.html"}


def _structure_groups():
    """Static building catalogue → [(label, [card dict, …])]. Full-colour,
    non-clickable reference cards (no per-structure change pages)."""
    out = []
    for label, items in _STRUCTURE_DEF:
        lst = []
        for b, n in items:
            page = _STRUCTURE_PAGE.get(b)           # a structure with its own Changes page is clickable
            linked = bool(page and (DIST / page).exists())
            lst.append({"kind": "structure", "slug": b.replace("_", "-"), "name": n,
                        "icon": f"../icons/structures/{b}.png", "patches": [],
                        "_current": True, "_static": not linked,
                        **({"_href": page + "?from=structures"} if linked else {})})
        out.append((label, lst))
    return out


# Creeps with no createhero token of their own (split/sub-spawns) — assigned to
# the camp of their parent creep by hand.
_CAMP_OVERRIDE = {
    "npc_dota_neutral_mud_golem_split": "Medium",   # Mud Golem's splinters
    "npc_dota_neutral_centaur_khan": "Large",        # Centaur Conqueror leads the Large camp
}
_CAMP_SIZE_DIFF = {"small": "Small", "mid": "Medium", "big": "Large", "ancient": "Ancient"}
_CAMP_SIZE_RANK = {"small": 0, "mid": 1, "big": 2, "ancient": 3}


_CREEP_NAMES_CACHE = None


def _creep_display_names() -> dict:
    """{npc_dota_neutral_* : in-game display name} from CREEP_DISPLAY_NAMES in
    builders/creeps.py — the same names shown on Neutral Stats (e.g. Hellbear,
    Centaur Conqueror), instead of a title-cased engine name."""
    global _CREEP_NAMES_CACHE
    if _CREEP_NAMES_CACHE is None:
        src = (_HERE / "builders" / "creeps.py").read_text(encoding="utf-8")
        _CREEP_NAMES_CACHE = dict(_re.findall(
            r"'(npc_dota_neutral_[a-z0-9_]+)':\s*'([^']*)'", src))
    return _CREEP_NAMES_CACHE


def _unit_camp_map() -> dict:
    """npc_dota_neutral_* -> neutral-camp difficulty (Small/Medium/Large/Ancient).
    Authoritative source: the hand-maintained CREEP_CAMP table in
    builders/creeps.py (createhero shortname -> in-game camp size[s]), the same
    data that drives the camp badges on Neutral Stats. When a creep spawns in
    several camp sizes, the SMALLEST is used so it shows at the level it first
    appears (e.g. Centaur Outrunner / Satyr Trickster -> Medium).
    (The old ⬤-column of creeps_raw.csv mis-filed the secondary members of a
    camp, e.g. Prowler Acolyte in Small — CREEP_CAMP fixes that.)"""
    global _UNIT_CAMP_CACHE
    if _UNIT_CAMP_CACHE is not None:
        return _UNIT_CAMP_CACHE
    src = (_HERE / "builders" / "creeps.py").read_text(encoding="utf-8")
    createhero = dict(_re.findall(r"'([a-z0-9_]+)':\s*'(npc_dota_neutral_[a-z0-9_]+)'", src))
    # closing brace at any indent: CREEP_CAMP is a module-level constant since 2026-10-05
    block = _re.search(r"CREEP_CAMP\s*=\s*\{(.*?)\n\s*\}", src, _re.S)
    out = {}
    if block:
        for short, sizes in _re.findall(r"'([a-z0-9_]+)':\s*\[([^\]]+)\]", block.group(1)):
            npc = createhero.get(short)
            szs = _re.findall(r"'([a-z]+)'", sizes)
            if npc and szs:
                out[npc] = _CAMP_SIZE_DIFF[min(szs, key=lambda s: _CAMP_SIZE_RANK.get(s, 99))]
    out.update(_CAMP_OVERRIDE)
    _UNIT_CAMP_CACHE = out
    return out


def _removed_creeps() -> set:
    """npc_dota_neutral_* of the creeps whose camp left the game: builders/creeps.py REMOVED_CREEPS (createhero ->
    patch), the same list Neutral Stats hides behind its "Removed" button — read as text, as _unit_camp_map does."""
    src = (_HERE / "builders" / "creeps.py").read_text(encoding="utf-8")
    createhero = dict(_re.findall(r"'([a-z0-9_]+)':\s*'(npc_dota_neutral_[a-z0-9_]+)'", src))
    block = _re.search(r"REMOVED_CREEPS\s*=\s*\{(.*?)\}", src, _re.S)
    if not block:
        raise ValueError("builders/creeps.py: REMOVED_CREEPS not found")
    return {createhero[s] for s in _re.findall(r"'([a-z0-9_]+)':", block.group(1)) if s in createhero}


def _npc_of(icon: str) -> str:
    m = _re.search(r"(npc_dota_[a-z0-9_]+)\.png", icon or "")
    return m.group(1) if m else ""


def unit_page_slugs() -> dict:
    """{npc_dota_* : unit-page slug} for every neutral/unit that has a change
    page under dist/units/. The Neutral Stats builder uses this to turn creep
    names into links. Empty until the patch pages exist (patch step runs first,
    before this and the Neutral Stats build)."""
    out = {}
    units = [e for (kind, _slug), e in _collect().items() if kind == "unit"]
    for e in units + _unchanged_units(units):          # a creep without changes has its page too (2026-10-06)
        npc = _npc_of(e["icon"])
        if npc:
            out[npc] = _file_slug(e)
    return out


def _unit_groups(ents: list[dict]):
    """Group units by neutral-camp difficulty and append the rest of the neutral
    roster (creeps unchanged this cycle) as greyed, non-clickable cards."""
    camp = _unit_camp_map()
    have = set()
    for e in ents:
        e.setdefault("_current", True)
        e["_npc"] = _npc_of(e["icon"])
        have.add(e["_npc"])
    names = _creep_display_names()
    roster = list(ents)
    for npc, _diff in camp.items():
        if npc in have:
            continue
        name = names.get(npc) or _re.sub(r"^npc_dota_neutral_", "", npc).replace("_", " ").title()
        roster.append({"kind": "unit", "slug": npc.replace("npc_dota_neutral_", "").replace("_", "-"),
                       "name": name, "icon": f"../icons/units/{npc}.png", "patches": [],
                       "_nopage": True, "_current": True, "_npc": npc})
    # Summoned / split units — no camp, so add them explicitly to the Summons
    # column (skip any already present as a tracked change this cycle). Their
    # changes live on the parent's page, so link there when it exists.
    have_icons = {e["icon"].rsplit("/", 1)[-1] for e in ents}
    for basename, name in _SUMMON_UNITS:
        if f"{basename}.png" in have_icons:
            continue
        parent = _SUMMON_PARENT.get(basename)
        clickable = bool(parent and (DIST / parent[0]).exists())
        href = None
        if clickable:
            page, ability = parent
            href = f"{page}?from=unit_changes"
            if ability:
                href += "&ability=" + _quote(ability)
        roster.append({"kind": "unit", "slug": _unit_slug(basename),
                       "name": name, "icon": _SUMMON_ICON.get(basename, f"../icons/units/{basename}.png"),
                       "patches": [], "_nopage": not clickable, "_href": href,
                       "_current": True, "_npc": _npc_of(f"{basename}.png"),
                       "_bucket": _SUMMON_BUCKET.get(basename, "Summons")})
    # Lane creeps — greyed reference cards in their own column.
    for basename, name in _LANE_UNITS:
        if f"{basename}.png" in have_icons:
            continue
        roster.append({"kind": "unit", "slug": _unit_slug(basename),
                       "name": name, "icon": f"../icons/units/{basename}.png", "patches": [],
                       "_nopage": True, "_current": True, "_npc": _npc_of(f"{basename}.png"),
                       "_bucket": "Lane Creeps"})
    # Removed units (e.g. Necronomicon) — hidden until the "Show deleted" toggle.
    for basename, name, bucket in _REMOVED_UNITS:
        if f"{basename}.png" in have_icons:
            continue
        roster.append({"kind": "unit", "slug": _unit_slug(basename),
                       "name": name, "icon": f"../icons/units/{basename}.png", "patches": [],
                       "_nopage": True, "_current": False, "_npc": _npc_of(f"{basename}.png"),
                       "_bucket": bucket})
    # creeps whose camp left the game (7.42 Warpine Raider, Thunderhide): removed, behind "Show deleted" like the
    # Necronomicon (owner 2026-11-19: "крипы должны и тут под удалёнными быть")
    gone = _removed_creeps()
    for e in roster:
        if e["_npc"] in gone:
            e["_current"] = False
    buckets = {k: [] for k in _UNIT_ORDER}
    for e in roster:
        if e["_npc"] in _UNIT_NOT_LISTED:
            continue
        buckets[e.get("_bucket") or _UNIT_BUCKET.get(e["_npc"]) or camp.get(e["_npc"], "Summons")].append(e)
    return [(k, buckets[k]) for k in _UNIT_ORDER if buckets[k]]


# 7.42 "home jungle": a creep that spawns on one side only — from the game files (the map's spawn ranges + server.dll's
# camp table, patch/camp_sides.py; owner 2026-11-22). Unit Changes' Side switch shows one side's creeps; lane creeps,
# ancients, amphibians and summons are on both sides and stay.
def _latest_home_side():
    import json as _j
    from patch.camp_sides import home_side
    with open(_HERE / "data" / "map" / "patch_maps.json", encoding="utf-8") as f:
        maps = list(_j.load(f)["patches"])
    patch = maps[-1].split("-")[0]
    # the newest map that has its own data: a letter patch on an unchanged map (7.42a = 7.42-v3) has none
    code = next(m.replace(".", "") for m in reversed(maps)
                if (_HERE / "data" / "map" / f"mapdata_{m.replace('.', '')}.json").exists())
    return home_side(patch, code)


_HOME_SIDE = _latest_home_side()
# neither pressed = both sides (the neutral position); a press shows one side, a second press goes back to both
SIDE_SWITCH = ('<span class="hs-attack-filter-group ec-side" aria-label="Side">'
               '<button type="button" class="hs-attack-filter" data-ec-side="radiant" aria-pressed="false">'
               '<span class="side-word side-radiant">Radiant</span></button>'
               '<button type="button" class="hs-attack-filter" data-ec-side="dire" aria-pressed="false">'
               '<span class="side-word side-dire">Dire</span></button></span>')


def _unit_card(e: dict) -> str:
    cur = e.get("_current", True)
    nop = e.get("_nopage")
    static = e.get("_static")                          # full-colour, non-clickable (catalogue)
    cls = ("ec-card ec-card-unit" + ("" if cur else " ec-old")
           + (" ec-nopage" if nop and not static else "") + (" ec-static" if static else ""))
    side = _HOME_SIDE.get(e.get("_npc") or "")
    attrs = (f'class="{cls}" data-current="{1 if cur else 0}"{"" if cur else " hidden"} '
             f'data-name="{_esc(e["name"].lower())} {_esc(e["slug"].replace("-", " "))}"'
             + (f' data-side="{side}"' if side else ''))
    # a summon without a portrait shows its summoning ability's square icon, whole (_SUMMON_ICON)
    abil = ' class="ec-abil-ico"' if "/abilities/" in e["icon"] else ''
    img = (f'<img{abil} src="{_esc(e["icon"].replace("../", "", 1))}" alt="{_esc(e["name"])}" '
           f'title="{_esc(e["name"])}" loading="lazy">')
    if static or nop:                                  # no change page — shown, not clickable
        return f'<span {attrs}>{img}</span>'
    href = e.get("_href") or f"units/{_file_slug(e)}.html"
    return f'<a {attrs} href="{_esc(href)}">{img}</a>'


def _unit_grid(groups, fill=False) -> str:
    """Category columns (camps / Lane Creeps / Summons, or Structures), icon-only
    cards row by row — mirrors the hero picker. Camp columns get a small
    difficulty badge beside the title."""
    cols = []
    for label, lst in groups:
        if not lst:
            continue
        cards = "".join(_unit_card(e) for e in sorted(lst, key=lambda e: (0 if e.get("_current", True) else 1, e["name"].lower())))
        camp = _CAMP_TITLE_ICON.get(label)
        # the crisp 20 px glyph (scripts/gen/gen_camp_icons.py), the 32 px one blurred at 20 (owner 2026-11-19)
        badge = (f'<img class="ec-camp-ico" src="icons/camps/creepcamp_{camp}_20.png" '
                 f'srcset="icons/camps/creepcamp_{camp}_20.png 1x, icons/camps/creepcamp_{camp}_20@2x.png 2x" '
                 f'alt="" aria-hidden="true">'
                 if camp else '')
        cols.append(f'<section class="ec-ucol"><h3 class="ec-group-title">{badge}{_esc(label)}</h3>'
                    f'<div class="ec-ucards">{cards}</div></section>')
    # fill: the columns spread over the whole row (Unit Changes, owner 2026-11-16)
    return f'<div class="ec-ugrid{" ec-ugrid-fill" if fill else ""}">{"".join(cols)}</div>'


def _item_card(e: dict) -> str:
    cls = "ec-card ec-card-item" + ("" if e["_current"] else " ec-old") + (" ec-nopage" if e.get("_nopage") else "")
    attrs = (f'class="{cls}" data-current="{1 if e["_current"] else 0}"{"" if e["_current"] else " hidden"} '
             f'data-name="{_esc(e["name"].lower())} {_esc(e["slug"].replace("-", " "))}"')
    img = f'<img src="{_esc(e["icon"].replace("../", "", 1))}" alt="{_esc(e["name"])}" loading="lazy">'
    if e.get("_nopage"):                               # no annotated change yet — shown, not clickable
        return f'<span {attrs}>{img}</span>'
    return f'<a {attrs} href="items/{_file_slug(e)}.html">{img}</a>'



_HERO_STAT_CACHE = None


def _hero_stat_data():
    """(slim heroes.json, raw heroes_raw.json) for the latest stats snapshot — base attributes,
    gains, movement speed (slim) and melee/ranged (raw AttackCapabilities, #base-inherited)."""
    global _HERO_STAT_CACHE
    if _HERO_STAT_CACHE is None:
        from patch.meta import latest_stats_version
        v = latest_stats_version()
        slim = _json.loads((_HERE / "data" / "stats" / v / "heroes.json").read_text(encoding="utf-8"))
        raw = _json.loads((_HERE / "data" / "stats" / v / "heroes_raw.json").read_text(encoding="utf-8"))
        _HERO_STAT_CACHE = (slim, raw)
    return _HERO_STAT_CACHE


# level-1 HP / mana = the base hero block (120 / 75, npc_dota_hero_base in heroes_raw.json) + 22·Str / 12·Int
# (engine constants, typed in one place: patch/game_constants.py) — the same as builders/heroes_stats.py
from patch.game_constants import HP_PER_STR as _HP_PER_STR, MANA_PER_INT as _MP_PER_INT
# which base-attribute / gain field the category's "starting stat" refers to
_CAT_ATTR = {"Strength": "Strength", "Agility": "Agility", "Intelligence": "Intelligence"}


def _raw_cap(raw, npc):
    """AttackCapabilities with #base inheritance (matches heroes_stats._raw_field)."""
    d = raw.get(f"npc_dota_hero_{npc}", {})
    cap = d.get("AttackCapabilities")
    if cap is None:
        cap = raw.get("npc_dota_hero_base", {}).get("AttackCapabilities")
    return cap or ""


def _hero_group_stats(label, lst):
    """Summary shown under a category column: melee/ranged split, category-attribute extremes
    (highest/lowest base and gain + the hero), and averages (move speed, level-1 HP/mana, STR/AGI/INT)."""
    slim, raw = _hero_stat_data()
    rows = []
    for e in lst:
        npc = _re.sub(r"^.*/|\.(?:png|webp)$", "", e["icon"])
        d = slim.get(f"npc_dota_hero_{npc}")
        if not d:
            continue
        g = lambda k: float(d.get(k) or 0)
        rows.append({
            "name": e["name"], "slug": e["slug"], "icon": e["icon"], "melee": "MELEE" in _raw_cap(raw, npc),
            "str": g("AttributeBaseStrength"), "agi": g("AttributeBaseAgility"), "int": g("AttributeBaseIntelligence"),
            "strg": g("AttributeStrengthGain"), "agig": g("AttributeAgilityGain"), "intg": g("AttributeIntelligenceGain"),
            "ms": g("MovementSpeed"),
        })
    if not rows:
        return ""
    n = len(rows)
    melee = sum(1 for r in rows if r["melee"])
    avg = lambda f: sum(f(r) for r in rows) / n
    base = raw["npc_dota_hero_base"]                 # engine defaults every hero inherits
    hp_base, mp_base = float(base["StatusHealth"]), float(base["StatusMana"])
    hp = lambda r: hp_base + _HP_PER_STR * r["str"]
    mp = lambda r: mp_base + _MP_PER_INT * r["int"]
    # category attribute: primary for STR/AGI/INT, the sum of all three for Universal
    if label in _CAT_ATTR:
        a = {"strength": "str", "agility": "agi", "intelligence": "int"}[label.lower()]
        base_of, gain_of, attr_label = (lambda r: r[a]), (lambda r: r[a + "g"]), label
    else:
        base_of = lambda r: r["str"] + r["agi"] + r["int"]
        gain_of = lambda r: r["strg"] + r["agig"] + r["intg"]
        attr_label = "Total"                 # the sum of the three attributes
    hi_base = max(rows, key=base_of); lo_base = min(rows, key=base_of)
    hi_gain = max(rows, key=gain_of); lo_gain = min(rows, key=gain_of)

    def num(x):
        return f"{x:.1f}".rstrip("0").rstrip(".")

    # One grid (owner 2026-09-26: "more columns, everything aligned"): a label column + 6 equal value
    # columns, so a pair (melee / ranged, HP / mana, max / min) takes 3 + 3 and the attributes 2 + 2 + 2.
    # Every value is centred in its own cell; averages need no "Average" caption.
    def ico(src, alt):
        return f'<img class="ec-hs-ico" src="{src}" alt="{alt}">'

    def td(html, span, cls=""):
        klass = f' class="{cls}"' if cls else ""
        return f'<td colspan="{span}"{klass}>{html}</td>'

    def who(w, val):
        """Two cells (owner 2026-09-26): the hero, then the value in its own column.
        The hero is its portrait alone, no name (owner 2026-11-16); the name stays as the image's alt."""
        return (td(f'<a class="ec-hstat-who" href="heroes/{_esc(w["slug"])}.html" aria-label="{_esc(w["name"])}">'
                   # the record table sits on a top-level page: "../icons" left /Sloppy/ on GitHub Pages and 404'd
                   # 15 faces (audit 2026-10-05; the local server at / hid it) — strip it like the other cards do
                   f'<img class="ec-hs-face" src="{_esc(w["icon"].replace("../", "", 1))}" alt="{_esc(w["name"])}" loading="lazy">'
                   '</a>', 2, "ec-hs-hero")
                + td(f'<b>{num(val)}</b>', 1, "ec-hs-val"))

    def row(label, cells):
        return f'<tr><th>{label}</th>{"".join(cells)}</tr>'

    attrs = [td(f'{ico(f"icons/attributes/{name}.png", name)}<b>{num(avg(lambda r, k=k: r[k]))}</b>', 2, f"ec-hs-{k}")
             for k, name in (("str", "strength"), ("agi", "agility"), ("int", "intelligence"))]
    out = [
        '<table class="ec-hs-table"><colgroup><col class="ec-hs-lab">' + '<col>' * 6 + '</colgroup><tbody>',
        row("Attack type", [td(f'{ico("icons/ui/atk_melee.png", "Melee")}<b>{melee}</b>', 3),
                       td(f'{ico("icons/ui/atk_ranged.png", "Ranged")}<b>{n - melee}</b>', 3)]),
        row("HP / Mana", [td(f'<b>{round(avg(hp))}</b>', 3, "ec-hs-hp"), td(f'<b>{round(avg(mp))}</b>', 3, "ec-hs-mp")]),
        row("Attributes", attrs),
        row("Move speed", [td(f'{ico("icons/move_speed.png", "")}<b>{round(avg(lambda r: r["ms"]))}</b>', 6)]),
        f'<tr class="ec-hs-cap"><th>{_esc(attr_label)}</th><th colspan="3">Min</th><th colspan="3">Max</th></tr>',
        row("Base", [who(lo_base, base_of(lo_base)), who(hi_base, base_of(hi_base))]),
        row("Gain", [who(lo_gain, gain_of(lo_gain)), who(hi_gain, gain_of(hi_gain))]),
        '</tbody></table>',
    ]
    return f'<div class="ec-hstats">{"".join(out)}</div>'


def _hero_grid(groups) -> str:
    """Four attribute columns side by side, portraits alphabetical row by row — the hero picker."""
    cols = []
    for label, icon, lst in groups:
        cols.append(f'<section class="ec-hcol ec-hcol-{label.lower()}">'
                    f'<h3 class="ec-group-title"><img class="ec-group-icon" src="{icon}" alt="">{_esc(label)}</h3>'
                    f'<div class="ec-hcards">{"".join(_hero_card(e) for e in lst)}</div>'
                    f'{_hero_group_stats(label, lst)}</section>')
    return f'<div class="ec-hgrid">{"".join(cols)}</div>'


def _item_grid(groups) -> str:
    """Basics | Upgrades | Neutral Items panels, categories as 4-per-row icon blocks — the shop."""
    by = {g: lst for g, _, lst in groups}

    def block(title, lst, extra=""):
        if not lst:
            return ""
        return (f'<section class="ec-group ec-igroup"><h4 class="ec-igroup-title">{_esc(title)}{extra}</h4>'
                f'<div class="ec-icards">{"".join(_item_card(e) for e in lst)}</div></section>')

    panels = []
    for name, cats in _SHOP_PANELS:
        body = "".join(block(c, by.get(c, [])) for c in cats)
        panels.append(f'<section class="ec-ipanel"><h3 class="ec-group-title ec-ipanel-title">{_esc(name)}</h3>'
                      f'<div class="ec-ipanel-body">{body}</div></section>')
    tiers = "".join(block(f"Tier {t}", by.get(f"Neutral · Tier {t}", []),
                          f'<span class="ec-tier-time">{_TIER_TIME[t]}</span>') for t in range(1, 6))
    tiers += block("Removed neutrals", by.get("Neutral · Other", []))
    ench = block("Neutral Enchantments", by.get("Enchantments", []))
    panels.append('<section class="ec-ipanel ec-ipanel-neutral"><h3 class="ec-group-title ec-ipanel-title">Neutral Items</h3>'
                  f'<div class="ec-ipanel-body ec-ipanel-body-1">{tiers}{ench}</div></section>')
    return f'<div class="ec-igrid">{"".join(panels)}</div>'


def _index_page(kind: str, ents: list[dict], asset: str, latest: str, dyn: dict | None = None) -> str:
    folder, label, key, icon_dir = KINDS[kind]
    nav = _site.render_top_nav("materials", f"patches/{latest}.html", patch_context=False,
                               subtabs_active=key, subnav_in_header=False)
    subnav = _site.render_materials_subnav(key)
    for e in ents:
        e.setdefault("_current", True)
    if kind == "structure":
        groups = _structure_groups()
        grid = _unit_grid(groups)
        n_old = 0
        plural = "structures"
    elif kind == "unit":
        groups = _unit_groups(ents)
        grid = _unit_grid(groups, fill=True)
        n_old = sum(1 for _, lst in groups for e in lst if not e["_current"])
        plural = "units"
    else:
        groups = _hero_groups(ents) if kind == "hero" else _item_groups(ents, dyn)
        n_old = sum(1 for _, _, lst in groups for e in lst if not e["_current"])
        grid = _hero_grid(groups) if kind == "hero" else _item_grid(groups)
        plural = "heroes" if kind == "hero" else "items"
    return (_head(label, asset, "", "") + '>\n' + nav +
            '\n<div class="container creeps-page ec-index">\n<div class="creeps-scroll">\n' + subnav +
            '<div class="ec-index-body">'
            '<div class="cal-toggle-bar inbox-bar hd-toolbar"><div class="toolbar-panel">'
            '<span class="search-box hd-search">'
            f'<input type="text" data-ec-search placeholder="Search {plural} — comma-separate for several" '
            'autocomplete="off" spellcheck="false"></span>'
            + (f'<label class="ua-upgrades-toggle"><span class="ua-upgrades-label">Removed ({n_old})</span>'
               '<input type="checkbox" id="ec-show-old" class="ua-switch-input">'
               '<span class="ua-switch" aria-hidden="true"></span></label>' if n_old else '')
            + (SIDE_SWITCH if kind == "unit" else '')
            + '</div></div>' + grid + '</div>\n</div>\n</div>\n'
            f'<script defer src="src/scripts-changes.js?v={asset}"></script>\n</body>\n</html>\n')


def main() -> int:
    ents = _collect()
    if not ents:
        print("  no patch pages found in dist/patches — run the patch step first")
        return 1
    asset = _site.compute_asset_version()
    latest = _annotated()[0]
    dyn_path = _HERE / ".cache" / "_dynamics.json"
    dyn = _json.loads(dyn_path.read_text(encoding="utf-8")) if dyn_path.exists() else {}
    counts = {}
    for kind, (folder, *_rest) in KINDS.items():
        (DIST / folder).mkdir(exist_ok=True)
        if kind in ("enchant", "creep-hero"):
            continue                                   # merged into item / hero index
        lst = [e for (k, _), e in ents.items()
               if k == kind or (kind == "item" and k == "enchant") or (kind == "hero" and k == "creep-hero")]
        if kind == "item":
            lst += _unchanged_items(lst, dyn)
        if kind == "unit":
            lst += _unchanged_units(lst)
        for e in lst:
            atomic_write_text((DIST / folder / f'{_file_slug(e)}.html'), _entity_page(e, asset, latest, dyn))
        atomic_write_text((DIST / f"{KINDS[kind][2]}.html"), _index_page(kind, lst, asset, latest, dyn))
        if kind == "item":
            _write_item_picker(lst, dyn)
        counts[kind] = (len(lst), sum(len(e["patches"]) for e in lst))
    _write_lane_redirects()
    print(f"  -> dist/heroes/*.html: {counts['hero'][0]} heroes ({counts['hero'][1]} patch sections); "
          f"dist/items/*.html: {counts['item'][0]} items ({counts['item'][1]} sections); "
          f"dist/units/*.html: {counts.get('unit', (0, 0))[0]} units; "
          f"hero_changes.html, item_changes.html, unit_changes.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
