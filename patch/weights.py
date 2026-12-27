"""Row scoring for the dynamics widget "Weights" mode — two scales per (entity, patch).

  w  (net balance)  = Σ weight(type) × direction × magnitude     signed
  v  (volume)       = Σ weight(type) × magnitude                 unsigned, reworks included

  heroes     — since 2026-12-27 a hero's buff / nerf / new / del row is sized by patch/hero_row_size.py: how unusual
               the step is among all Valve's steps of that type. J, weight, magnitude, context and priority below
               size the rows of units and items, and the volume of reworks.
  type       — characteristic class of the row (ordered regex table, first match wins).
               Matched against the PARAMETRIC part of the row (text before the first verb
               increased/decreased/rescaled/…), then against the whole row as a fallback —
               so "Cooldown decreased … dispels …" is cooldown, not bkb_pierce.
  J          — signal J (exchange rate from Valve's own buff<->nerf compensations, 3 865 pairs):
               value of +1% of a type. For rows with % badges the value is
               u[type] × mean|%| / 20 — this REPLACES weight × magnitude there (24 types).
               Hero mana costs at 0.35 of J (MANA_COST_F, audit 2026-11-10/11); a mixed rescale (some
               levels up, some down) is sized by its net change, at least half the max-rank step.
  weight     — data/rules/valve_weights.json "final" (consensus shrunk towards `other`
               when fewer than 3 signals back the type: w = other + (raw − other) × n/3).
  direction  — +1 buff, −1 nerf, ±0.5 new/del (only when it is the row's sole tag),
               0 rework/misc/qol.
  magnitude  — HYBRID. Hero base-stat rows (GENERAL block): |delta| / typical Valve step
               for that stat (signal F: MS 5, base damage 3, stats 2, armor 1, …), so
               "Base Armor -1" is 1.0 for every hero. Other rows: mean |%| over the row's
               badges (0% included; "Recipe … Total cost …" -> total only) divided by the
               type's typical |%| (signal C medians), so a typical change is 1.0. Cap 3.
               Rows without a % badge count as 1.0.
  items      — rows that move GOLD are scored in gold: a priced stat changed / added / removed
               ("+0.8 -> +0.6 mana regen", property pane "+20 Strength" DEL, "Provides +8
               Agility"), the total cost (li row or components panel), an active's mana cost
               (|Δmana| × gold per max mana) and a Damage Block passive (priced like Vanguard's).
               Prices: every item stat per version (signal A v2, tools/fit_item_prices.py ->
               data/rules/item_stat_prices.json). net = 0.6 × sign × 5 × gold / item cost
               (mean of the cost before and after the patch), linear so an item's rows add up to
               Δ(stat value − cost). Other item rows (actives, cooldowns) use the hero formula.
  context    — multiplier by where the row lives (data/rules/valve_weights.json "context"):
               ultimate 1.3, basic ability/innate/scepter/base stat/item 1.0, shard 0.9,
               facet 0.8, talent 10/15/20/25 = 0.5/0.6/0.7/0.8.
  priority   — basic abilities are further scaled 0.7–1.3 by how pros skill them (share of the
               first 10 skill points in the pro match database, in the 21 days before the patch when
               there are enough games, else over the last year; data/rules/ability_priority.json).
  talents    — "Level N Talent: A replaced with B" (REWORK) gets a DIRECTION from signal K when
               known (data/rules/talent_tiers.json): measured shift of the pro pick share of the
               slot against the unchanged sibling (20 points = 1.0), else LEVEL MOVES — the new
               talent came from another level: earlier = buff, later = nerf (0.5 x weight per
               step); the tier total is split between its rows. Unknown -> net 0.
  volume     — buff/nerf/new/del rows: weight × magnitude; rework rows: weight × 1.0
               (a rework is a big, sign-less decision); misc/qol: 0.

Decisions 2026-09-16 (the owner): two scales (net + volume), hybrid magnitude.
"""
import json as _json
import math as _math
import os as _os
import re as _re

from .hero_row_size import row_size as _hero_row_size

_HERE = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_WJ = _json.load(open(_os.path.join(_HERE, "data", "rules", "valve_weights.json"), encoding="utf-8"))
_W = _WJ["final"]

# Parametric categories — first match wins. Ordered: specific before generic.
CAT = [
    ("cooldown", r"cooldown|\bcd\b|charge restore|recharge|restore time"),
    ("mana_cost", r"mana cost|manacost|costs? \d+ mana|mana per"),
    ("cast_range", r"cast range"),
    ("cast_point", r"cast point|cast time|cast speed|backswing|attack point|animation|\bdelay\b"),
    ("stun", r"stun|bash|knockback|taunt"),
    ("silence", r"silence|\bhex\b|\broot|disarm|mute|leash"),
    ("slow_res", r"slow resist"), ("slow", r"slow"), ("status_res", r"status resist"),
    ("spell_amp", r"spell amp|spell damage amp"),
    ("attack_speed", r"attack speed|base attack time|\bbat\b|attack rate|attack interval"),
    ("turn_rate", r"\bturn rate|\bturn speed"),   # before move_speed: "Turn Speed" ties with "speed"
    ("projectile", r"\b(projectile|missile|bolt|arrow|orb|spear|shard|dagger|blade|glaive|axe|hook|ball|wave|dart|rocket|shot|throw|toss|flight|travel) speed|projectile|missile"),
    ("move_speed", r"movement speed|move speed|movespeed|movement|\bms\b|\bspeed\b"),
    ("evasion", r"evasion|dodge|backtrack|miss chance"),
    ("magic_res", r"magic resist|magical resist|spell block"),
    ("armor", r"armor|corruption|damage block|\bblock\b"), ("crit", r"crit"),
    ("lifesteal", r"lifesteal|life steal"),
    ("health", r"health|\bhp\b|regen|\bheal|healing"), ("mana", r"\bmana\b|\bmp\b"),
    # "Leash pull strength growth" (Dazzle 7.38c) is the leash, not the Strength attribute
    ("stats", r"(?<!pull )(?<!push )(?<!slow )(?<!effect )strength|agility|intelligence|all stats|attribute"),
    ("base_damage", r"base damage|attack damage|damage at level"),
    ("charges", r"charge|stack|max attacks|attacks to"),
    ("gold_xp", r"gold|bounty|experience|\bxp\b"), ("respawn", r"respawn|reincarnat"),
    # "Trap vision radius" / "Vision and True Sight radius" is vision, not the radius of an effect (audit 2026-11-10)
    ("vision", r"vision(?:[\w ]*?(?:radius|range))?|sight|reveal"),
    ("cost", r"recipe cost|total cost|(?<!health )\bcost\b|price"),   # a spell's health cost = health
    ("damage", r"damage|dmg|dps|burn|cleave"),
    ("duration", r"duration|\btime\b|lasts|linger|channel"),
    ("range", r"radius|range|distance|\baoe\b|\barea\b|width|length"),
    ("bkb_pierce", r"pierce|debuff immun|spell immun|magic immun|dispel"),
    ("chance", r"chance|probability"),
]
_CAT = [(c, _re.compile(p, _re.I)) for c, p in CAT]
_TAGS_RE = _re.compile(r"<[^>]+>")
_QUAL_RE = _re.compile(r"\s+(?:on|when|while|against|per|for|to|in|with|during|after|vs\.?)\s+", _re.I)
_VERB_RE = _re.compile(r"\b(increased|decreased|reduced|improved|rescaled|changed|lowered|raised|"
                       r"replaced|now|no longer|removed|added)\b", _re.I)
_PCT_CLS_RE = _re.compile(r'class="badge (buff|nerf|neutral)\d*(?: rng-start)?">([+\-−]?\d+(?:\.\d+)?)%<')
_MID_RE = _re.compile(r'data-mid="([^"]*)"')          # the levels badges.b() folds into "…"
_MID_PCT_RE = _re.compile(r"(buff|nerf|neutral):([+\-−]?\d+(?:\.\d+)?)%")
_OVERALL_RE = _re.compile(r'data-overall="(buff|nerf)"')


def _row_pcts(text, badge_html):
    """|%| values that define the row's size (review F.6): for per-level rows take the badge
    at the level b() used for the DIRECTION — the last non-zero level (max rank) when its
    direction agrees with the row's overall tag; when b() flipped the tag by the average
    (front-/back-loaded, early-game cut, flatten) use all levels. Recipe+total -> total;
    recipe with the total unchanged -> recipe."""
    html = badge_html or ""
    mid = _MID_RE.search(html)
    if mid:                                  # by its place: a first or last level may have no % ("+5" from 0)
        shown = (_PCT_CLS_RE.findall(html[:mid.start()]) + _MID_PCT_RE.findall(mid.group(1))
                 + _PCT_CLS_RE.findall(html[mid.end():]))
    else:
        shown = _PCT_CLS_RE.findall(html)
    found = [(c, abs(float(v.replace("−", "-")))) for c, v in shown]
    if not found:
        return []
    if len(found) >= 2 and _re.search(r"total cost", _plain(text), _re.I):
        # "-9% / 0%" (recipe changed, total unchanged — owner 2026-10-05): the grey total is not the size
        if _re.search(r"total cost unchanged", _plain(text), _re.I):
            return [found[0][1]]
        return [found[-1][1]]
    pcts = [v for _, v in found]
    if len(found) >= 2:
        overall = _OVERALL_RE.search(badge_html or "")
        last = next(((c, v) for c, v in reversed(found) if c != "neutral"), None)
        if last and overall and last[0] == overall.group(1):
            pcts = [last[1]]
    if {c for c, _ in found} >= {"buff", "nerf"}:
        # Mixed rescale (audit 2026-11-10, Tiny "Movement Speed Bonus 10/20/30 -> 15": +50/-25/-50 scored by the
        # max rank -50% = -2.64): some levels gained, others lost, so the size is the NET change over the levels,
        # never less than half the max-rank step (blind judges: 1.27x over-rated -> 1.03x)
        signed = [v if c == "buff" else (-v if c == "nerf" else 0.0) for c, v in found]
        return [max(abs(sum(signed) / len(signed)), MIXED_MIN_SHARE * max(pcts))]
    return pcts


MIXED_MIN_SHARE = 0.5
_DIR = {"buff": 1.0, "nerf": -1.0}


def _plain(text):
    return _TAGS_RE.sub(" ", text or "")


def classify(text):
    t = _plain(text)
    m = _re.search(r"replaced with (.*)$", t, _re.I)
    if m:                                    # talent/ability swap: the NEW effect is what exists now
        t = m.group(1)
    head = t
    m = _VERB_RE.search(t)
    if m and m.start() > 0:
        head = t[:m.start()]
    # The parameter name is "<qualifiers> <measured thing>": drop trailing "on/when/against/
    # per/for …" clauses and take the LAST matching category in what is left, so
    # "Movement speed bonus duration" is duration and "Keen Eye disable duration on taking
    # damage" is duration, not damage.
    head = _QUAL_RE.split(head, 1)[0]
    best = None                                  # (category, match end); ties -> earlier in CAT
    for c, rx in _CAT:
        mm = None
        for mm in rx.finditer(head):
            pass
        if mm and (best is None or mm.end() > best[1]):
            best = (c, mm.end())
    if best:
        return best[0]
    return next((c for c, rx in _CAT if rx.search(t)), "other")


def weight_of(kind):
    return _W.get(kind, _W["other"])


_STEP = _WJ.get("typical_step", {})
_TPCT = _WJ.get("typical_pct", {})
_CTX = _WJ.get("context", {})
MAG_CAP_NORM = float(_WJ.get("magnitude_cap", 3.0))
# hero GENERAL rows -> which typical step applies (order matters)
BASE_STAT_RE = [
    ("stats_gain", r"(strength|agility|intelligence)\s+gain"),
    ("stats", r"strength|agility|intelligence"),
    ("health_regen", r"health regen"), ("mana_regen", r"mana regen"),
    ("bat", r"base attack time|\bbat\b"), ("attack_speed", r"attack speed"),
    ("attack_range", r"attack range"), ("projectile", r"projectile"),
    ("magic_res", r"magic resist"), ("turn_rate", r"turn rate"), ("vision", r"vision"),
    ("move_speed", r"movement speed|move speed"), ("base_damage", r"damage"),
    ("armor", r"armor"), ("health", r"health"), ("mana", r"mana"),
]
_BASE_STAT = [(k, _re.compile(rx, _re.I)) for k, rx in BASE_STAT_RE]
_FROMTO_RE = _re.compile(r"from\s+(-?\d+(?:\.\d+)?)\S*\s+to\s+(-?\d+(?:\.\d+)?)", _re.I)
_BYN_RE = _re.compile(r"\bby\s+(-?\d+(?:\.\d+)?)", _re.I)
_ULT_CACHE = {}
try:
    _PRIO_FILE = _json.load(open(_os.path.join(_HERE, "data", "rules", "ability_priority.json"), encoding="utf-8"))
except OSError:
    _PRIO_FILE = {}
_PRIO = _PRIO_FILE.get("abilities", {})
_PRIO_BY_PATCH = _PRIO_FILE.get("by_patch", {})


def ability_priority(slug, version=None):
    """Skill-priority multiplier of a basic ability: how pros skilled it in the 21 days before `version`
    (by_patch, 7.35c+), else over the last year, else 1.0 (data/rules/ability_priority.json)."""
    hit = (_PRIO_BY_PATCH.get(version or "") or {}).get(slug or "") or _PRIO.get(slug or "")
    return hit["mult"] if hit else 1.0


def ultimates():
    """Engine slugs of every ultimate in the latest KV snapshot (data/stats/<latest>/heroes)."""
    if _ULT_CACHE:
        return _ULT_CACHE["set"]
    import glob as _glob
    from .meta import latest_stats_version
    out = set()
    for f in _glob.glob(_os.path.join(_HERE, "data", "stats", latest_stats_version(), "heroes", "*.txt")):
        t = open(f, encoding="utf-8", errors="replace").read()
        for m in _re.finditer(r'"([a-z_0-9]+)"\s*\{(?:[^{}]|\{[^{}]*\})*?"AbilityType"\s*"(?:DOTA_)?ABILITY_TYPE_ULTIMATE"', t):
            out.add(m.group(1))
    _ULT_CACHE["set"] = out
    return out


def context_multiplier(ctx):
    if not ctx:
        return 1.0
    if ctx.get("kind") == "item":
        return _CTX.get("item", 1.0)
    if ctx.get("talent"):
        return _CTX.get(f"talent{ctx['talent']}", 1.0)
    if ctx.get("base_stat"):
        return _CTX.get("base_stat", 1.0)
    if ctx.get("facet"):
        return _CTX.get("facet", 1.0)
    if ctx.get("shard"):
        return _CTX.get("shard", 1.0)
    if ctx.get("scepter"):
        return _CTX.get("scepter", 1.0)
    if ctx.get("innate"):
        return _CTX.get("innate", 1.0)
    if ctx.get("ability") and ctx["ability"] in ultimates():
        return _CTX.get("ultimate", 1.0)
    # basic ability: how central it is in the hero's kit, from how pros skill it
    # (data/rules/ability_priority.json, tools/fetch_skill_priority.py): maxed-first ~1.2,
    # value point ~0.7, unknown 1.0; the patch's own table when the match database has one.
    return _CTX.get("ability", 1.0) * ability_priority(ctx.get("ability"), ctx.get("version"))


def _base_stat_magnitude(text):
    """Hero GENERAL row: |delta| / typical Valve step (signal F). None if unparsable."""
    t = _plain(text)
    key = next((k for k, rx in _BASE_STAT if rx.search(t)), None)
    step = _STEP.get(key) if key else None
    if not step:
        return None
    m = _FROMTO_RE.search(t)
    if m:
        delta = abs(float(m.group(2)) - float(m.group(1)))
    else:
        m = _BYN_RE.search(t)
        if not m:
            return None
        delta = abs(float(m.group(1)))
    return delta / step


# ---- items: gold scale (review E.6; every stat priced 2026-09-25) --------------------------
# Every item stat has a gold price per patch version (signal A v2, tools/fit_item_prices.py ->
# data/rules/item_stat_prices.json; %-stats per 1 %). An item row that changes a priced stat, the
# item's cost, a mana cost, or adds / removes a stat or a stat-like passive (Damage Block) is scored
# by the GOLD it moves: net = 0.6 x 5 x gold / item cost, linear, so the rows of one item add up to
# Δ(stat value − cost). Rows without a price fall back to the hero formula / NEW-DEL card weight.
_PRICE_FILE = _json.load(open(_os.path.join(_HERE, "data", "rules", "item_stat_prices.json"),
                              encoding="utf-8"))
_PRICES = _PRICE_FILE["versions"]
_REF_COST = _PRICE_FILE.get("ref_cost", {})
_BLOCK = _PRICE_FILE.get("damage_block", {})
_NOT_FOR_SALE = _PRICE_FILE.get("not_for_sale", {})   # {version where the list changes: [slugs]}
# A priced row names ONLY the stat the item grants ("Agility bonus", "Bonus Damage", "Mana Regen").
# Rows about an active / aura / debuff ("Glimmer Bonus Movement Speed", "Dominated Creep movement
# speed", "Arctic Blast damage", "Corrosion armor reduction") are not the item's stat line and fall
# back to the hero formula — pricing them in gold scored a creep's move speed as the item's.
_ITEM_STAT_RE = [  # stat as written in notes / property panes -> priced stat (first full match)
    ("all_stats", r"all (?:stats|attributes)"),
    ("primary_attribute", r"primary (?:stat|attribute)"),
    ("strength", r"strength"), ("agility", r"agility"), ("intelligence", r"intelligence|int"),
    ("restoration_amp", r"health restoration|restoration amp(?:lification)?"
                        r"|health (?:regen(?:eration)? )?and lifesteal amp(?:lification)?"),
    ("mana_regen_amp", r"mana regen(?:eration)? amp(?:lification)?"),
    ("spell_lifesteal_amp", r"spell lifesteal amp(?:lification)?"),
    ("max_health_regen_pct", r"max(?:imum)? health regen(?:eration)?"),
    ("health_regen", r"health regen(?:eration)?|hp regen(?:eration)?"),
    ("mana_regen", r"mana regen(?:eration)?"),
    ("spell_lifesteal", r"spell lifesteal"), ("lifesteal", r"lifesteal"),
    ("spell_amp", r"spell amp(?:lification)?"), ("magic_res", r"magic(?:al)? resist(?:ance)?"),
    ("status_res", r"status resist(?:ance)?"), ("slow_res", r"slow resist(?:ance)?"),
    ("evasion", r"evasion"), ("attack_speed_pct", r"base attack speed"),
    ("attack_speed", r"attack speed"), ("armor", r"armor"), ("cast_range", r"cast range"),
    ("attack_range", r"(?:melee |ranged )?attack range(?: \([^)]*\)| to (?:melee|ranged) heroes(?: only)?)?"),
    ("cooldown_reduction", r"cooldown reduction"),
    ("manacost_reduction", r"mana cost(?:/mana loss)? reduction"),
    ("aoe_bonus", r"aoe(?: radius)?(?: bonus| increase)?|area of effect(?: bonus)?"),
    ("cast_speed", r"cast speed"),
    ("move_speed", r"movement speed|move speed"),
    ("health", r"(?:max(?:imum)? )?health"), ("mana", r"(?:max(?:imum)? )?mana"),
    ("damage", r"(?:attack )?damage"),
]
_ITEM_STAT = [(k, _re.compile(r"^\s*(?:bonus\s+)?(?:" + rx + r")(?:\s+bonus)?\s*$", _re.I))
              for k, rx in _ITEM_STAT_RE]
_PCT_STATS = {"lifesteal", "spell_lifesteal", "spell_amp", "magic_res", "evasion", "status_res",
              "slow_res", "restoration_amp", "mana_regen_amp", "spell_lifesteal_amp",
              "cooldown_reduction", "manacost_reduction", "cast_speed", "max_health_regen_pct",
              "attack_speed_pct", "move_speed_pct"}
# boots' movement speed does not stack and is sold cheaper (Boots of Speed) -> its own price
_BOOTS = {"boots", "phase_boots", "power_treads", "arcane_boots", "tranquil_boots", "travel_boots",
          "travel_boots_2", "guardian_greaves", "boots_of_bearing"}
_STAT_FROMTO_RE = _re.compile(r"from\s+\+?(-?\d+(?:\.\d+)?)(%?)\S*\s+to\s+\+?(-?\d+(?:\.\d+)?)(%?)", _re.I)
_TOTAL_COST_RE = _re.compile(r"total cost[^.]*?from\s+(\d+)[\d/]*g?\s+to\s+(\d+)", _re.I)
_TOTAL_SAME_RE = _re.compile(r"total cost (?:is )?unchanged", _re.I)
_COST_HEAD_RE = _re.compile(r"^\s*(?:recipe\s+)?cost\s*$", _re.I)
_COST_FROMTO_RE = _re.compile(r"from\s+(\d+)g?\s+to\s+(\d+)", _re.I)
_AMOUNT_RE = _re.compile(r"^\s*\+?(-?\d+(?:\.\d+)?)(%?)\s+(.+?)\s*$")
_PROVIDES_RE = _re.compile(r"^\s*(?:(now (?:also )?provides?|provides?)|(no longer provides))\s+(.+?)"
                           r"(?:\s+instead of\s+(.+?))?\s*\.?\s*$", _re.I)
_AURA_PROVIDES_RE = _re.compile(r"^\s*[A-Z][\w' ]*?\s+(?:(now (?:also )?provides)|(no longer provides))"
                                r"\s+(.+?)\s*\.?\s*$", _re.I)
_MANA_COST_RE = _re.compile(r"mana ?cost(?!\s*(?:/|reduction))", _re.I)
_NOW_HAS_MANA_RE = _re.compile(r"now has an? (\d+) mana ?cost|now costs (\d+) mana", _re.I)
_BLOCK_RE = _re.compile(r"damage block", _re.I)
_BLOCK_NUM_RE = _re.compile(r"(\d+(?:\.\d+)?)% chance to block (\d+(?:\.\d+)?)(?: damage)?"
                            r"(?:[^.]*?(?:and|or) (\d+(?:\.\d+)?)(?: damage)? (?:on|for|from|against) ranged)?",
                            _re.I)
ITEM_GOLD_K = 10.0       # 10% of the item's value = 1.0 x W (blind-judge sweep 2026-09-26: plateau 7.5-15.6)
ITEM_GOLD_W = 0.6        # neutral weight so item rows sit on the hero scale (median type weight)
ITEM_ROW_CAP = 1.0       # one row at most "the whole item" (|gold| = cost); rows stay additive below it
ITEM_ABILITY_F = 0.6     # item rows WITHOUT a gold price (an active's duration, dispel…) x this: the active
                         # as half the item on the gold scale (0.2 x 0.5 x K x W); sweep plateau 0.45-0.75
_COST_CACHE = {}


_ORDER = []


def _versions_newest_first():
    if not _ORDER:
        from .meta import RELEASE_HISTORY
        _ORDER.extend(r["version"] for r in RELEASE_HISTORY)
    return _ORDER


def _prev_version(version):
    order = _versions_newest_first()
    i = order.index(version) if version in order else -1
    return order[i + 1] if 0 <= i < len(order) - 1 else None


def _item_cost(slug, version):
    """ItemCost from data/stats/<version>/items.json (or the nearest earlier snapshot)."""
    if version not in _COST_CACHE:
        order = _versions_newest_first()
        start = order.index(version) if version in order else 0
        table = {}
        for v in order[start:]:
            f = _os.path.join(_HERE, "data", "stats", v, "items.json")
            if _os.path.exists(f):
                table = _json.load(open(f, encoding="utf-8"))
                break
        _COST_CACHE[version] = table
    rec = _COST_CACHE[version].get("item_" + (slug or ""), {})
    return rec.get("ItemCost") or 0


def _for_sale(slug, version):
    """False for items with an ItemCost the shop does not sell (Roshan drops, neutral items)."""
    order = _versions_newest_first()
    start = order.index(version) if version in order else 0
    v = next((x for x in order[start:] if x in _NOT_FOR_SALE), None)
    return v is None or slug not in _NOT_FOR_SALE[v]


def _item_base_cost(slug, version):
    """Denominator of an item row: the mean of the item's cost before and after the patch (the
    rework of Heaven's Halberd 7.38 moved it 3500 -> 2600; its rows are measured against 3050).
    0 for items the shop does not sell."""
    if not _for_sale(slug, version):
        return 0
    new = _item_cost(slug, version)
    prev = _prev_version(version)
    old = _item_cost(slug, prev) if prev else 0
    if new and old:
        return (new + old) / 2.0
    return new or old


def _price(stat, version):
    order = _versions_newest_first()
    start = order.index(version) if version in order else 0
    for v in order[start:]:
        if v in _PRICES and stat in _PRICES[v]:
            return _PRICES[v][stat]
    return None


def _stat_key(name, is_pct, item):
    """Stat phrase of a patch note -> priced stat key, or None (unit must match: "+22% movement
    speed" is Yasha's %-speed, "+20 movement speed" Wind Lace's flat speed)."""
    stat = next((k for k, rx in _ITEM_STAT if rx.match(name)), None)
    if stat == "move_speed":
        stat = "move_speed_pct" if is_pct else ("boots_move_speed" if item in _BOOTS else "move_speed")
    if stat is None or (stat in _PCT_STATS) != bool(is_pct):
        return None
    return stat


def _stat_gold(stat, amount, version):
    p = _price(stat, version) if stat else None
    return None if p is None else amount * p


def _amount_list_gold(frag, item, version):
    """"+12 Health Regen, +6 Mana Regen, or +20 Damage" -> total gold, or None when any part is
    not a priced stat (no partial pricing)."""
    frag = frag.strip()
    whole = _AMOUNT_RE.match(frag)                 # "+25% Health and Lifesteal Amp" is ONE stat
    if whole:
        g = _stat_gold(_stat_key(whole.group(3), whole.group(2), item), abs(float(whole.group(1))), version)
        if g is not None:
            return g
    parts = [p for p in _re.split(r"\s*,\s*(?:or\s+|and\s+)?|\s+(?:and|or)\s+", frag) if p]
    if len(parts) < 2:
        return None
    total = 0.0
    for p in parts:
        m = _AMOUNT_RE.match(p)
        if not m:
            return None
        g = _stat_gold(_stat_key(m.group(3), m.group(2), item), abs(float(m.group(1))), version)
        if g is None:
            return None
        total += g
    return total


def _last_changed_delta(a, b):
    """Numbers of "A -> B" (per-level lists allowed): |Δ| at the last level that changed."""
    na = [float(x) for x in _NUM_RE.findall(a)]
    nb = [float(x) for x in _NUM_RE.findall(b)]
    if not na or not nb:
        return None
    n = max(len(na), len(nb))
    na, nb = (na + na[-1:] * n)[:n], (nb + nb[-1:] * n)[:n]
    return next(((y - x) for x, y in zip(reversed(na), reversed(nb)) if x != y), 0.0)


def _mana_cost_gold(t, version):
    """Mana cost of an item active, in gold: the mana saved per cast is worth the same amount of
    max mana (you need it in the pool when you press the button). Signed: cheaper = +."""
    if not _MANA_COST_RE.search(t):
        return None
    price = _price("mana", version)
    if price is None:
        return None
    m = _NOW_HAS_MANA_RE.search(t)
    if m:
        return -float(m.group(1) or m.group(2)) * price
    m = _ABS_FROMTO_RE.search(t, _MANA_COST_RE.search(t).start())   # the pair after "mana cost", not an earlier one
    if not m:
        return None
    d = _last_changed_delta(m.group(1), m.group(2))
    return None if d is None else -d * price


def _block_gold(t, tags, ctx):
    """A gained / lost Damage Block passive, priced like the block of Vanguard / Crimson Guard:
    chance x mean(melee, ranged block) x gold per blocked damage. Numbers from the row, else from
    the KV (previous version for a removed block)."""
    if not _BLOCK_RE.search(t) or not ({"new", "del"} & set(tags)):
        return None
    m = _BLOCK_NUM_RE.search(t)
    if m:
        melee = float(m.group(2))
        ranged = float(m.group(3)) if m.group(3) else melee
        value = float(m.group(1)) / 100.0 * (melee + ranged) / 2.0
    else:
        ver = ctx.get("version")
        if "del" in tags:
            ver = _prev_version(ver) or ver
        value = _BLOCK.get(ver, {}).get(ctx.get("item") or "")
        if not value:
            return None
    g = _stat_gold("damage_block", value, ctx.get("version"))
    if g is None:
        return None
    return -g if "del" in tags else g


def _stat_row_gold(t, tags, ctx):
    """Priced stat rows -> signed gold (more stat = +). None when not a priced stat line."""
    item, ver = ctx.get("item"), ctx.get("version")
    vm = _VERB_RE.search(t)
    m = _STAT_FROMTO_RE.search(t)
    if m and vm and vm.start() > 0:               # "<Stat> bonus <verb> from A to B"
        is_pct = bool(m.group(2) or m.group(4))
        stat = _stat_key(t[:vm.start()], is_pct, item)
        g = _stat_gold(stat, float(m.group(3)) - float(m.group(1)), ver)
        if g is not None:
            return g
    m = _PROVIDES_RE.match(t)
    instead = m.group(4) if m else None
    if not m and tags & {"new", "del"}:           # "Swiftness Aura now also provides +2.5 Health Regen"
        m = _AURA_PROVIDES_RE.match(t)
    if m:
        gained = _amount_list_gold(m.group(3), item, ver)
        if gained is None:
            return None
        if m.group(2):                            # no longer provides
            return -gained
        if instead:                               # "Now provides X instead of Y"
            lost = _amount_list_gold(instead, item, ver)
            return None if lost is None else gained - lost
        if tags & {"new", "del"}:
            return gained
        return None                               # a rework "Provides X" without the old side
    if tags & {"new", "del"}:                     # property pane side: "+20 Strength"
        g = _amount_list_gold(t, item, ver)
        if g is not None:
            return -g if "del" in tags else g
    return None


def _item_gold(text, tags, ctx):
    """Gold an item row moves, signed (+ = better for the holder), and the item cost it is measured
    against: (gold, cost) or None when the row has no price. Cost rows: "Total cost unchanged"
    (in the row or its inline note) = 0; "Total cost A -> B", a basic item's "Cost A -> B" and a
    lone "Recipe cost A -> B" are gold deltas. The delta comes from the row, not the KV snapshots (some
    items.json were pre-patch copies until tools/resync_snapshots.py, 2026-09-27)."""
    t = _plain(text).strip()
    ver = ctx.get("version")
    slug = ctx.get("item")
    cost = _item_base_cost(slug, ver)
    tags = set(tags or ())
    if _MANA_COST_RE.search(t):
        g = _mana_cost_gold(t, ver)
        ref = cost or _REF_COST.get(ver) or next(
            (_REF_COST[v] for v in _versions_newest_first() if _REF_COST.get(v)), None)
        return None if (g is None or not ref) else (g, ref)
    if not cost:
        return None
    if _TOTAL_SAME_RE.search(t):
        return 0.0, cost
    m = _TOTAL_COST_RE.search(t)
    if m:
        return float(m.group(1)) - float(m.group(2)), cost
    head = t
    vm = _VERB_RE.search(t)
    if vm and vm.start() > 0:
        head = t[:vm.start()]
    if _COST_HEAD_RE.match(head):
        m = _COST_FROMTO_RE.search(t)
        return None if not m else (float(m.group(1)) - float(m.group(2)), cost)
    g = _block_gold(t, tags, ctx)
    if g is None:
        g = _stat_row_gold(t, tags, ctx)
    return None if g is None else (g, cost)


def _load_adopt(name, key):
    try:
        return {v: {"games": x["games"], "n": x[key]} for v, x in _json.load(open(
            _os.path.join(_HERE, "data", "rules", name), encoding="utf-8"))["versions"].items()}
    except OSError:
        return {}


_ADOPT = {"item": _load_adopt("item_adoption.json", "items"), "hero": _load_adopt("hero_adoption.json", "heroes")}
# Signal R (2026-09-26): a REWORK row ("Passive: Corrosion. <new text>", a reworked hero ability) has no
# number to read its direction from; Valve's prices and follow-up patches do not tell it either
# (docs/weights.md "Reworks"). It gets the part of the Tier 1-2 pro adoption shift (the match database, 21 days
# before vs after; items: share of player-games that bought it, heroes: that played it) the entity's
# other rows do not explain. Fitted on the non-rework cells (first fit 2026-09-26: items 0.41 x net + 0.13,
# heroes 0.135 x net + 0.095; refit below).
# The unexplained shift is real, not noise: independent halves of the windows agree, rho 0.55 / 0.43.
# Refit 2026-11-11 (tools/fit_signal_r.py, Theil-Sen like the first fit, on the weights of the 2026-11-10/11 audit
# and 24 patches with 7.37 and 7.41): heroes n 597 rho 0.27, items n 219 rho 0.35. The old drift (0.095 / 0.127)
# came from the first 20 patches; on today's data the share shift of an unchanged entity is ~0, so the old drift
# pulled every hero rework ~0.7 toward a nerf. R never enters the cells it is fitted on: one pass is final.
# Heroes 2026-11-11 (later): share of drafts that PICKED OR BANNED the hero, not picks alone (a feared hero is
# banned, not picked): n 597 -> 730 cells, rho 0.27 -> 0.30.
ADOPT_FIT = {"item": {"slope": 0.211, "drift": 0.022, "noise": 0.21, "min_n": 30},
             "hero": {"slope": 0.235, "drift": 0.022, "noise": 0.41, "min_n": 20}}  # slope 2026-12-27; drift kept
ADOPT_SHRINK_N = 50          # n / (n + 50), n = harmonic mean of the before / after counts: the SMALLER
                             # side decides how much of the shift is trusted (7.38 had ~100 matches after)
ITEM_REWORK_CAP = 3.0        # cap of signal R for one entity per patch (items and heroes)


def rework_adoption_net(ctx, other_net):
    """Signal R: signed net of an item's / a hero's REWORK rows at the end of its block, or None
    (no match database window for the patch / too few buyers or games)."""
    ctx = ctx or {}
    kind = ctx.get("kind")
    fit = ADOPT_FIT.get(kind)
    a = fit and _ADOPT[kind].get(ctx.get("version") or "")
    rec = a and a["n"].get(ctx.get(kind) or "")
    if not rec:
        return None
    (g0, g1), (b0, b1) = a["games"], rec
    if b0 + b1 < fit["min_n"] or not g0 or not g1:
        return None
    d = _math.log(((b1 + 1) / g1) / ((b0 + 1) / g0))
    resid = d - (fit["slope"] * other_net + fit["drift"])
    resid = (1 if resid > 0 else -1) * max(abs(resid) - fit["noise"], 0.0)
    n = 2.0 / (1.0 / (b0 + 1) + 1.0 / (b1 + 1))
    score = resid / fit["slope"] * n / (n + ADOPT_SHRINK_N)
    return round(max(-ITEM_REWORK_CAP, min(ITEM_REWORK_CAP, score)), 3)


def _enchant_row_scores(text, tags, ctx):
    """(net, volume) of a priced enchantment row, scored like an item row (patch/enchant_gold.py), or None."""
    from .enchant_gold import clean_label, enchant_row_gold, stat_is_pct
    ver = ctx.get("version")

    def price_of(st):
        return _price(_stat_key(clean_label(st), stat_is_pct(st), None), ver)

    r = enchant_row_gold(_plain(text).strip(), ctx.get("enchant") or "", ver, price_of)
    if r is None:
        return None
    gold, cost = r
    mag = ITEM_GOLD_K * min(abs(gold) / cost, ITEM_ROW_CAP)
    if "buff" in tags or "nerf" in tags:
        d = _DIR["buff"] if "buff" in tags else _DIR["nerf"]
    else:
        d = 1.0 if gold > 0 else (-1.0 if gold < 0 else 0.0)
    return round(ITEM_GOLD_W * d * mag, 3), round(ITEM_GOLD_W * mag, 3)


def _item_gold_fraction(text, ctx, tags=("buff",)):
    """|gold| / item cost of an item row, or None when the row is not priced (back-compat API)."""
    r = _item_gold(text, tags, ctx)
    return None if r is None else abs(r[0]) / r[1]


def _item_row_scores(text, tags, ctx):
    """(net, volume) of a priced item row, or None. buff/nerf keep the page's direction; NEW/DEL
    and "X instead of Y" reworks take the sign of the gold."""
    r = _item_gold(text, tags, ctx)
    if r is None:
        return None
    gold, cost = r
    mag = ITEM_GOLD_K * min(abs(gold) / cost, ITEM_ROW_CAP)
    if "buff" in tags or "nerf" in tags:
        d = _DIR["buff"] if "buff" in tags else _DIR["nerf"]
    else:
        d = 1.0 if gold > 0 else (-1.0 if gold < 0 else 0.0)
    return round(ITEM_GOLD_W * d * mag, 3), round(ITEM_GOLD_W * mag, 3)


_J = _WJ.get("J", {}).get("u", {})       # signal J: value of +1% of the type (exchange rate)
J_PCT_UNIT = 20.0                        # a 20% change of a u=1 type = 1.0
# A spell's mana cost on signal J (1.35 per 1 %) was rated 1.98x of what two blind judges gave it next to the
# other rows (audit 2026-11-10, 35 rows; "Mana Cost 25 -> 0" +2.96, Timbersaw 7.41a +5.75 for two mana rows);
# x0.5 brings it to 1.18x and lifts agreement on both samples (0.245 -> 0.359 new, 0.446 -> 0.477 old judge).
# Items price mana costs in gold already (docs/weights.md "Mana costs — rule").
# 2026-11-11, x0.5 -> x0.35: pro drafts (1 012 hero cells, 27 patches, weights research) put mana cost as the one
# type the weights still over-rate; on the judge samples 0.35 gives 0.471 -> 0.506 new, 0.549 -> 0.550 old, and
# the class sits at 0.64x of the anchors (judges 0.73x). 0.25 / 0.1 rank no better and under-rate it.
MANA_COST_F = 0.35


_ABS_FROMTO_RE = _re.compile(r"from\s+([+\-\d./%s x]+?)\s+to\s+([+\-\d./%s x]+?)(?=[\s.,;)]|$)", _re.I)
_NUM_RE = _re.compile(r"-?\d+(?:\.\d+)?")


def _small_change_damp(text):
    """Absolute floor (agreement test 2026-09-17): a big % of a tiny number is still tiny.
    Seconds: |Δ| < 0.25 s -> x0.35, < 0.5 s -> x0.5, <= 1 s -> x0.6; and when both values are <= 2 s
    (a 1 s -> 2 s sub-ability cooldown, a 0.5 s -> 1 s linger) another x0.6 (2026-09-26: "Morph Replicate
    cooldown 1s -> 2s" was the heaviest hero row of all, -3.60; blind-judge mean rho 0.444 -> 0.486).
    Percentage points: |Δ| < 2 pp -> x0.5.
    Δ is taken at the LAST level whose value changed — the same level _row_pcts sizes the row by.
    (Taking the last level blindly damped "30/25/20/15s -> 24/21/18/15s" x0.35: max rank equal.)
    1.0 when not applicable."""
    m = _ABS_FROMTO_RE.search(_plain(text))
    if not m:
        return 1.0
    a, b = m.group(1), m.group(2)
    na = [float(x) for x in _NUM_RE.findall(a)]
    nb = [float(x) for x in _NUM_RE.findall(b)]
    if not na or not nb:
        return 1.0
    n = max(len(na), len(nb))
    na, nb = (na + na[-1:] * n)[:n], (nb + nb[-1:] * n)[:n]
    delta = next((abs(y - x) for x, y in zip(reversed(na), reversed(nb)) if x != y), 0.0)
    if a.rstrip().endswith("s") or b.rstrip().endswith("s"):
        d = 0.35 if delta < 0.25 else (0.5 if delta < 0.5 else (0.6 if delta <= 1.0 else 1.0))
        return d * (0.6 if max(max(na), max(nb)) <= 2.0 else 1.0)
    if "%" in a or "%" in b:
        return 0.5 if delta < 2 else 1.0
    return 1.0


COMPRESS = True


def _compress(x):
    """Soft ceiling for one row: up to 1.0 (a typical change) the value is linear, above it grows
    logarithmically — 1.5 -> 1.41, 2 -> 1.69, 3 -> 2.10, 6 -> 2.79. A halved niche parameter
    ("invisibility linger 2s -> 1s") no longer outweighs a real nerf of a core ability."""
    import math
    if not COMPRESS:
        return min(x, MAG_CAP_NORM)
    return x if x <= 1.0 else 1.0 + math.log(min(x, 6.0))


# Numbers that act on buildings, creeps, a sub-ability — not on the enemy heroes (x0.5;
# 2026-09-26: "Skeleton Building Damage penalty 25% -> 75%" scored -3.63; judge rho +0.007).
# Illusions only as the TARGET ("damage to illusions", "illusion vision penalty"): the hero's OWN illusions
# are the kit of Phantom Lancer, Terrorblade, Naga, Spectre (audit 2026-11-10: the class was rated 0.60x of
# what blind judges gave it; "Terrorblade Illusion Damage 30/40/50/60% -> 20/25/30/35%" weighed -1.03).
_NICHE_RE = _re.compile(r"building|structure|tower|sub-ability|creep|neutral|roshan"
                        r"|\b(?:to|against|vs\.?|on|by|from)\s+(?:enemy\s+|allied\s+|other\s+)?illusions?\b"
                        r"|illusion vision", _re.I)
NICHE_W = 0.5
# A buff/nerf row with no number at all ("can now be cast while channeling") was scored by the bare
# type weight — half of what a blind judge gives it next to numbered rows (2026-09-26, 115 such hero
# rows + 60 numbered anchors graded blind: rho 0.341 -> 0.465 at x2, plateau x2-2.25).
NUMBERLESS_W = 2.0


def _row_value(text, badge_html, kind, ctx):
    """Unsigned value of a buff/nerf row on the common scale (before context)."""
    v = _row_value_raw(text, badge_html, kind, ctx)
    if ctx and ctx.get("talent"):
        v *= TALENT_VALUE_F
    return v * NICHE_W if _NICHE_RE.search(_plain(text)) else v


# A talent's number changed ("Level 20 Talent: Crippling Fear DPS +20 -> +40"): its % is of the talent itself, not of
# the ability, so +100 % reads like a doubled spell. Both blind samples grade almost every such row 1 of 5 whatever
# its size (audit 2026-11-11, 25 + 12 rows), so there is nothing to rank them by the ability's value with; their
# level is lowered instead. Agreement rises steadily down to x0.35 (new 0.418 -> 0.476, old 0.486 -> 0.542 at x0.55);
# x0.6 sits between that and the mean-calibrated x0.85. SWAP rows (signal K) are not affected.
TALENT_VALUE_F = 0.6


def _row_value_raw(text, badge_html, kind, ctx):
    if ctx and ctx.get("base_stat"):
        m = _base_stat_magnitude(text)
        if m is not None:
            return weight_of(kind) * min(m, MAG_CAP_NORM)
    pcts = _row_pcts(text, badge_html)
    damp = _small_change_damp(text)
    if pcts and kind in _J:
        u = _J[kind] * (MANA_COST_F if kind == "mana_cost" else 1.0)
        return _compress(u * (sum(pcts) / len(pcts)) / J_PCT_UNIT) * damp
    if pcts:
        return weight_of(kind) * _compress((sum(pcts) / len(pcts)) / _TPCT.get(kind, 20.0)) * damp
    if not _re.search(r"\d", _plain(text)):
        return weight_of(kind) * NUMBERLESS_W    # "Toggling is no longer disabled by silence"
    return weight_of(kind)


try:
    _TTIERS = _json.load(open(_os.path.join(_HERE, "data", "rules", "talent_tiers.json"),
                              encoding="utf-8"))["tiers"]
except OSError:
    _TTIERS = {}
TALENT_SHIFT_UNIT = 0.2      # a 20-point move of the pro pick share against the sibling = 1.0
TALENT_MOVE_STEP = 0.5       # one level step (5 hero levels) earlier/later, in units of the type weight


# ---- SWAP value signal (owner 2026-09-26: "not only picks, the values too") ----
# Valve gives ~1.43x of the same effect per talent level step (5 hero levels): generic ladders
# HP 200/325/450/600, STR 8/14/20/35 ... (data/rules/talent_norms.json). So a talent's size and its
# level trade at that rate: "+250 Shuriken Toss Damage" at 25 -> "+190" at 20 is one step earlier
# (+1) but 24% smaller (log 0.76 / log 1.43 = -0.77): +0.23 steps, a slight buff of that effect.
try:
    _TNORM = _json.load(open(_os.path.join(_HERE, "data", "rules", "talent_norms.json"), encoding="utf-8"))
except OSError:
    _TNORM = {"step_ratio": 1.43, "norms": {}}
# the whole effect text (numbers stripped) of a GENERIC talent -> its stat in the norms table
_GENERIC_TALENT = {
    "strength": "strength", "agility": "agility", "intelligence": "intelligence", "all attributes": "all_stats",
    "all stats": "all_stats", "armor": "armor", "damage": "attack_damage", "attack damage": "attack_damage",
    "attack speed": "attack_speed", "attack range": "attack_range", "cast range": "cast_range", "health": "hp",
    "hp": "hp", "max health": "hp", "mana": "mp", "health regen": "hp_regen", "hp regen": "hp_regen",
    "movement speed": "movement_speed", "move speed": "movement_speed", "magic resistance": "magic_resistance",
    "spell amplification": "spell_amplify", "spell amp": "spell_amplify", "evasion": "evasion",
    "lifesteal": "lifesteal", "cooldown reduction": "cooldown_reduction", "status resistance": "status_resistance",
    "gold/min": "gold_income", "gpm": "gold_income", "xp gain": "exp_boost", "night vision": "night_vision",
    "cleave": "cleave", "spell lifesteal": "spell_lifesteal",
}
_T_NUM_RE = _re.compile(r"[-+]?\d+(?:\.\d+)?")
_T_ROW_RE = _re.compile(r'W\(li\("Level (10|15|20|25)(?: Talent)?:?\s+((?:[^"\\]|\\.)*?)\s+replaced (?:with|by)\s+((?:[^"\\]|\\.)*)"')
_T_HERO_RE = _re.compile(r'hero_header\("([^"]+)"')
_TROWS = None


def _effect_key(text):
    t = _T_NUM_RE.sub(" ", _plain(text).lower())
    t = _re.sub(r"(?<![a-z])s(?![a-z])|[%+]|\btalent\b", " ", t)       # "-10s" leaves a lone "s"
    return " ".join(t.split()).strip(" .:")


def _effect_num(text):
    m = _T_NUM_RE.search(_plain(text))
    return abs(float(m.group())) if m and float(m.group()) else None


def _talent_rows():
    """(version, hero) -> [(level, old text, new text)] of every "Level N Talent: A replaced with B"
    row in content/p*.py, read once — a row's value needs the OTHER rows of its hero (a moved effect)."""
    global _TROWS
    if _TROWS is None:
        from patch.images import HERO_SLUG
        _TROWS = {}
        folder = _os.path.join(_HERE, "content")
        for f in sorted(_os.listdir(folder)):
            m = _re.match(r"p(\d)(\d\d)([a-z]?)\.py$", f)
            if not m:
                continue
            ver = f"{m.group(1)}.{m.group(2)}{m.group(3)}"
            hero = None
            for line in open(_os.path.join(folder, f), encoding="utf-8"):
                h = _T_HERO_RE.search(line)
                if h:
                    name = h.group(1)
                    hero = HERO_SLUG.get(name, name.lower().replace(" ", "_").replace("'", "").replace("-", ""))
                r = _T_ROW_RE.search(line)
                if r and hero:
                    _TROWS.setdefault((ver, hero), []).append((int(r.group(1)), r.group(2), r.group(3)))
    return _TROWS


def _norm_steps(text, level):
    stat = _GENERIC_TALENT.get(_effect_key(text))
    norm = (_TNORM["norms"].get(stat) or {}).get(str(level)) if stat else None
    n = _effect_num(text)
    return _math.log(n / norm) / _math.log(_TNORM["step_ratio"]) if norm and n else None


def talent_value_steps(version, hero, level, text):
    """Value of a "Level N Talent: A replaced with B" row in level steps (+ = buff), or None:
    1. B is an effect that was at ANOTHER level in this patch (another row's A): the level move plus
       the size change at Valve's rate (above);
    2. A and B are both generic talents (+HP, +Armor ...): each against Valve's usual size at level N."""
    m = _re.search(r"replaced (?:with|by)\s+(.*)$", _plain(text), _re.I)
    if not m:
        return None
    new = m.group(1)
    old = _re.sub(r"^\s*Level \d+(?: Talent)?:?\s*|\s+replaced (?:with|by)\s+.*$", "", _plain(text), flags=_re.I)
    key = _effect_key(new)
    for lvl, o_old, _o_new in _talent_rows().get((version, hero), []):
        if lvl != level and key and _effect_key(o_old) == key:
            steps = (lvl - level) / 5
            a, b = _effect_num(new), _effect_num(o_old)
            if a and b:
                steps += _math.log(a / b) / _math.log(_TNORM["step_ratio"])
            return max(-2.0, min(2.0, steps))            # a unit change ("+2" -> "+400") must not explode
    a, b = _norm_steps(new, level), _norm_steps(old, level)
    return a - b if a is not None and b is not None else None


def _talent_tier_net(ctx, cm, text=""):
    """Signal K for a "Level N Talent: A replaced with B" row -> signed net or None.
    1. measured: shift of the pro pick share of the slot against the UNCHANGED sibling
       (single-side replacements, >= 30 picks before and after);
    2. VALUE (talent_value_steps): a moved effect's level + size, or generic sizes vs Valve's norm;
       with a measured shift both count half;
    3. else inferred from LEVEL MOVES: a new talent that came from another level with the same
       meaning — earlier = buff of that effect, later = nerf (0.5 x type weight per level step).
    The measured tier total is split between the tier's rows (1 or 2 replaced sides)."""
    if not ctx or not ctx.get("talent") or not ctx.get("hero"):
        return None
    rec = _TTIERS.get(f"{ctx.get('version')}|{ctx['hero']}|{ctx['talent']}") or {}
    k = max(1, rec.get("changed", 1))
    steps = talent_value_steps(ctx.get("version"), ctx["hero"], ctx["talent"], text) if text else None
    value = (max(-1.5, min(1.5, steps * TALENT_MOVE_STEP * weight_of(classify(text)))) * cm
             if steps is not None else None)
    if "share_delta" in rec:
        d = rec["share_delta"]
        measured = (1 if d > 0 else -1) * min(abs(d) / TALENT_SHIFT_UNIT, MAG_CAP_NORM) * weight_of("other") * cm / k
        return measured if value is None else 0.5 * measured + 0.5 * value
    if value is not None:
        return value
    if rec.get("moves"):
        tot = sum(m["steps"] * TALENT_MOVE_STEP * weight_of(m["type"]) for m in rec["moves"])
        return max(-1.5, min(1.5, tot)) * cm / k
    return None


def row_scores(text, tags, badge_html="", ctx=None):
    """(net, volume) of one row; both 0.0 when the row is not scorable."""
    net, vol = _row_scores(text, tags, badge_html, ctx)
    # an item's first patch: nothing was weaker before it — 0 net, only volume (mirror of an item
    # leaving the game; owner 2026-09-27)
    if net and tags == {"new"} and _item_debut(ctx):
        return 0.0, vol
    m = neutral_use_multiplier(ctx)
    if m != 1.0:
        return round(net * m, 3), round(vol * m, 3)
    return net, vol


# ---- How often pros use a neutral artifact / enchantment (owner 2026-11-26) ----
# The owner weighs a change by how often the thing is used. data/rules/neutral_pick_share.json
# (tools/build_neutral_share.py): the pick share against the patch's mean share of its kind. A change to an
# enchantment a third of heroes take (Mystical, Quickened) moves the game more than one to an enchantment
# nobody takes (Hulking 7.42). Multiplier = sqrt(ratio) within [0.5, 2], pulled toward 1 on small samples.
NEUTRAL_USE_POW = 0.5
NEUTRAL_USE_MIN, NEUTRAL_USE_MAX = 0.5, 2.0
NEUTRAL_USE_SHRINK_N = 200      # hero-games: at n = 200 half of the step is trusted
try:
    _NEUTRAL_SHARE = _json.load(open(_os.path.join(_HERE, "data", "rules", "neutral_pick_share.json"),
                                     encoding="utf-8"))["versions"]
except OSError:
    _NEUTRAL_SHARE = {}
_LETTER_RE = _re.compile(r"[a-z]+$")


def _share_rec(ver):
    """The share data a version is covered by: its own, else its base patch (the source merges 7.38b into 7.38)."""
    return _NEUTRAL_SHARE.get(ver) or _NEUTRAL_SHARE.get(_LETTER_RE.sub("", ver)) if ver else None


def _neutral_share(table, key, ver):
    """Share BEFORE the change (the previous patch's data), so a buff is not counted twice through the extra picks
    it brings (Fable 5.2 review 2026-11-26: Vampiric 7.38b was halved by its own after-nerf share); the patch's own
    data only for a thing the previous patch's data does not have (new in the pool, first patch with data)."""
    prev = _share_rec(_prev_version(ver))
    hit = prev and prev[table].get(key)
    if hit:
        return hit
    cur = _share_rec(ver)
    return cur and cur[table].get(key)


def neutral_use_multiplier(ctx):
    """x of a neutral artifact's / enchantment's row by how often pros pick it in that patch; 1.0 when unknown."""
    if not ctx:
        return 1.0
    if ctx.get("kind") == "enchant":
        table, key = "enchants", (ctx.get("enchant") or "").lower().replace("-", "_").replace(" ", "_")
    elif ctx.get("kind") == "item" and ctx.get("neutral"):
        table, key = "items", ctx.get("item") or ""
    else:
        return 1.0
    hit = _neutral_share(table, key, ctx.get("version") or "")
    if not hit:
        return 1.0
    raw = min(NEUTRAL_USE_MAX, max(NEUTRAL_USE_MIN, max(hit["ratio"], 1e-9) ** NEUTRAL_USE_POW))
    n = hit["n"]
    return round(1.0 + (raw - 1.0) * n / (n + NEUTRAL_USE_SHRINK_N), 3)


def _row_scores(text, tags, badge_html="", ctx=None):
    kind = classify(text)
    cm = context_multiplier(ctx)
    w = weight_of(kind) * cm
    item_row = None
    if ctx and ctx.get("kind") == "item" and (tags & {"buff", "nerf", "rework"} or tags in ({"new"}, {"del"})):
        item_row = _item_row_scores(text, tags, ctx)       # gold: priced stat / cost / mana cost / block
    elif ctx and ctx.get("kind") == "enchant" and (tags & {"buff", "nerf"} or tags in ({"new"}, {"del"})):
        item_row = _enchant_row_scores(text, tags, ctx)    # a stat of a neutral enchantment, in gold
    if ctx and ctx.get("kind") == "item" and item_row is None:
        cm *= ITEM_ABILITY_F                                # same scale as the gold-priced rows
        w = weight_of(kind) * cm
    if "buff" in tags or "nerf" in tags:
        if item_row is not None:
            return item_row
        d = _DIR["buff"] if "buff" in tags else _DIR["nerf"]
        if (ctx or {}).get("kind") == "hero":                # by Valve's own steps (owner 2026-12-27)
            val = _hero_row_size(_plain(text), kind, ctx, _row_pcts(text, badge_html))
        else:
            val = _row_value(text, badge_html, kind, ctx) * cm
        return round(d * val, 3), round(val, 3)
    if "rework" in tags or "swap" in tags:                 # SWAP = a talent replaced (was REWORK)
        if item_row is not None and item_row[0]:           # "Now provides X instead of Y"
            return item_row[0], round(max(w, item_row[1]), 3)
        net = _talent_tier_net(ctx, cm, text)       # signal K: picks + the talents' own values
        if net is not None:
            return round(net, 3), round(max(w, abs(net)), 3)
        return 0.0, round(w, 3)
    if item_row is not None:                                # a stat / Damage Block gained or lost
        return item_row
    if tags in ({"new"}, {"del"}):
        return _sole_new_del(text, tags, ctx, w, cm)
    return 0.0, 0.0


# ---- Sole NEW / DEL rows (owner 2026-09-27; docs/weights.md "DEL and NEW rows") ----
# Blind judge, 200 rows (100 DEL, 40 NEW, 60 buff/nerf anchors; judge vs anchors rho 0.43 as before):
# the flat x0.5 ranked DEL/NEW rows BELOW numeric tweaks (rho -0.13 inside DEL/NEW), while a whole
# removed ability / facet averaged grade 4.25, a lost Aghanim's upgrade 3.2, part of an effect 3.1,
# a lost target class (creeps, illusions, invulnerable) 1.6, a use restriction 1.9 (buff/nerf 1.8-2.4).
# Pro adoption (the match database) agrees for HEROES: one DEL row moves pick share like ~2.4 buff/nerf rows, a NEW
# row ~3.2; items show no signal. Devil's advocate (same session) killed "a number -> 0 = -100%" and
# "an item ability = cost - priced stats" (negative for a third of items) — neither is done.
DELNEW_HERO_W = 1.0       # direction of a sole NEW / DEL row of a hero / unit (was 0.5, like items still)
WHOLE_W = 2.0             # a whole ability / facet / innate removed or added = a numberless NERF / BUFF
ITEM_DELNEW_W = 2.0       # direction of an item's unpriced sole NEW / DEL row (was 0.5; audit 2026-11-11)
_HERO_KINDS = ("hero", "unit", "creep-hero")
# an item / enchantment that leaves the game is not a weaker item: 0 net, only volume
_EXIT_RE = _re.compile(r"cycled out|removed from the game|^\s*removed\s*$", _re.I)
# ... nor is one that enters the neutral pool a stronger item (brand-new items are "is-new" blocks: 0 already)
_ENTER_RE = _re.compile(r"^\s*now is a tier \d+ neutral (?:artifact|item|enchantment)", _re.I)
# a bare "Removed" is the row under a facet / ability header that names what left (generate_patch_code_v2)
_WHOLE_DEL_RE = _re.compile(r"^(?:[\w' ]+: )?removed\b.*\b(?:ability|facets?|innate)\b|\bfacet removed\b|^removed$"
                            r"|^(?:[\w' ]+: )?(?:ability|innate) removed\b", _re.I)
# the lost / gained effect acts ON a niche target (not merely a niche word in the row)
_NICHE_TARGET_RE = _re.compile(r"\b(?:to|against|on|from|by|vs\.?)\s+(?:\w+\s+)?(?:buildings?|structures?|towers?|"
                               r"illusions?|creeps?|neutrals?|roshan|wards?|denies)\b|applied by illusions|"
                               r"\b(?:invulnerable|debuff immune)\b", _re.I)


def is_whole_new_del(text, tags, ctx):
    """A hero's whole ability / facet / innate removed ("Removed X ability / Facet", "Ability removed")
    or added (the card of a new one — its text is empty)."""
    if ((ctx or {}).get("kind") or "") not in _HERO_KINDS or tags not in ({"new"}, {"del"}):
        return False
    t = _plain(text).strip()
    return bool(_WHOLE_DEL_RE.search(t)) if tags == {"del"} else not t


_ITEM_LINES = None


def item_first_version(slug):
    """The first patch whose items.txt has the item (data/rules/item_stat_lines.json), or None."""
    global _ITEM_LINES
    if _ITEM_LINES is None:
        try:
            _ITEM_LINES = _json.load(open(_os.path.join(_HERE, "data", "rules", "item_stat_lines.json"),
                                          encoding="utf-8"))
        except OSError:
            _ITEM_LINES = {"versions": [], "items": {}}
    runs = _ITEM_LINES["items"].get(slug or "")
    return runs[0][0] if runs else None


def _item_debut(ctx):
    """True when the row's item appears in the game for the first time in this patch (not in 7.08,
    the first patch of the data, where every item is "first")."""
    ctx = ctx or {}
    if ctx.get("kind") != "item" or not ctx.get("version"):
        return False
    first = item_first_version(ctx.get("item"))
    vers = (_ITEM_LINES or {}).get("versions") or []
    return bool(first) and first == ctx["version"] and vers and first != vers[0]


def _sole_new_del(text, tags, ctx, w, cm):
    """(net, volume) of a row tagged only NEW or only DEL (not a priced item stat)."""
    sign = 1.0 if tags == {"new"} else -1.0
    ek = (ctx or {}).get("kind") or ""
    t = _plain(text).strip()
    if ek in ("item", "enchant") and sign < 0 and _EXIT_RE.search(t):
        return 0.0, round(w, 3)
    if ek in ("item", "enchant") and sign > 0 and _ENTER_RE.search(t):     # the mirror: back in the pool
        return 0.0, round(w, 3)
    if ek in ("item", "enchant"):
        # an item's effect gained / lost that has no gold price (an active, a passive, a condition): it was
        # +-0.5 x the type weight x ITEM_ABILITY_F, so "Removed Chain Lightning ability" (Gleipnir 7.38) was -0.12
        # and "Now also provides passive Behemoth's Blood" +0.12 — both graded 4 of 5 by two blind judges
        # (audit 2026-11-11, 125 item rows: agreement 0.217 -> 0.425). Now x ITEM_DELNEW_W, x NUMBERLESS_W when the
        # row has no number, like a hero's numberless row.
        v = w * ITEM_DELNEW_W * (NUMBERLESS_W if not _re.search(r"\d", t) else 1.0)
        # ... still x NICHE_W when it acts on a niche target ("Burn no longer does extra damage to illusions",
        # Radiance 7.40) or only limits stacking with other items ("no longer stacks with other Kaya-based items")
        if _NICHE_TARGET_RE.search(t) or _re.search(r"\bstacks? with\b", t, _re.I):
            v *= NICHE_W
        return round(sign * v, 3), round(v, 3)
    if ek not in _HERO_KINDS:
        return round(sign * w * 0.5, 3), round(w, 3)
    # a whole ability / facet / innate: the "Removed X ability / facet" row, or the card of a new one
    # (its text is empty). Both sides weigh the same, so a replaced facet nets 0.
    if is_whole_new_del(text, tags, ctx):
        if _re.search(r"\bfacets?\b", t, _re.I):              # same context as the new facet's card
            cm = context_multiplier(dict(ctx or {}, facet=True, base_stat=False, talent=None))
        v = weight_of("other") * WHOLE_W * cm
        return round(sign * v, 3), round(v, 3)
    if ek == "hero":
        v = _hero_row_size(t, classify(text), ctx, [])
        return round(sign * v, 3), round(v, 3)
    v = w * DELNEW_HERO_W * (NICHE_W if _NICHE_TARGET_RE.search(t) else 1.0)
    return round(sign * v, 3), round(v, 3)
