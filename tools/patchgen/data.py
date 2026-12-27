"""Valve's patch-note strings and the game's lists the generator reads once at import."""
import json
import os
import re

from .common import _HERE

# ---------- PATCHNOTES LOC LOADER ----------

def _load_patchnotes_loc(version):
    """Parse data/patchnotes_english.txt and return a per-hero lookup.

    Returns dict: hero_slug → {normalized_text → ability_slug}
    where ability_slug is the slug extracted from the key, or None for
    hero-level (stat) notes.

    Key format: DOTA_Patch_{ver}_{hero}[_{ability_slug}[_{N}[_info]]]
    Example: DOTA_Patch_7_39_kez_kez_kazurai_katana_4
    """
    p = os.path.join(_HERE, 'data', 'patchnotes_english.txt')
    if not os.path.exists(p):
        return {}
    ver_key = version.replace('.', '_')
    prefix = f'DOTA_Patch_{ver_key}_'
    result = {}  # hero_slug -> {text_norm -> ability_slug or None}
    heroes = sorted((slug for _name, slug in _load_herolist().values() if slug), key=len, reverse=True)
    # Regex to parse KV lines: "KEY"\t\t"VALUE"
    _KV = re.compile(r'^"([^"]+)"\s+"([^"]*)"')
    with open(p, encoding='utf-8') as f:
        for line in f:
            m = _KV.match(line.strip())
            if not m:
                continue
            key, text = m.group(1), m.group(2).strip()
            if not key.startswith(prefix):
                continue
            rest = key[len(prefix):]  # e.g. "kez_kez_kazurai_katana_4" or "kez_3"
            # the longest hero slug the key starts with ("crystal_maiden", not "crystal": before 2026-12-27 no hero of two
            # words had its notes here); not a hero (items, general) = the first word, as before
            hero_slug = next((h for h in heroes if rest == h or rest.startswith(h + '_')), rest.split('_')[0])
            tail = rest[len(hero_slug):].strip('_')
            tail = re.sub(r'(?:^|_)info$', '', tail)
            tail = re.sub(r'(?:^|_)\d+$', '', tail)
            # an ability's own slug as the game writes it ("kez_kazurai_katana"); none = a note of the hero
            ability_slug = (tail if tail.startswith(hero_slug + '_') else f'{hero_slug}_{tail}') if tail else None
            text_norm = re.sub(r'\s+', ' ', text).lower().strip()
            # a set: the same text can belong to two abilities (7.37d Omniknight: Purification and Repel both "Mana
            # Cost increased from 80/95/110/125 to 90/105/120/135") — the last key won and the first row read as misplaced
            if text_norm:
                result.setdefault(hero_slug, {}).setdefault(text_norm, set()).add(ability_slug)
    return result


# ---------- LOOKUP TABLES ----------

def _load_itemlist():
    """Item id → (display_name, engine_slug). Loaded from
    /datafeed/itemlist (cached at data/itemlist.json)."""
    p = os.path.join(_HERE, 'data', 'itemlist.json')
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding='utf-8'))
    out = {}
    for it in d.get('result', {}).get('data', {}).get('itemabilities', []):
        out[it['id']] = (it.get('name_loc') or it.get('name'),
                         (it.get('name') or '').replace('item_', ''))
    return out


def _load_herolist():
    """Hero id → (display_name, engine_slug)."""
    p = os.path.join(_HERE, 'data', 'herolist.json')
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding='utf-8'))
    out = {}
    for h in d.get('result', {}).get('data', {}).get('heroes', []):
        out[h['id']] = (h.get('name_loc') or h.get('name'),
                        (h.get('name') or '').replace('npc_dota_hero_', ''))
    return out


def _load_abilities():
    """Ability id → (display_name, engine_slug). Loaded from
    data/abilities_by_id.json which is fetched per-hero from
    /datafeed/herodata?hero_id=X. Regenerate via:

        python -c "from generate_patch_code_v2 import _refresh_abilities; _refresh_abilities()"
    """
    p = os.path.join(_HERE, 'data', 'abilities_by_id.json')
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding='utf-8'))
    out = {}
    for aid_str, meta in d.items():
        aid = int(aid_str)
        out[aid] = (meta.get('dname'), meta.get('slug'))
    out.update({aid: v for aid, v in _abilities_from_snapshot().items() if aid not in out})
    return out


def _abilities_from_snapshot():
    """Ability ids the herodata file does not know yet (a new patch's new abilities: 7.42 printed
    "ability_1921" for Lycan's Pack Hunter): id -> (name, slug) from the newest snapshot's ability_ids.json
    and the names in data/abilities_slim.json."""
    slim_p = os.path.join(_HERE, 'data', 'abilities_slim.json')
    stats = os.path.join(_HERE, 'data', 'stats')
    if not os.path.exists(slim_p) or not os.path.isdir(stats):
        return {}
    import sys
    if _HERE not in sys.path:
        sys.path.insert(0, _HERE)
    from patch.meta import latest_stats_version
    ids_p = os.path.join(stats, latest_stats_version(), 'ability_ids.json')
    if not os.path.exists(ids_p):
        return {}
    slim = json.load(open(slim_p, encoding='utf-8'))
    out = {}
    for aid_str, slug in json.load(open(ids_p, encoding='utf-8')).items():
        name = (slim.get(slug) or {}).get('dname')
        if name and aid_str.isdigit():
            out[int(aid_str)] = (name, slug)
    return out


ITEMS = _load_itemlist()
HEROES = _load_herolist()
ABILS = _load_abilities()


def _load_creep_abilities():
    """npc slug → [ability slugs] (from data/creep_abilities.json)."""
    p = os.path.join(_HERE, 'data', 'creep_abilities.json')
    if not os.path.exists(p):
        return {}
    return json.load(open(p, encoding='utf-8'))


def _load_abilities_slim():
    """ability slug → {'dname': ...} (from data/abilities_slim.json)."""
    p = os.path.join(_HERE, 'data', 'abilities_slim.json')
    if not os.path.exists(p):
        return {}
    return json.load(open(p, encoding='utf-8'))


CREEP_ABILS = _load_creep_abilities()
ABILS_SLIM = _load_abilities_slim()

# Section order used when emitting the scaffold.
# Neither the datafeed JSON key order nor patchnotes_english.txt reliably
# encodes the official patch-page ordering — Valve's internal order can differ
# from what dota2.com displays. After generation, reorder sections manually
# to match the official page if needed.
_CANONICAL_SECTION_ORDER = [
    'general_notes',
    'neutral_creeps',
    'items',
    'neutral_items',
    'heroes',
]


# ---------- TAG HEURISTICS ----------

def _strip_html(s):
    """Drop HTML markup so heuristics see only the plain text."""
    return re.sub(r'<[^>]+>', '', s or '')
