"""Shared site chrome for the Sloppy static site.

Used by both builders/build_patches.py (patch changelogs + calendar + main hub) and
build_creeps.py (the neutral-creeps table side-project). Owns the single
source of truth for:
  - the top-nav tab list (so adding a tab is a one-file change)
  - the asset-version cache-bust hash (styles.css + scripts.js)

Keeping these here means the two builders stay decoupled — neither has to
import the other — while the header stays identical across every page.
"""
import functools as _functools
import hashlib as _hashlib
import os as _os

from patch import terrain_index as _terrain_index

# patch/site_common.py lives one directory below the project root.
_HERE = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
DIST_DIR = _os.path.join(_HERE, "dist")


PRELOAD_FONTS = ("jersey10-latin", "jersey25-latin")


def head_common(prefix=""):
    """Shared <head> lines for every page (audit 2026-10-05): the phone viewport (95 patch pages, the index and
    the tables had none — phones drew a 980px page at 40%), the preloaded latin font files (self-hosted in
    src/fonts, @font-face in styles.css; Google Fonts were two extra hosts) and the favicons."""
    preload = "".join(f'<link rel="preload" href="{prefix}src/fonts/{name}.woff2" as="font" type="font/woff2" '
                      f'crossorigin>\n' for name in PRELOAD_FONTS)
    return ('<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            + preload + favicon_links(prefix))


# The site's name (owner 2026-11-05): "s/kle", the slash marked like the cut in the avatar
BRAND_HTML = ('<span class="nav-brand-sikle">s</span><span class="nav-brand-slash">/</span>'
              '<span class="nav-brand-sikle">kle</span>')


def favicon_links(prefix=""):
    """Render the shared favicon <link> block. `prefix` is "" for root pages
    and "../" for files under /patches/ so paths resolve correctly."""
    return (
        f'<link rel="icon" type="image/svg+xml" href="{prefix}icons/favicon/favicon.svg">\n'
        f'<link rel="icon" type="image/png" sizes="16x16" href="{prefix}icons/favicon/favicon-16x16.png">\n'
        f'<link rel="icon" type="image/png" sizes="32x32" href="{prefix}icons/favicon/favicon-32x32.png">\n'
        f'<link rel="icon" type="image/png" sizes="96x96" href="{prefix}icons/favicon/favicon-96x96.png">\n'
        f'<link rel="shortcut icon" href="{prefix}icons/favicon/favicon.ico">\n'
        f'<link rel="apple-touch-icon" sizes="180x180" href="{prefix}icons/favicon/apple-touch-icon.png">\n'
        f'<link rel="manifest" href="{prefix}icons/favicon/site.webmanifest">\n'
    )


def compute_asset_version():
    """Short SHA1 of shared CSS and JavaScript assets."""
    from .css_bundle import read_css
    from .js_bundle import read_js
    return _hashlib.sha1((read_css() + read_js()).encode("utf-8")).hexdigest()[:10]


# Header tabs in the centre of the site nav. Tuple: (key, label, root_href).
# `changelogs` (label: Patch Reader) is special — its href is the latest patch
# page, passed in per-call (it isn't a fixed root file). "Main" lives in the
# brand link on the left, so it's not duplicated here.
NAV_TABS = [
    ("main",       "Main",         "index.html"),
    ("changelogs", "Patches",      None),
    ("calendar",   "Calendar",     "calendar.html"),
    ("materials",  "Materials",    "hero_changes.html"),
]


# Materials sub-tabs — a thin bar BELOW the main header (so the header stays
# compact). GROUPED to mirror the index inventory tiles: each group is a
# trigger (links to its primary page) that reveals a hover dropdown of its
# sub-pages. Terrain has no children → a plain link. Single source of truth.
#   (group_key, group_label, group_href, [ (child_key, child_label, child_href|None), ... ])
# child_href=None ⇒ an unbuilt "soon" placeholder (Summons / Lane Creeps).
# The Changes page opens each group and stands first in it (owner 2026-10-21).
# Group order Heroes, Creeps, Items, Terrain, Structures; Materials opens Hero Changes (owner 2026-11-16).
# TERRAIN_LATEST stands for the newest Terrain page; resolve_href() turns it into terrain_<patch>.html.
TERRAIN_LATEST = "<terrain-latest>"
MATERIALS_GROUPS = [
    ("heroes_grp", "Heroes", "hero_changes.html", [
        ("hero_changes", "Hero Changes",  "hero_changes.html"),
        ("heroes_stats", "Hero Stats",    "heroes_stats.html"),
        ("hero_lab",     "Hero Lab",      "hero_lab.html"),
        ("heroes_dyn",   "Hero Dynamics", "heroes_dyn.html"),
    ]),
    ("creeps_grp", "Creeps", "unit_changes.html", [
        ("unit_changes", "Unit Changes",   "unit_changes.html"),
        # Neutral Abilities nests UNDER Neutral Stats (4th tuple element = its
        # own sub-pages, rendered indented inside the dropdown).
        ("creeps",    "Unit Stats",        "units_stats.html", [
            ("abilities", "Unit Abilities",    "units_abilities.html"),
        ]),
    ]),
    ("items_grp", "Items", "item_changes.html", [
        ("item_changes", "Item Changes", "item_changes.html"),
        ("mana_items", "Mana Items",    "mana_items.html"),
        ("items_dyn",  "Item Dynamics", "items_dyn.html"),
    ]),
    # Terrain Stats nests under Terrain (the owner 2026-10-04: "a sub-tab of the Terrain button — Terrain Stats,
    # with more info"): the map history 7.08 → now, builders/terrain_stats.py
    ("terrain_grp", "Terrain", TERRAIN_LATEST, [
        ("terrain",       "Terrain",       TERRAIN_LATEST),
        ("terrain_stats", "Terrain Stats", "terrain_stats.html"),
    ]),
    # game mechanics that cut across heroes and items (owner 2026-11-19: "Aoe Increase и … под новой вкладкой
    # Mechanics, а не в Heroes или Items")
    ("mechanics_grp", "Mechanics", "aoe_increase.html", [
        ("aoe_increase", "AoE Increase",  "aoe_increase.html"),
        ("item_potency", "Item Potency",  "item_potency.html"),
        ("dormant_curio", "Dormant Curio", "dormant_curio.html"),     # its own page (owner 2026-11-21)
        ("runes",         "Runes",         "runes.html"),              # owner 2026-10-28, 2026-11-22
        ("formulas",      "Formulas",      "formulas.html"),           # owner 2026-10-27, 2026-12-29
    ]),
    # Buildings / map objectives — towers, barracks, tormentors.
    ("structures", "Structures", "structures.html", None),
]

# a tab still being built: a small "beta" tag after its name (owner 2026-11-19: "Structures пометить BETA … ещё сырая")
BETA_TABS = {"structures"}


@_functools.lru_cache(maxsize=None)
def latest_terrain_href():
    """The newest Terrain page (terrain_<patch>.html), found from the map data — a new patch needs no edit here."""
    return _terrain_index.latest_page_file()


def resolve_href(href):
    """A Materials href as written in the page: TERRAIN_LATEST becomes the newest Terrain page."""
    return latest_terrain_href() if href == TERRAIN_LATEST else href


def get_materials_label(active_key):
    """Return the visible label for a Materials page key."""
    def _walk(nodes):
        for node in nodes:
            if node[0] == active_key:
                return node[1]
            if len(node) > 3 and node[3]:
                found = _walk(node[3])
                if found:
                    return found
        return None

    for gkey, glabel, _ghref, children in MATERIALS_GROUPS:
        if gkey == active_key:
            return glabel
        if children:
            found = _walk(children)
            if found:
                return found
    return ""


# Colour-blind mode (owner 2026-10-09: a user can't tell buff / nerf apart). The switch sets html.cb-mode, remembered
# in localStorage 'cbMode'; styles.css swaps green → blue and red → orange under it (scripts/gen/gen_colorblind_css.py).
# The early script runs at the top of <body>, before the badges below it paint, so a reload never flashes green/red.
CB_EARLY_SCRIPT = ("<script>try{if(localStorage.getItem('cbMode')==='1')"
                   "document.documentElement.classList.add('cb-mode')}catch(e){}</script>")
def cb_toggle(prefix=""):
    """The switch: an eye whose iris shows the buff / nerf pair in use (scripts/gen/gen_cb_icon.py), in the same
    box as the header's version label, at the right end of the header."""
    ico = f'{prefix}icons/ui/gothic/icon_cb_'
    # off: a grey dimmed eye; on: the coloured eye over the active nav tab's gold bar and embers (owner 2026-10-09:
    # «непонятно, когда иконка нажата»)
    embers = ''.join(f'<i class="nav-ember" style="left:{x}%;animation-delay:{d}s"></i>'
                     for x, d in ((28, 0), (52, 0.6), (72, 1.1)))
    return ('<button type="button" class="cb-toggle" aria-pressed="false" aria-label="Colour-blind mode">'
            f'<img class="cb-ico cb-ico-off" src="{ico}off.png" alt="" width="24" height="24">'
            f'<img class="cb-ico cb-ico-on" src="{ico}on.png" alt="" width="24" height="24">{embers}</button>')


def render_top_nav(active, latest_href, *, patch_context=False, picker_html=None,
                   subtabs_active=None, subnav_in_header=True, centre_tabs=True, colour_blind=True):
    """Render the shared top nav.

    active        — one of the NAV_TABS keys ('main'/'changelogs'/...).
    latest_href   — href for the Patches tab (the latest patch page),
                    already relative-correct for the calling page.
    patch_context — True when rendered inside the patches/ folder; root
                    files (index/calendar/creeps) get a ../ prefix.
    picker_html   — optional right-side HTML (version dropdown + arrows +
                    release-info) for patch pages. When None, a flat
                    placeholder reserves the SAME height so the header
                    doesn't jump between tabs.
    subtabs_active — when set (one of MATERIALS_SUBTABS keys), the Materials
                    sub-tabs render INSIDE the header (right side) instead of
                    a separate strip below it.
    """
    prefix = "../" if patch_context else ""
    # Header now carries a brand block (the avatar logo + pixel-font title) instead
    # of inline nav tabs. The full nav list lives on the main hub page.
    if active == "main":
        brand = (
            f'<span class="nav-brand">'
            f'<img class="nav-brand-logo" src="{prefix}icons/logo_sikle.png" '
            f'alt="" loading="eager">'
            f'<span class="nav-brand-text">{BRAND_HTML}</span>'
            f'</span>'
        )
    else:
        brand = (
            f'<a class="nav-brand" href="{prefix}index.html" aria-label="Home">'
            f'<img class="nav-brand-logo" src="{prefix}icons/logo_sikle.png" '
            f'alt="" loading="eager">'
            f'<span class="nav-brand-text">{BRAND_HTML}</span>'
            f'</a>'
        )
    # Centre tabs: Patch Reader (→ latest patch) | Calendar | Materials. Shown
    # on every page so navigation is one click from anywhere.
    def _tab_href(key, href):
        if key == "changelogs":
            return latest_href
        return prefix + href
    # The active tab smoulders: a thin gold bar with a few sparks rising from it (CSS "nav-ember",
    # the same embers as the neutral tables' autocast). Staggered so they never rise together.
    embers = ''.join(f'<i class="nav-ember" style="left:{x}%;animation-delay:{d}s"></i>'
                     for x, d in ((22, 0), (48, 0.5), (70, 1.0), (35, 1.3)))
    centre = ''.join(
        f'<a class="nav-tab{" active" if active == key else ""}" '
        f'href="{_tab_href(key, href)}">{label}{embers if active == key else ""}</a>'
        for key, label, href in NAV_TABS)
    # On the index hub the centre tabs are omitted — they'd just duplicate the
    # inventory-tile grid below. Other pages keep them. Keep an EMPTY centre
    # element so the 3-column grid (1fr/auto/1fr) still puts the version block
    # in the RIGHT column (without it, only 2 children remain and the version
    # slides into the middle column).
    centre_html = (f'<div class="nav-tabs">{centre}</div>' if centre_tabs
                   else '<div class="nav-tabs" aria-hidden="true"></div>')

    if picker_html:
        right_side = picker_html
    else:
        materials_label = (get_materials_label(subtabs_active)
                           if active == "materials" and subtabs_active else "")
        # Only Materials pages label the right corner (the current table); elsewhere it stays
        # empty — no latest-version label, the latest patch is one click away under Patches.
        ver_html = (f'<span class="version version-static version-materials">'
                    f'{materials_label}</span>') if materials_label else ''
        right_side = (
            f'<div class="nav-context nav-context-flat '
            f'nav-context-{active}">{ver_html}</div>'
        )
    # colour_blind=False: a page with nothing the colour-blind mode changes has no switch, the index hub and the calendar
    # (owner 2026-11-07: "убрать с index фильтр дальтонизма, т.к там нет ничего для этого режима", "в календаре ещё
    # кнопка, если там нечего перекрашивать — тоже убери")
    cb_html = cb_toggle(prefix) if colour_blind else ""
    header = f'''<nav class="top-nav">
  {CB_EARLY_SCRIPT}
  <div class="nav-inner">
    {brand}
    {centre_html}
    <div class="nav-end">{right_side}{cb_html}</div>
  </div>
</nav>
'''
    # On Materials pages, hang a thin sub-tab bar BELOW the header (NOT inside
    # it — that would make the header tall). Flat row of three pills.
    #   subnav_in_header=True  (Mana Items): the bar sits right under the nav
    #     and scrolls away with the page.
    #   subnav_in_header=False (Neutral Creeps / Abilities): the caller places
    #     the bar INSIDE the inner scroll box itself (via render_materials_subnav)
    #     so it scrolls away with the table — the page barely scrolls there.
    if subtabs_active is not None and subnav_in_header:
        header += render_materials_subnav(subtabs_active, prefix)
    return header


def render_materials_subnav(active, prefix=""):
    """The Materials sub-tab bar (grouped: Creeps ▾ | Items ▾ | Heroes ▾ |
    Terrain) as a standalone strip — pages with an inner scroll box drop it
    inside that box. Each group is a trigger linking to its primary page with a
    hover dropdown of its children; the active child highlights both itself and
    its group trigger. `active` is one of the child/terrain keys."""
    def _find_active_label(nodes, active_key):
        for node in nodes:
            if node[0] == active_key:
                return node[1]
            if len(node) > 3 and node[3]:
                found = _find_active_label(node[3], active_key)
                if found:
                    return found
        return None

    parts = []
    for gkey, glabel, ghref, children in MATERIALS_GROUPS:
        if children is None:
            if ghref is None:
                # Top-level tab with no page yet — greyed, non-clickable, "soon".
                parts.append(f'<span class="nav-subtab nav-subtab-soon" aria-disabled="true">'
                             f'{glabel}<span class="nav-soon-tag">soon</span></span>')
                continue
            # Plain link (Terrain — no children).
            cls = "nav-subtab" + (" active" if active == gkey else "")
            beta = '<span class="nav-soon-tag nav-beta-tag">beta</span>' if gkey in BETA_TABS else ''
            parts.append(f'<a class="{cls}" href="{prefix}{resolve_href(ghref)}">{glabel}{beta}</a>')
            continue
        # Flatten child + grandchild keys so the group highlights when any
        # descendant page is active.
        def _keys(nodes):
            ks = []
            for node in nodes:
                ks.append(node[0])
                if len(node) > 3 and node[3]:
                    ks.extend(_keys(node[3]))
            return ks
        grp_active = active in _keys(children)
        trig_cls = "nav-subtab nav-subtab-group" + (" active" if grp_active else "")

        def _item(node):
            ckey, clabel, chref = node[0], node[1], node[2]
            if chref is None:
                return (f'<span class="nav-subitem nav-subitem-soon" aria-disabled="true">'
                        f'{clabel}<span class="nav-soon-tag">soon</span></span>')
            icls = "nav-subitem" + (" active" if active == ckey else "")
            return f'<a class="{icls}" href="{prefix}{resolve_href(chref)}">{clabel}</a>'

        items = []
        for node in children:
            grands = node[3] if len(node) > 3 and node[3] else None
            if grands:
                # Nested flyout: the node links to its own page AND opens a side
                # submenu of its sub-pages on hover (cascading menu).
                pcls = "nav-subitem nav-subitem-parent" + (
                    " active" if active == node[0] else "")
                trigger = (
                    f'<a class="{pcls}" href="{prefix}{resolve_href(node[2])}">{node[1]}'
                    f'<span class="nav-caret nav-caret-side" aria-hidden="true">'
                    f'▸</span></a>')
                flyout = ('<div class="nav-submenu nav-submenu-flyout">'
                          + ''.join(_item(g) for g in grands) + '</div>')
                items.append(
                    f'<div class="nav-subgroup nav-subgroup-nested">'
                    f'{trigger}{flyout}</div>')
            else:
                items.append(_item(node))
        trigger = (f'<a class="{trig_cls}" href="{prefix}{resolve_href(ghref)}">'
                   f'<span class="nav-subtab-label">{glabel}</span>'
                   f'<span class="nav-caret" aria-hidden="true">▾</span></a>')
        menu = f'<div class="nav-submenu">{"".join(items)}</div>'
        parts.append(f'<div class="nav-subgroup">{trigger}{menu}</div>')
    return (f'<div class="materials-subnav"><div class="materials-subnav-inner">'
            f'<div class="materials-subnav-links">{"".join(parts)}</div>'
            f'</div></div>\n')

# ---- small helpers several builders used to copy (audit 2026-10-04: one copy here) ----

def esc(s, quote=True) -> str:
    """HTML-escape any value. quote=False leaves quotes alone (text-only escaping)."""
    import html as _html
    return _html.escape(str(s), quote=quote)


def latest_patch_href() -> str:
    """Latest patch page href for the Patches nav tab: data/site_meta.json (written by the patch step), falling back to
    patch.meta (the canonical source) rather than a stale hardcoded version."""
    import json as _json
    from patch.meta import latest_patch_filename as _lpf
    fallback = _lpf()
    try:
        with open(_os.path.join(_HERE, "data", "site_meta.json"), encoding="utf-8") as f:
            return _json.load(f).get("latest_patch_filename", fallback)
    except (OSError, ValueError):
        return fallback


def attr_filter_buttons() -> str:
    """Strength / Agility / Intelligence / Universal filter buttons (Hero Stats and the Dynamics matrices)."""
    buttons = [
        ("str", "Strength", "icons/strength.webp"),
        ("agi", "Agility", "icons/agility.webp"),
        ("int", "Intelligence", "icons/intelligence.webp"),
        ("uni", "Universal", "icons/universal.webp"),
    ]
    html = ['<span class="hs-attr-filter-group" aria-label="Primary attribute filter">']
    for key, label, icon in buttons:
        html.append(
            '<button type="button" class="hs-attr-filter" '
            f'data-attr-filter="{key}" aria-pressed="false" title="Show {label} heroes">'
            f'<img src="{icon}" alt="{label}" loading="lazy"></button>'
        )
    html.append('</span>')
    return ''.join(html)
