"""Badge and percentage-change helpers: b, br, bf, t, gradient_class, facet_badge, scale_pill."""

import functools
import json
import pathlib
import re


# ---------- BADGE HELPERS ----------

def gradient_class(magnitude, is_buff):
    """10-tier gradient based on absolute %. Covers 0-100%+ smoothly."""
    prefix = "buff" if is_buff else "nerf"
    if magnitude == 0:
        return "neutral"
    if magnitude <= 5:    return f"{prefix}1"
    if magnitude <= 10:   return f"{prefix}2"
    if magnitude <= 15:   return f"{prefix}3"
    if magnitude <= 20:   return f"{prefix}4"
    if magnitude <= 25:   return f"{prefix}5"
    if magnitude <= 33:   return f"{prefix}6"
    if magnitude <= 45:   return f"{prefix}7"
    if magnitude <= 60:   return f"{prefix}8"
    if magnitude <= 80:   return f"{prefix}9"
    return f"{prefix}10"


RANGE_FROM_LEVELS = 5        # per-level badges collapse to "first … last" from this many levels


def b(old, new, l=False, slash=False, force_overall=None):
    """Generate per-level badges. old/new can be scalar or list.
    l=True means lower-is-buff (cooldowns, mana costs, penalties).
    slash=True separates the badges with " / " instead of ", " — use it for
    PAIRED dimensions (e.g. daytime / nighttime vision), not level progressions.
    If all per-level badges turn out identical, collapses to a single badge.
    Determines OVERALL buff/nerf tag by the MAX-RANK (last non-zero) per-level
    value's direction. Refinement: when max-rank is a SMALL nerf (<=12%) but the
    per-level deltas AVERAGE to a buff (early-level buffs outweigh an
    insignificant late dip), it flips to BUFF — so a front-loaded rescale like
    15/30/45/60->25/35/45/55 (+67/+17/0/-8) reads as a buff. The <=12% cap keeps
    "flattening" rescales (big max-rank nerf, e.g. Drow 4/8/12/16->10 =
    +150/+25/-17/-38) as a max-rank nerf, and the inverse case (early nerf, late
    buff — Disseminate) is already buff via max-rank. Pass force_overall=
    "buff"/"nerf" to override outright. Per-level % badges are never affected.

    Sign convention: the `+`/`-` reflects the RAW numeric direction
    (`+` when new > old, `-` when new < old). The badge COLOUR reflects
    player benefit (`l=True` flips green/red). So a cost going 600 -> 700
    renders as `+17%` red — sign matches the arithmetic, colour matches
    the impact on the player.
    """
    if not isinstance(old, (list, tuple)):
        old = [old]
    if not isinstance(new, (list, tuple)):
        new = [new]
    if len(old) == 1 and len(new) > 1:
        old = old * len(new)
    if len(new) == 1 and len(old) > 1:
        new = new * len(old)

    parts = []
    keys = []
    signed_pcts = []
    for o, n in zip(old, new):
        if n == o:
            parts.append('<span class="badge neutral">0%</span>')
            keys.append(("neutral", "0%"))
            signed_pcts.append(0)
            continue
        if o == 0:
            # Old value was 0 -> % delta is undefined. Show absolute change
            # as a numeric chip (+N / -N) so all levels are visually present.
            is_buff = (n < o) if l else (n > o)
            delta = n - o
            sign = '+' if delta > 0 else ''
            cls = 'buff' if is_buff else 'nerf'
            label = f'{sign}{delta:g}'
            parts.append(f'<span class="badge {cls}" data-overall="{cls}">{label}</span>')
            keys.append((cls, label))
            signed_pcts.append(1 if is_buff else -1)
            continue
        raw = (n - o) / o * 100
        pct = round(raw)
        # Tiny non-zero deltas (e.g. +252 -> +253 = +0.4%) round to 0 with
        # integer rounding but are still meaningful directional changes.
        # Show one-decimal precision so the buff/nerf direction surfaces.
        is_buff = (n < o) if l else (n > o)
        if pct == 0:
            # Sub-percent delta -> render as "+0.X%" / "-0.X%" with one-decimal
            # rounding (drops to integer-zero only when the raw value is
            # literally 0). Magnitude floored at 1 for gradient/tag purposes.
            small = round(abs(raw), 1)
            if small == 0:
                parts.append('<span class="badge neutral">0%</span>')
                keys.append(("neutral", "0%"))
                signed_pcts.append(0)
                continue
            # Sign follows the RAW numeric direction; colour (via gradient_class)
            # reflects player benefit. See docstring.
            sign = "+" if n > o else "-"
            display = f"{sign}{small}%"
            cls = gradient_class(1, is_buff)  # weakest gradient
            signed_pcts.append(small if is_buff else -small)
            parts.append(f'<span class="badge {cls}">{display}</span>')
            keys.append((cls, display))
            continue
        magnitude = abs(pct)
        signed_pcts.append(magnitude if is_buff else -magnitude)
        sign = "+" if n > o else "-"
        cls = gradient_class(magnitude, is_buff)
        display = f"{sign}{magnitude}%"
        parts.append(f'<span class="badge {cls}">{display}</span>')
        keys.append((cls, display))

    # Determine overall tag.
    # Rule: tag by the MAX-RANK (last) per-level value's direction — that's
    # the level the hero settles at once the ability is maxed, which the
    # player feels for most of the late game. Falls back to scanning
    # backwards if the max-rank delta is neutral.
    #
    # Counter-example that motivated this rule: Disseminate
    # 20/25/30/35% -> 16/24/32/40%. Per-level deltas: -20%, -4%, +7%, +14%.
    # Signed avg ~= -0.75% -> previously tagged NERF. But at L4 (max rank,
    # where the ability lives most of the game) it's 35->40 = +14% buff.
    # Max-rank-based tagging surfaces that correctly.
    #
    # Formula rows (li_formula / bf) intentionally keep their own avg-based
    # logic — they show explicit L1/L_end badges, so the overall tag's
    # role is different there.
    overall = ""
    max_rank = 0
    if signed_pcts:
        for v in reversed(signed_pcts):
            if v != 0:
                max_rank = v
                overall = "buff" if v > 0 else "nerf"
                break
        # Front-loaded rescale: max-rank is a SMALL nerf (<=12%) but the per-level
        # deltas AVERAGE to a buff — the early-level buffs outweigh an
        # insignificant late dip -> BUFF (Riki Blink Strike 15/30/45/60->25/35/45/55
        # = +67/+17/0/-8). Inverse case (early nerf, late buff — Disseminate) is
        # already buff via max-rank, untouched.
        if (overall == "nerf" and abs(max_rank) <= 12
                and sum(signed_pcts) / len(signed_pcts) > 0):
            overall = "buff"
        # Mirror case — BACK-loaded rescale: max-rank is a SMALL buff (<=12%)
        # but the per-level deltas AVERAGE to a nerf (early-level nerfs
        # outweigh an insignificant late gain) -> NERF. Kez Kazurai Katana
        # 5/7/9/11->3/6/9/12% (-40/-14/0/+9, avg -11.25%) reads as a nerf.
        # Disseminate (-20/-4/+7/+14, max +14 > 12) keeps its max-rank BUFF.
        if (overall == "buff" and abs(max_rank) <= 12
                and sum(signed_pcts) / len(signed_pcts) < 0):
            overall = "nerf"
        # Early-game cut: max-rank is a REAL buff (>12%) but TWO OR MORE earlier
        # levels got worse and the per-level deltas average <= -10% -> NERF.
        # The levels where the ability decides the lane were cut hard and the
        # maxed gain does not pay it back (Impact damage 50->20/35/50/65 =
        # -60/-30/0/+30, avg -15). Disseminate (-20/-4/+7/+14, avg -0.75) and
        # a single L1 dip (-20/-5/+10/+25, avg +2.5) stay BUFF. Decided 2026-09-15.
        if (overall == "buff" and abs(max_rank) > 12
                and sum(1 for v in signed_pcts[:-1] if v < 0) >= 2
                and sum(signed_pcts) / len(signed_pcts) <= -10):
            overall = "nerf"
        # "Flatten" rescale (X/Y/Z/W -> ONE flat value): level-scaling removed.
        # Classify by whether the flat value beats the old AVERAGE — ties (mean
        # unchanged) go to BUFF, since the early levels still rose even when the
        # average nets even (Drow Agility 4/8/12/16->10: mean 10=10, but L1/L2
        # jumped up). l=True flips the compare. Supersedes the max-rank tag for
        # flattens (the maxed level isn't the whole story when every other level
        # shifted the other way).
        if len(set(new)) == 1 and len(set(old)) > 1:
            old_mean = sum(old) / len(old)
            flat_v = new[0]
            better = (flat_v <= old_mean) if l else (flat_v >= old_mean)
            overall = "buff" if better else "nerf"
    # Per-row override: when the max-rank heuristic disagrees with the real
    # gameplay impact (e.g. a rescale that buffs early levels and only slightly
    # nerfs max rank), pass force_overall="buff"/"nerf" to set the left tag
    # + filter direction explicitly. Per-level % badges are unaffected.
    if force_overall is not None:
        overall = force_overall

    # Collapse if every level produced an identical badge
    if len(keys) > 1 and len(set(keys)) == 1:
        parts = [parts[0]]
    # 5 levels or more (Dagon, Necronomicon, Invoker's orbs): the first and the last level only, "−9% … −29%" —
    # five badges in a row drown the line and the item card's hints (owner 2026-10-16, Dagon 7.41). The tag still
    # weighs every level (above).
    elif len(parts) >= RANGE_FROM_LEVELS and not slash:
        # the hidden levels go along for the row's weight (patch/weights.py _row_pcts, audit 2026-12-27: it saw only the
        # last level, and 15/20/25/30/35 against a flat 35 weighed nothing)
        mid = " ".join(f"{re.match('[a-z]+', c).group(0)}:{d}" for c, d in keys[1:-1])
        parts = [re.sub(r'class="(badge[^"]*)"', r'class="\1 rng-start"', parts[0], count=1),
                 f'<span class="badge-range" data-mid="{mid}" aria-hidden="true">…</span>', parts[-1]]

    overall_attr = f' data-overall="{overall}"' if overall else ""
    grp_cls = "badge-group slash-sep" if slash else "badge-group"
    return f'<span class="{grp_cls}"{overall_attr}>' + "".join(parts) + "</span>"


def br(old_min, old_max, new_min, new_max, l=False):
    """Damage range (min-max). Computes single % from midpoint average.
    Use this for 'Damage at level 1: 51-57 to 52-58' style lines."""
    old_avg = (old_min + old_max) / 2
    new_avg = (new_min + new_max) / 2
    return b(old_avg, new_avg, l=l)


def _compute_pct(old_v, new_v, l):
    """Return (cls, display, signed_pct, overall_tag)."""
    if old_v == 0 or new_v == old_v:
        return ("neutral", "0%", 0, "")
    raw = (new_v - old_v) / old_v * 100
    pct = round(raw)
    if pct == 0:
        return ("neutral", "0%", 0, "")
    is_buff = (new_v < old_v) if l else (new_v > old_v)
    magnitude = abs(pct)
    # Sign reflects raw arithmetic direction; colour (via gradient_class)
    # reflects player benefit. See b()'s docstring for the rationale.
    sign = "+" if new_v > old_v else "-"
    cls = gradient_class(magnitude, is_buff)
    return (cls, f"{sign}{magnitude}%", magnitude if is_buff else -magnitude,
            "buff" if is_buff else "nerf")


def _peak_badge(levels, signed_pcts, overall, endpoint_classes, old_fn, new_fn, l, level_fmt):
    """The level that carries the row's direction when neither endpoint does: a NERF formula row with a green
    (or grey) start and end got a red tag over only green badges — 7.41 Monkey King Mischief cooldown 0% / -21%
    while L18 is +29% (audit 2026-10-05). Returns '' when an endpoint already shows the direction."""
    if overall not in ("buff", "nerf"):
        return ""
    if any(cls.startswith(overall) for cls in endpoint_classes):
        return ""
    want_positive = overall == "buff"
    peaks = [(abs(sp), L) for L, sp in zip(levels, signed_pcts) if sp and (sp > 0) == want_positive]
    if not peaks:
        return ""
    peak_L = max(peaks)[1]
    cls, disp, _, _ = _compute_pct(old_fn(peak_L), new_fn(peak_L), l)
    return (f'<span class="badge {cls}">{disp}</span>'
            f'<span class="formula-endpoint-label">{level_fmt(peak_L)}</span>')


_formula_id_counter = [0]


def fold(text):
    """Wrap an OLD formula in a span with subtle dotted underline (visual reference only)."""
    return f'<span class="formula-old">{text}</span>'


_PER_N_LEVELS_RE = re.compile(r"per\s+(\d+)?\s*(?:hero\s+)?level(\s*-?\s*ups?)?", re.I)
DEFAULT_LEVELS = list(range(1, 16)) + [20, 25, 30]
MAX_COLUMNS = 20          # wider than this does not fit a patch row


def step_levels(*formula_texts, max_level=30):
    """Level grid of a formula table that follows the formula's own interval (owner 2026-09-26:
    "0.1 + 0.1 per 3 levels" showed L1-15, L20, L25, L30 — every 5th level after 15).
    "per N levels" changes at N, 2N, ...; "per N level ups" at N+1, 2N+1, ... (level 1 has no level up).
    Several formulas (old -> new) -> the union of their breakpoints; a per-level formula among them adds
    the default grid. None when no formula steps by more than one level (the caller keeps its default)."""
    grid, stepped, per_level = {1, max_level}, False, False
    for text in formula_texts:
        for m in _PER_N_LEVELS_RE.finditer(re.sub(r"<[^>]+>", " ", text or "")):
            n = int(m.group(1) or 1)
            if n <= 1:
                per_level = True
                continue
            stepped = True
            off = 1 if m.group(2) else 0
            grid.update(k * n + off for k in range(1, max_level // n + 1) if k * n + off <= max_level)
    if not stepped:
        return None
    if per_level:                  # every level changes anyway: the default grid, plus sparse steps
        grid.update(DEFAULT_LEVELS)
        if len(grid) > MAX_COLUMNS:
            return None
    return sorted(grid)


def bf(old_fn, new_fn, formula_text, levels=None, l=False, value_fmt="{:g}",
       level_prefix='L', level_fmt=None, jump_at=20, headline_level=None,
       effective_unchanged=False, axis_label=None, extra_formulas=(), tag_levels=None):
    """Formula-based change. Returns (trigger_html, badge_html, table_html).
    The trigger wraps formula_text as a clickable pill that toggles the table.
    Tag = the mean of the signed per-level deltas over `levels`, or over `tag_levels` when the table shows only some of
    the levels that count. `headline_level` changes the first badge, not the tag.
    levels: list of int levels to show; defaults to L1-15 + L20, L25, L30.
            Can also pass an int N -> range(1, N+1).
    value_fmt: format string for level values (e.g. '{:.2f}%' or '{:g}').
    level_prefix: prefix shown before each column header (default 'L').
                  Ignored when level_fmt is provided.
    level_fmt: optional callable(L) -> header label; lets the caller override
               the default 'L1', 'L2'... formatting (e.g. '1:00', '2:00').
    jump_at: level value that gets the visual gap class (default 20).

    The Delta% row is dropped automatically when every level resolves to the same
    delta — in that case the headline badge already conveys the full picture."""
    if levels is None:
        levels = step_levels(formula_text, *extra_formulas)
        if levels is not None:
            jump_at = None                      # an even step grid has no "L15 -> L20" gap
        else:
            levels = list(DEFAULT_LEVELS)
    elif isinstance(levels, int):
        levels = list(range(1, levels + 1))

    if level_fmt is None:
        level_fmt = str if axis_label else lambda L: f'{level_prefix}{L}'

    _formula_id_counter[0] += 1
    fid = f"f{_formula_id_counter[0]}"
    axis_th = '<th></th>'

    # Caller-declared reformulation: Valve's patch note explicitly states
    # "Effective values are not changed" (formula re-parametrized but the
    # final in-game values match across all relevant contexts). The raw
    # per-level Delta% would be misleading here — show a single-row "value"
    # table and an empty badge-group so the left REWORK tag carries the
    # row's meaning.
    if effective_unchanged:
        def _cls(L): return ' class="lvl-jump"' if (jump_at is not None and L == jump_at) else ''
        head_cells = "".join(f'<th{_cls(L)}>{level_fmt(L)}</th>' for L in levels)
        val_cells  = "".join(f'<td{_cls(L)}>{value_fmt.format(new_fn(L))}</td>' for L in levels)
        trigger = f'<span class="formula-trigger" data-formula="{fid}">{formula_text}</span>'
        badge   = '<span class="badge-group"></span>'
        table   = (f'<table class="formula-table{" lvl-default" if levels == DEFAULT_LEVELS else ""}" id="{fid}" hidden>'
                   f'<thead><tr>{axis_th}{head_cells}</tr></thead>'
                   f'<tbody><tr><th class="row-label-new">value</th>{val_cells}</tr></tbody>'
                   f'</table>')
        return trigger, badge, table

    # Headline-level inline badge (used when row is collapsed).
    # "start" is the table's FIRST column (L1 on a level table; 0:00, W2, #1 on others) — even if its delta is
    # 0%. Do NOT shift to a later level just because it shows a more dramatic delta; the reader can see the
    # per-level breakdown by clicking the formula trigger. Audit 2026-10-05: the badge read L1 while the table
    # began at 0:00 / W2 (7.39 Tormentor 0% vs -3%, 7.41 twister -17% vs -20%). A caller's own headline_level
    # (Wisdom Shrine #2, The Shining 30:00) is labelled with that column, not "start".
    # a leading column where both formulas give 0 ("per minute" at 0:00) says nothing: start after it
    first_L = next((L for L in levels if old_fn(L) or new_fn(L)), levels[0])
    if headline_level is None:
        headline_level = first_L

    def col_label(L):                 # "#2", "30:00", "L7"; a bare number axis ("Attack Damage") reads "at 200"
        return f"at {L}" if axis_label else level_fmt(L)
    start_label = "start" if headline_level == first_L else col_label(headline_level)
    cls1, disp1, _, overall1 = _compute_pct(old_fn(headline_level), new_fn(headline_level), l)
    # Overall buff/nerf for the filter: average the SIGNED per-level
    # deltas across ALL levels (including 0% ones) — same convention as
    # `b()`. Per-level formulas like "2% -> 1.9% + 0.1% per level" can be
    # 0% at L1 but a clear buff later; the filter still surfaces them.
    def signed_pct(L):
        ov, nv = old_fn(L), new_fn(L)
        if ov == nv or ov == 0:
            return 0.0
        pct = (nv - ov) / ov * 100
        if round(pct) == 0:
            return 0.0
        is_buff = (nv < ov) if l else (nv > ov)
        return abs(pct) if is_buff else -abs(pct)
    signed_pcts = [signed_pct(L) for L in levels]
    # 7.38 Precision Aura: 9 picked columns read +9% (L1's +150% counts as one of nine), all 30 hero levels -1.75%
    tag_pcts = signed_pcts if tag_levels is None else [signed_pct(L) for L in tag_levels]
    avg_signed = sum(tag_pcts) / len(tag_pcts) if tag_pcts else 0.0
    overall_eff = ('buff' if avg_signed > 0 else
                   'nerf' if avg_signed < 0 else
                   overall1)
    overall_attr = f' data-overall="{overall_eff}"' if overall_eff else ""
    # If the headline-level cell is 0% but the formula is a net buff/nerf
    # across other levels (e.g. "2% -> 1.9% + 0.1% per level" — flat at L1,
    # ramps up later), promote the rightmost level's delta to the headline
    # slot so the row shows a meaningful "+X%" instead of "0%". Embed a
    # `data-force-left="buff"|"nerf"` hint on the badge-group so li_formula
    # swaps its default REWORK left tag for a matching BUFF/NERF text tag.
    force_left_attr = ""
    # Per-level formula that visibly differs across levels — show TWO
    # badges (L1 = "start", last level = "end") so the reader sees both
    # the early-game and late-game impact at a glance. Falls back to a
    # single badge when start and end are identical (no per-level
    # variation worth surfacing).
    last_L = levels[-1]
    clsN, dispN, _, _ = _compute_pct(old_fn(last_L), new_fn(last_L), l)
    different_endpoints = (cls1, disp1) != (clsN, dispN)
    # Force start/end pair whenever the formula's per-level impact differs
    # across the table — either the endpoints themselves differ, OR they
    # both read 0% but the overall avg is non-neutral (mid-game levels
    # carry the change). In both cases the reader should see "L1 start /
    # last end" so the row visibly signals "this is a per-level formula".
    needs_pair = different_endpoints or (cls1 == "neutral" and overall_eff in ("buff", "nerf"))
    if needs_pair:
        badge_inner = (
            f'<span class="badge {cls1}">{disp1}</span>'
            f'<span class="formula-endpoint-label">{start_label}</span>'
            + _peak_badge(levels, signed_pcts, overall_eff, (cls1, clsN), old_fn, new_fn, l, col_label) +
            f'<span class="badge {clsN}">{dispN}</span>'
            f'<span class="formula-endpoint-label">end</span>'
        )
        # Left tag uses the overall avg direction (not L1's), so a row that
        # is a nerf at L1 but a buff at L30 still classifies by net trend.
        if overall_eff in ("buff", "nerf"):
            force_left_attr = f' data-force-left="{overall_eff}"'
    else:
        badge_inner = f'<span class="badge {cls1}">{disp1}</span>'
    badge = f'<span class="badge-group"{overall_attr}{force_left_attr}>{badge_inner}</span>'

    # Trigger
    trigger = f'<span class="formula-trigger" data-formula="{fid}">{formula_text}</span>'

    def cls_for(L):
        return ' class="lvl-jump"' if (jump_at is not None and L == jump_at) else ''

    head_cells = "".join(f'<th{cls_for(L)}>{level_fmt(L)}</th>' for L in levels)
    old_cells = "".join(f'<td{cls_for(L)}>{value_fmt.format(old_fn(L))}</td>' for L in levels)
    new_cells = "".join(f'<td{cls_for(L)}>{value_fmt.format(new_fn(L))}</td>' for L in levels)

    # Reformulation only (e.g. 7.41 innate notation change with subnote
    # "Effective values are not changed"): both fns produce the same number
    # at every level. Collapse the old/new pair into a single "value" row —
    # the diff table would just show two identical lines otherwise.
    values_unchanged = all(old_fn(L) == new_fn(L) for L in levels)
    if values_unchanged:
        table = (
            f'<table class="formula-table{" lvl-default" if levels == DEFAULT_LEVELS else ""}" id="{fid}" hidden>'
            f'<thead><tr>{axis_th}{head_cells}</tr></thead>'
            f'<tbody><tr><th class="row-label-new">value</th>{new_cells}</tr></tbody>'
            f'</table>'
        )
        return trigger, badge, table

    pct_data = [_compute_pct(old_fn(L), new_fn(L), l) for L in levels]
    # the "%" a span of its own: a narrow table drops it, the row is called "Δ%" (audit 2026-11-08, 7.41 Break of Dawn:
    # 18 levels in the left half of the line ran "-20%-16%" together; patch-formula-tables.css @container)
    pct_sign = lambda d: f'{d[:-1]}<span class="fx-pc">%</span>' if d.endswith("%") else d
    pct_cells = [
        f'<td{cls_for(L)}><span class="badge {cls}">{pct_sign(disp)}</span></td>'
        for L, (cls, disp, _, _) in zip(levels, pct_data)
    ]
    uniform_delta = len({(cls, disp) for cls, disp, _, _ in pct_data}) == 1

    pct_row = "" if uniform_delta else (
        f'<tr><th>Δ%</th>{"".join(pct_cells)}</tr>'
    )

    table = (
        f'<table class="formula-table{" lvl-default" if levels == DEFAULT_LEVELS else ""}" id="{fid}" hidden>'
        f'<thead><tr>{axis_th}{head_cells}</tr></thead>'
        f'<tbody>'
        f'<tr><th class="row-label-old">old</th>{old_cells}</tr>'
        f'<tr><th class="row-label-new">new</th>{new_cells}</tr>'
        f'{pct_row}'
        f'</tbody>'
        f'</table>'
    )

    return trigger, badge, table


# Facet metadata keyed by facet slug (e.g. "broodmother_necrotic_webs").
# Sourced from Valve's live patchnotes datafeed:
#   /datafeed/patchnotes?version=<X>&language=english -> heroes[].subsections[]
#     {title, facet, facet_color, facet_icon, abilities: [...]}
# Run scripts/fetch/fetch_facets.py to regenerate this dict for a given patch.
# Value tuple: (display_title, valve_color_key).
FACETS = {
    # 7.39 NewFacets — introduced mid-patch, style="hero_facet NewFacet" in datafeed
    "abaddon_mists_of_fate":             ("Malignant Mist",         "Blue1"),
    "bloodseeker_old_blood":             ("Old Blood",              "Gray1"),
    "disruptor_conduit":                 ("Transference",           "Gray0"),
    "earthshaker_reverberating_ridge":   ("Resonating Ridge",       "Gray2"),
    "lich_cryophobia":                   ("Evil Eye",               "Red0"),
    "muerta_slingshot":                  ("Quickdraw",              "Red1"),
    "rattletrap_junk_mail":              ("Chainmeal",              "Yellow1"),
    "sand_king_obscurity":               ("Sandblast",              "Yellow3"),
    "sand_king_pinpoint":                ("Final Sting",            "Red1"),
    "silencer_spread_the_knowledge":     ("Synaptic Split",         "Purple1"),
    "witch_doctor_malpractice":          ("Malpractice",            "Red2"),
    # 7.39d — names from abilities_english.txt, colours from facets_icons.json
    "dawnbreaker_solar_charged":      ("Solar Charged",        "Gray3"),
    "faceless_void_chronosphere":     ("Chronosphere",         "Green0"),
    "faceless_void_time_zone":        ("Time Zone",            "Purple1"),
    "furion_soothing_saplings":       ("Soothing Saplings",    "Green0"),
    "monkey_king_transfiguration":    ("Changing of the Guard","Red2"),
    "undying_rotting_mitts":          ("Rotting Mitts",        "Green4"),
    # 7.39 existing facets with changes
    "grimstroke_fine_art":            ("Fine Art",            "Red1"),
    # 7.39e — fetched 2026-06-14 from /datafeed/patchnotes?version=7.39e
    "crystal_maiden_arcane_overflow": ("Arcane Overflow", "Blue2"),
    "disruptor_thunderstorm":         ("Thunderstorm",    "Red1"),
    "earthshaker_tectonic_buildup":   ("Tectonic Buildup","Red1"),
    "naga_siren_active_riptide":      ("Deluge",          "Green2"),
    "puck_curveball":                 ("Curveball",       "Blue2"),
    "pugna_siphoning_ward":           ("Siphoning Ward",  "Green0"),
    "sand_king_obscurity":            ("Sandblast",       "Yellow3"),
    "snapfire_full_bore":             ("Full Bore",       "Red0"),
    # 7.40 — fetched 2026-05-19 from /datafeed/patchnotes?version=7.40
    "batrider_arsonist":                ("Arsonist",             "Yellow1"),
    "bounty_hunter_mugging":            ("Cutpurse",             "Yellow0"),
    "bristleback_snot_rocket":          ("Snot Rocket",          "Green0"),
    "enchantress_overprotective_wisps": ("Overprotective Wisps", "Green0"),
    "gyrocopter_afterburner":           ("Afterburner",          "Yellow1"),
    "hoodwink_hunter":                  ("Go Nuts",              "Yellow0"),
    "leshrac_misanthropy":              ("Misanthropy",          "Purple0"),
    "magnataur_diminishing_return":     ("Diminishing Return",   "Blue2"),
    "meepo_more_meepo":                 ("More Meepo",           "Blue2"),
    "mirana_starstruck":                ("Starstruck",           "Blue1"),
    "monkey_king_simian_stride":        ("Simian Stride",        "Green4"),
    "morphling_str":                    ("Flow",                 "Red0"),
    "naga_siren_active_riptide":        ("Deluge",               "Green2"),
    "naga_siren_passive_riptide":       ("Rip Tide",             "Yellow2"),
    "necrolyte_profane_potency":        ("Profane Potency",      "Yellow2"),
    "night_stalker_voidbringer":        ("Voidbringer",          "Blue0"),
    "primal_beast_ferocity":            ("Ferocity",             "Yellow3"),
    "pugna_siphoning_ward":             ("Siphoning Ward",       "Green0"),
    "queenofpain_facet_bondage":        ("Bondage",              "Blue0"),
    "razor_thunderhead":                ("Thunderhead",          "Gray0"),
    "shadow_shaman_massive_serpent_ward":("Massive Serpent Ward","Red1"),
    "silencer_spread_the_knowledge":    ("Synaptic Split",       "Purple1"),
    "venomancer_plague_carrier":        ("Plague Carrier",       "Yellow0"),
    "witch_doctor_malpractice":         ("Malpractice",          "Red2"),
    # 7.40c — fetched 2026-05-16 from /datafeed/patchnotes?version=7.40c
    "huskar_cauterize":         ("Cauterize",      "Red0"),
    "broodmother_necrotic_webs":("Necrotic Webs",  "Gray0"),
    "shadow_demon_promulgate":  ("Promulgate",     "Gray0"),
    "ringmaster_carny_classics":("Carny Classics", "Yellow1"),
    # 7.40b — fetched 2026-05-16 from /datafeed/patchnotes?version=7.40b
    "drow_ranger_sidestep":          ("Sidestep",         "Blue1"),
    "invoker_wex_focus":             ("Mind of Tornarus", "Purple0"),
    "kez_flutter":                   ("Flutter",          "Yellow1"),
    "kez_shadowhawk":                ("Shadowhawk",       "Blue3"),
    "legion_commander_spoils_of_war":("Spoils of War",    "Red0"),
    "pudge_fresh_meat":              ("Fresh Meat",       "Red0"),
    "skeleton_king_facet_bone_guard":("Bone Guard",       "Yellow0"),
    "tidehunter_sizescale":          ("Krill Eater",      "Green0"),
    "ursa_debuff_reduce":            ("Bear Down",        "Blue0"),
    "viper_caustic_bath":            ("Caustic Bath",     "Yellow2"),
    "windrunner_tangled":            ("Tangled",          "Yellow2"),
    "witch_doctor_cleft_death":      ("Cleft Death",      "Purple0"),
    # --- Removed in 7.40 — colours lifted from the pre-7.40 datafeed
    #     (scripts/fetch/fetch_facets.py over 7.36..7.39e). Kept here manually so a
    #     future fetch_facets regen for a current patch doesn't drop them. ---
    "brewmaster_roll_out_the_barrel":   ("Roll Out the Barrel", "Red1"),
    "brewmaster_drunken_master":        ("Drunken Master",      "Yellow1"),
    "clinkz_suppressive_fire":          ("Suppressive Fire",    "Gray3"),
    "clinkz_engulfing_step":            ("Engulfing Step",      "Yellow0"),
    "doom_bringer_boost_selling":       ("Devil's Bargain",     "Yellow0"),
    "earth_spirit_resonance":           ("Resonance",           "Green0"),
    "earth_spirit_stepping_stone":      ("Stepping Stone",      "Gray2"),
    "earth_spirit_ready_to_roll":       ("Ready to Roll",       "Yellow1"),
    "lone_druid_bear_with_me":          ("Bear with Me",        "Green1"),
    "lone_druid_bear_necessities":      ("Bear Necessities",    "Gray1"),
    "pangolier_double_jump":            ("Double Jump",         "Red1"),
    "pangolier_thunderbolt":            ("Thunderbolt",         "Yellow1"),
    "phantom_lancer_divergence":        ("Divergence",          "Blue2"),
    "phantom_lancer_lancelot":          ("Lancelot",            "Yellow1"),   # = renamed Convergence
    "riki_contract_killer":             ("Contract Killer",     "Gray3"),
    "riki_exterminator":                ("Exterminator",        "Purple2"),
    "slark_leeching_leash":             ("Leeching Leash",      "Green2"),
    "slark_dark_reef_renegade":         ("Dark Reef Renegade",  "Blue2"),
    "spectre_forsaken":                 ("Forsaken",            "Gray0"),
    "spectre_twist_the_knife":          ("Twist the Knife",     "Purple2"),
    "treant_primeval_power":            ("Primeval Power",      "Yellow2"),
    "treant_sapling":                   ("Sapling",             "Green2"),
    "marci_fleeting_fury":              ("Fleeting Fury",       "Yellow0"),      # COLOUR GUESSED
    # --- Other current facets referenced in patch text but never emitted as a
    #     standalone hero_facet subsection in the datafeed (so fetch_facets
    #     can't see them). Colours pulled from prior-name datafeed snapshots
    #     when the slug was renamed. ---
    "abaddon_the_quickening":           ("The Quickening",      "Gray0"),     # = renamed abaddon_death_dude (7.36 datafeed Gray0)
    "lich_cryophobia":                  ("Evil Eye",            "Red0"),
    "primal_beast_provoke_the_beast":   ("Provoke the Beast",   "Red0"),
    # 7.39b
    "antimage_magebanes_mirror":        ("Magebane's Mirror",   "Purple1"),
    "bloodseeker_old_blood":            ("Old Blood",           "Gray1"),
    "lina_dot":                         ("Slow Burn",           "Red0"),
    "enigma_fragment":                  ("Splitting Image",     "Purple0"),
    "tinker_translocator":              ("Translocator",        "Yellow2"),
    "dazzle_facet_nothl_boon":          ("Nothl Boon",          "Red1"),
    "furion_natures_profit":            ("Nature's Profit",     "Yellow2"),
    "life_stealer_gorestorm":           ("Gorestorm",           "Red0"),
    "silencer_oppressive_silence":      ("Suffer In Silence",   "Gray3"),
    "visage_sepulchre":                 ("Sepulchre",           "Gray0"),
    "troll_warlord_bad_influence":      ("Bad Influence",       "Red1"),
    "ringmaster_sideshow_secrets":      ("Sideshow Secrets",    "Red0"),
    # 7.39 — removed facets (not in auto-registration, slugs from abilities_english.txt)
    "abaddon_mephitic_shroud":          ("Mephitic Shroud",      "Blue1"),
    "bloodseeker_bloodrush":            ("Bloodrush",            "Gray1"),
    "lich_frostbound":                  ("Frostbound",           "Blue0"),
    "muerta_ofrenda":                   ("Ofrenda",              "Yellow0"),
    "sand_king_sandshroud":             ("Sandshroud",           "Gray3"),
    "sand_king_dust_devil":             ("Dust Devil",           "Yellow1"),
    "witch_doctor_headhunter":          ("Headhunter",           "Gray3"),
    "batrider_buff_on_displacement":    ("Stoked",               "Red0"),
    "furion_ironwood_treant":           ("Ironwood Treant",       "Blue2"),
    "monkey_king_wukongs_faithful":     ("Wukong's Faithful",    "Red2"),
    "silencer_irrepressible":           ("Irrepressible",         "Purple1"),
    "silencer_reverberating_silence":   ("Reverberating Silence", "Gray3"),
    # 7.39 — auto-registered by tools/generate_patch_code_v2.py
    "axe_call_out": ("Call Out", "Red2"),
    "mirana_leaps_and_bounds": ("Leaps and Bounds", "Gray3"),
    "nevermore_shadowmire": ("Shadowmire", "Red0"),
    "razor_spellamp": ("Dynamo", "Blue0"),
    "kunkka_grog": ("Grog Blossom", "Yellow2"),
    "pugna_rewards_of_ruin": ("Rewards of Ruin", "Purple2"),
    "dragon_knight_frost_dragon": ("Frost Dragon", "Blue0"),
    "leshrac_attacks_mana": ("Chronoptic Nourishment", "Blue1"),
    "enchantress_spellbound": ("Spellbound", "Yellow2"),
    "alchemist_dividends": ("Dividends", "Green2"),
    "invoker_quas_focus": ("Scholar of Koryx", "Blue0"),
    "invoker_exort_focus": ("Agent of Gallaron", "Yellow0"),
    "lycan_spirit_wolves": ("Spirit Wolves", "Red0"),
    "chaos_knight_cloven_chaos": ("Cloven Chaos", "Red0"),
    "disruptor_line_walls": ("Kinetic Fence", "Blue1"),
    "keeper_of_the_light_facet_recall": ("Recall", "Gray3"),
    "centaur_counter_strike": ("Counter-Strike", "Red1"),
    "bristleback_seeing_red": ("Seeing Red", "Red0"),
    "elder_titan_deconstruction": ("Deconstruction", "Blue2"),
    "ember_spirit_chain_gang": ("Chain Gang", "Yellow1"),
    "abyssal_underlord_demons_reach": ("Demon's Reach", "Green0"),
    "abyssal_underlord_summons": ("Abyssal Horde", "Yellow3"),
    "phoenix_hotspot": ("Hotspot", "Red1"),
    "arc_warden_runed_replica": ("Runed Replica", "Blue1"),
    "dawnbreaker_blaze": ("Starsurge", "Red1"),
    # 7.38c — auto-registered by tools/generate_patch_code_v2.py
    "tiny_crash_landing": ("Crash Landing", "Gray2"),
    "windrunner_killshot": ("Killshot", "Green0"),
    "life_stealer_fleshfeast": ("Fleshfeast", "Gray0"),
    "dark_seer_movespd": ("Heart of Battle", "Purple2"),
    "dark_seer_atkspd": ("Quick Wit", "Gray3"),      # 7.36 datafeed; its 7.38 change sat under Aggrandize (audit 2026-10-03)
    "omniknight_omnipresent": ("Omnipresent", "Gray3"),
    "jakiro_ice_breaker": ("Ice Breaker", "Blue1"),
    "meepo_codependent": ("Codependent", "Yellow1"),
    "marci_buddy_system": ("Buddy System", "Blue1"),
    "marci_pickmeup": ("Pick-me-up", "Purple0"),
    # 7.38b — auto-registered by tools/generate_patch_code_v2.py
    "warlock_grimoire": ("Black Grimoire", "Gray3"),
    "dragon_knight_fire_dragon": ("Fire Dragon", "Red1"),
    "night_stalker_dayswap": ("Night Reign", "Gray0"),
    "tusk_facet_fist_bump": ("Drinking Buddies", "Yellow0"),
    "winter_wyvern_recursive": ("Recursive", "Blue0"),
    # 7.38 — auto-registered by tools/generate_patch_code_v2.py
    "bane_dream_stalker": ("Dream Stalker", "Gray0"),
    "bane_sleepwalk": ("Sleepwalk", "Purple1"),
    "crystal_maiden_glacial_guard": ("Glacial Guard", "Gray3"),
    "earthshaker_slugger": ("Slugger", "Yellow1"),   # Valve's feed title "Slugger Facet"; the game names it Slugger
    "morphling_agi": ("Ebb", "Green0"),
    "pudge_rotten_core": ("Rotten Core", "Green3"),
    "sven_heavy_plate": ("Heavy Plate", "Blue0"),
    "zuus_livewire": ("Livewire", "Blue1"),
    "zuus_divine_rampage": ("Divine Rampage", "Gray3"),
    "shadow_shaman_voodoo_hands": ("Chicken Fingers", "Yellow1"),
    "slardar_leg_day": ("Leg Day", "Red2"),
    "slardar_brineguard": ("Brineguard", "Purple1"),
    "necrolyte_rapid_decay": ("Rapid Decay", "Green3"),
    "queenofpain_selfdmg": ("Masochist", "Red0"),
    "skeleton_king_facet_cursed_blade": ("Spectral Blade", "Red0"),
    "death_prophet_ghosts": ("Spirit Collector", "Green1"),
    "phantom_assassin_methodical": ("Methodical", "Gray0"),
    "phantom_assassin_sweet_release": ("Sweet Release", "Red0"),
    "templar_assassin_hidden_reach": ("Hidden Reach", "Blue1"),
    "luna_moonshield": ("Moonshield", "Gray3"),
    "dragon_knight_corrosive_dragon": ("Corrosive Dragon", "Green0"),
    "dazzle_poison_bloom": ("Poison Bloom", "Purple0"),
    "rattletrap_hookup": ("Hookup", "Gray2"),
    "jakiro_twin_terror": ("Twin Terror", "Red0"),
    "chen_frog_convert": ("Marshmage Convert", "Blue3"),
    "doom_bringer_gluttony": ("Gluttony", "Red0"),
    "doom_bringer_impending_doom": ("Impending Doom", "Gray0"),
    "spirit_breaker_bulls_hit": ("Bull's Hit", "Blue2"),
    "obsidian_destroyer_obsidian_decimator": ("Obsidian Decimator", "Blue0"),
    "lycan_alpha_wolves": ("Alpha Wolves", "Green2"),
    "chaos_knight_facet_fundamental_forging": ("Fundamental Forging", "Yellow1"),
    "rubick_frugal_filch": ("Frugal Filch", "Purple2"),
    "nyx_assassin_burn_mana": ("Mana Burn", "Blue3"),
    "visage_faithful_followers": ("Faithful Followers", "Blue2"),
    "medusa_undulation": ("Undulation", "Red0"),
    # 7.37–7.40c: the facet that grants Venomous Volley (its name in the game's files; Color Yellow, GradientID 2)
    "medusa_slow_attacks": ("Venomous Volley", "Yellow2"),
    "magnataur_eternal_empowerment": ("Eternal Empowerment", "Gray1"),
    "shredder_second_chakram": ("Twisted Chakram", "Red1"),
    "techies_backpack": ("Spoon's Stash", "Blue1"),
    "oracle_facet_dmg": ("Clairvoyant Curse", "Red2"),
    "winter_wyvern_winterproof": ("Winterproof", "Blue2"),
    "arc_warden_power_capture": ("Power Capture", "Yellow1"),
    "dark_willow_shattering_crown": ("Shattering Crown", "Green4"),
    "hoodwink_hipshot": ("Hipshot", "Green0"),
    "mars_victory_feast": ("Victory Feast", "Red2"),
    "dawnbreaker_hearthfire": ("Trailblazer", "Yellow1"),
    # 7.37e — auto-registered by generate_patch_code_v2.py
    "nevermore_lasting_presence": ("Lasting Presence", "Gray0"),
    "alchemist_mixologist": ("Mixologist", "Purple2"),
    "visage_gold_assumption": ("Death Toll", "Yellow0"),
    # 7.37d — auto-registered by generate_patch_code_v2.py
    "mirana_sunlight": ("Solar Flare", "Gray3"),
    "windrunner_whirlwind": ("Whirlwind", "Green0"),
    "sniper_scattershot": ("Scattershot", "Red0"),
    "luna_moonstorm": ("Moonstorm", "Blue1"),
    "rattletrap_expanded_armature": ("Expanded Armature", "Red2"),
    "omniknight_dmgheals": ("Healing Hammer", "Yellow0"),
    "huskar_nothl_transfusion": ("Nothl Transfusion", "Blue2"),
    "tusk_facet_tag_team": ("Tag Team", "Blue3"),
    "winter_wyvern_heal_mana": ("Essence of the Blueheart", "Blue0"),
    "marci_sidekick": ("Sidekick", "Gray3"),
    # 7.37c — auto-registered by generate_patch_code_v2.py
    "phantom_lancer_convergence": ("Convergence", "Yellow1"),
    "death_prophet_delayed_damage": ("Mourning Ritual", "Red1"),
    # 7.37b — auto-registered by generate_patch_code_v2.py
    "lina_supercharge": ("Thermal Runaway", "Yellow0"),
    "tinker_repair_bots": ("Repair Bots", "Blue2"),
    "beastmaster_wild_hunt": ("Wild Hunt", "Red1"),
    "death_prophet_suppress": ("Suppress", "Purple2"),
    "huskar_nothl_conflagration": ("Incendiary", "Yellow0"),
    "weaver_hivemind": ("Hivemind", "Blue1"),
    "jakiro_ice": ("Liquid Frost", "Blue1"),
    "legion_commander_stonehall_plate": ("Stonehall Plate", "Yellow1"),
    "dark_willow_throwing_shade": ("Throwing Shade", "Purple1"),
    "void_spirit_aether_artifice": ("Call of the Void", "Gray3"),
    "primal_beast_romp_n_stomp": ("Romp n' Stomp", "Red0"),
    # 7.37 — auto-registered by generate_patch_code_v2.py
    "storm_spirit_shock_collar": ("Shock Collar", "Blue1"),
    "windrunner_focusfire": ("Focus Fire", "Yellow2"),
    "witch_doctor_voodoo_festeration": ("Voodoo Festeration", "Red2"),
    "beastmaster_beast_mode": ("Beast Mode", "Yellow1"),
    "templar_assassin_voidblades": ("Voidblades", "Gray3"),
    "life_stealer_rage": ("Rage", "Yellow3"),
    "spirit_breaker_bull_rush": ("Bull Rush", "Red1"),
    "lone_druid_unbearable": ("Unbearable", "Yellow1"),
    "chaos_knight_irrationality": ("Irrationality", "Gray0"),
    "medusa_mana_pact": ("Mana Pact", "Blue1"),
    "magnataur_reverse_polarity": ("Reverse Polarity", "Gray3"),
    "shredder_shredder": ("Shredder", "Green0"),
    "skywrath_mage_shield": ("Shield of the Scion", "Blue0"),
    "techies_atk_range": ("Squee's Scope", "Gray0"),
    "ember_spirit_double_impact": ("Double Impact", "Red0"),
    "arc_warden_order": ("Order", "Gray3"),
    "arc_warden_disorder": ("Disorder", "Gray0"),
    "void_spirit_phys_barrier": ("Symmetry", "Gray3"),
    "void_spirit_sanctuary": ("Sanctuary", "Purple1"),
    "marci_bodyguard": ("Bodyguard", "Blue1"),
}

# Mapping from Valve's facet_color name -> CSS gradient that EXACTLY matches
# the in-game / dota2.com patch-page facet pill. Each pill is a simple
# 2-stop `linear-gradient(to right, light, dark)` — the LEFT end is the
# tinted (themed) tone, the RIGHT end is a near-black version of the same
# hue. dota2.com positions the facet icon on the lighter LEFT side and
# the facet name text on the darker RIGHT side, so the text always lands
# on a high-contrast surface regardless of hue.
#
# Source: extracted from dota2.com/public/css/dota_react/main.css by
# resolving the hashed CSS-Module classnames in main.js (FacetColorXxx ->
# class hash -> .Background -> gradient).
_FACET_COLOR_GRADIENT = {
    "Gray0":   "linear-gradient(to right, #565C61, #1B1B21)",
    "Gray1":   "linear-gradient(to right, #6A6D73, #29272C)",
    "Gray2":   "linear-gradient(to right, #95A9B1, #3E464F)",
    "Gray3":   "linear-gradient(to right, #ADB6BE, #4E5557)",
    "Red0":    "linear-gradient(to right, #9F3C3C, #4A2040)",
    "Red1":    "linear-gradient(to right, #954533, #452732)",
    "Red2":    "linear-gradient(to right, #A3735E, #4F2A25)",
    "Yellow0": "linear-gradient(to right, #C8A45C, #6F3D21)",
    "Yellow1": "linear-gradient(to right, #C6A158, #604928)",
    "Yellow2": "linear-gradient(to right, #CAC194, #433828)",
    "Yellow3": "linear-gradient(to right, #C3A99A, #4D352B)",
    "Green0":  "linear-gradient(to right, #A2B23E, #2D5A18)",
    "Green1":  "linear-gradient(to right, #7EC2B2, #29493A)",
    "Green2":  "linear-gradient(to right, #538564, #1C3D3F)",
    "Green3":  "linear-gradient(to right, #9A9F6A, #223824)",
    "Green4":  "linear-gradient(to right, #9FAD8E, #3F4129)",
    "Blue0":   "linear-gradient(to right, #727CB2, #342D5B)",
    "Blue1":   "linear-gradient(to right, #547EA6, #2A385E)",
    "Blue2":   "linear-gradient(to right, #6BAEBC, #135459)",
    "Blue3":   "linear-gradient(to right, #94B5BA, #385B59)",
    "Purple0": "linear-gradient(to right, #B57789, #412755)",
    "Purple1": "linear-gradient(to right, #9C70A4, #282752)",
    "Purple2": "linear-gradient(to right, #675CAE, #261C44)",
}


@functools.lru_cache(maxsize=1)
def _facet_history():
    """{slug: [[first patch, colour, icon], ...]}, written from the game's files by scripts/gen/gen_facet_history.py."""
    path = pathlib.Path(__file__).resolve().parent.parent / "data" / "rules" / "facet_history.json"
    return json.loads(path.read_text(encoding="utf-8"))


def facet_look(slug, version=None):
    """(name, colour, icon) of a facet as its patch had it: the game changes them (Batrider's Arsonist is Red up to 7.38c, Yellow
    from 7.39). The page's own patch when no version is given; FACETS alone for a facet the game's files do not have."""
    from .images import _FACET_ICONS
    from .meta import RELEASE_HISTORY
    from .state import _State
    name, colour = FACETS[slug]
    known = _FACET_ICONS.get(slug)
    icon = known[1] if isinstance(known, list) and len(known) > 1 else None
    runs = _facet_history().get(slug)
    if runs:
        order = [p["version"] for p in reversed(RELEASE_HISTORY)]
        version = version or _State.current_patch_version
        run = runs[-1]
        if version in order:
            run = next((r for r in reversed(runs) if order.index(r[0]) <= order.index(version)), runs[0])
        colour, icon = run[1], run[2] or icon
    return name, colour, icon


def facet_badge(facet_slug):
    """Render the facet pill for a Valve facet slug like
    "broodmother_necrotic_webs". Looks up name + color in FACETS and emits
    a gradient-styled square chip matching the tag-badge geometry.

    Usage:
        W(li(facet_badge("broodmother_necrotic_webs") +
             " Max Charges decreased from 4/6/8/10 to 3/5/7/9",
             b([4,6,8,10], [3,5,7,9])))
    """
    if facet_slug not in FACETS:
        raise KeyError(
            f"Unknown facet slug {facet_slug!r}. Add it to FACETS — "
            f"run scripts/fetch/fetch_facets.py <patch> to grab the live data."
        )
    name, color, _icon = facet_look(facet_slug)
    grad = _FACET_COLOR_GRADIENT.get(color, _FACET_COLOR_GRADIENT["Gray1"])
    return (f'<span class="badge facet-badge" '
            f'style="background-image:{grad}">{name}</span>')


def bt(old, new, tag="REWORK"):
    """A clock time or a value whose change is neither better nor worse in itself (7.42 Tormentor "Initial spawn time
    decreased from 20:00 to 15:00"): its tag and the % in the neutral colour (owner 2026-11-19: "нет % разницы").
    old / new: numbers or "MM:SS"."""
    def secs(v):
        if isinstance(v, str) and ":" in v:
            m, s = v.split(":")
            return int(m) * 60 + int(s)
        return float(v)
    a, z = secs(old), secs(new)
    if not a or a == z:
        return t(tag)
    pct = (z - a) / a * 100
    return t(tag) + f'<span class="badge-group"><span class="badge neutral">{"+" if pct > 0 else "−"}{abs(pct):.0f}%</span></span>'


def t(tag):
    """Text-only tag for non-numeric changes.
    NEW (mechanic/property the entity didn't have before) is treated as a buff
    for filter purposes — data-overall='buff' so the BUFF filter also catches it."""
    cls_map = {
        "BUFF":   ("buff-text", "buff"),
        "NERF":   ("nerf-text", "nerf"),
        "REWORK": ("rework",    "rework"),
        "SWAP":   ("swap",      "swap"),       # a talent replaced by another in the same slot
        "MISC":   ("misc",      "misc"),
        "QoL":    ("qol",       "qol"),
        "NEW":    ("new",       "new"),
        "DEL":    ("del",       "del"),
        # Valve's wink at a coming event (owner 2026-11-19, 7.42 "Y'ai 'ng'ngah, Shuggoth h'ee…"): no gain, no loss —
        # outside the filters (patch/page.py), the change cells and the weights (row_scores._DYN_TAG_WHITELIST)
        "TEASER": ("teaser",    "teaser"),
    }
    color_cls, tag_id = cls_map[tag]
    if tag == "NEW":
        extra = ' data-overall="buff"'   # NEW counts as buff for filtering
    elif tag == "DEL":
        extra = ' data-overall="nerf"'   # DEL (removed) counts as nerf
    else:
        extra = ''
    return f'<span class="badge {color_cls}" data-tag="{tag_id}"{extra}>{tag}</span>'


def rank_step(values, ultimate=True):
    """OLD-side old_fn for an innate that USED to scale with an ability's RANK
    but was rescaled to scale with HERO level ("No longer levels with <ability>").

    Returns fn(hero_level) that yields the OLD value at the hero level where you
    would have had that ability rank, so a per-hero-level table compares against
    the corresponding rank-upgrade level instead of the old max (which falsely
    reads as a nerf). `values` = the old per-rank list, e.g. [12.5, 15, 17.5, 20].

    ultimate=True  -> ranks unlock at hero levels 6/12/18 (values[0] is the
                      pre-ultimate value at levels 1-5).
    ultimate=False -> normal ability, ranks at hero levels 1/3/5/7.
    """
    ups = [6, 12, 18] if ultimate else [3, 5, 7]

    def fn(L):
        idx = 0
        for k, thr in enumerate(ups, start=1):
            if L >= thr:
                idx = k
        return float(values[min(idx, len(values) - 1)])

    return fn


def scale_pill(formula_text, fn, levels=None, value_fmt="{:g}",
               level_prefix='L', jump_at=20, level_fmt=None, axis_label=''):
    """Single-formula scaling pill (no old<->new comparison).
    Returns (trigger_html, table_html). Caller embeds `trigger` inline in
    description text where the formula appears; appends `table` after the
    description rows. Use for brand-new abilities whose scaling shouldn't
    be diffed against a previous version."""
    if levels is None:
        levels = step_levels(formula_text)
        if levels is not None:
            jump_at = None
        else:
            levels = list(DEFAULT_LEVELS)
    elif isinstance(levels, int):
        levels = list(range(1, levels + 1))
    _formula_id_counter[0] += 1
    fid = f"f{_formula_id_counter[0]}"
    trigger = f'<span class="formula-trigger" data-formula="{fid}">{formula_text}</span>'

    def cls_for(L):
        return ' class="lvl-jump"' if L == jump_at else ''

    head_cells = "".join(f'<th{cls_for(L)}>{level_fmt(L) if level_fmt else f"{level_prefix}{L}"}</th>' for L in levels)
    val_cells  = "".join(f'<td{cls_for(L)}>{value_fmt.format(fn(L))}</td>' for L in levels)
    table = (
        f'<table class="formula-table{" lvl-default" if levels == DEFAULT_LEVELS else ""}" id="{fid}" hidden>'
        f'<thead><tr><th>{axis_label}</th>{head_cells}</tr></thead>'
        f'<tbody><tr><th class="row-label-new">value</th>{val_cells}</tr></tbody>'
        f'</table>'
    )
    return trigger, table
