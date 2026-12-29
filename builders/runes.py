"""Build runes.html — the "Runes" page (Materials → Mechanics; owner 2026-10-28 "страница рун", 2026-11-22 "вкладка «Руны»",
mockup approved 2026-12-29):
  * When and where: a list of the patches; the chosen one shows its map with the rune spots (red dashed — where a spot was,
    green — where it went), the first 20 minutes as lines and what that patch changed. src/js/runes.js switches them;
  * a card per rune: what it does now, how long, and its changes since 7.08 as a table.
Data: data/rules/runes.json (texts, clock, history), data/map/rune_spots.json + icons/maps/runes/ (scripts/gen/rune_maps.py).

    python builders/runes.py
"""
from __future__ import annotations

import json as _json
import sys as _sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_HERE))
_sys.path.insert(0, str(_HERE / "builders"))

from item_potency import _esc, _section, page_shell  # noqa: E402
from terrain import MAP_VB, _load_map_meta, _projector  # noqa: E402
from patch.atomic_write import atomic_write_text  # noqa: E402
from patch.badges import t  # noqa: E402
from patch.meta import PATCHES, RELEASE_HISTORY  # noqa: E402
from patch.versions import version_key  # noqa: E402

RULES = _HERE / "data" / "rules" / "runes.json"
SPOTS = _HERE / "data" / "map" / "rune_spots.json"
LAST_MINUTE = 20                 # the clock's right end; src/css/runes.css .rn-ev divides by it
POWER_EVERY = 2
WISDOM_EVERY, WISDOM_XP = 7, 280
WATER_MINUTES = (2, 4)
LONGEST = 75                     # the bar of a rune's duration is full at this many seconds
MAP_ICON = {"power": 23}         # px on the map, the others 18 (owner 2026-12-29: smaller); its picture has wide empty edges
MOVED = 250                      # game units: a smaller shift is not seen on a map this size
# the map grew in 7.33: older pictures have a wide black frame, cut to this part (percent: from, size)
OLD_FRAME, FULL_FRAME = (8, 84), (0, 100)
FIRST_BIG_MAP = "7.33"


def _patch(version):
    """The patch's number, a link where the site has its page."""
    pages = {p["version"] for p in PATCHES if p.get("filename")}
    if version in pages:
        return f'<a class="rn-ver" href="patches/{version}.html">{version}</a>'
    return f'<span class="rn-ver">{version}</span>'


def _text(s):
    return _esc(s).replace("-&gt;", '<span class="rn-to">&rarr;</span>')


def _icon(key, size, cls=""):
    return f'<img class="rn-ico{f" {cls}" if cls else ""}" src="icons/runes/{key}.png" width="{size}" height="{size}" alt="">'


def _minutes(n):
    return "minute" if n == 1 else f"{n} minutes"


# ---- a table of changes: the patch and the tag on its two sides, the words between ----
def _changes_table(rows):
    out, seen = [], set()
    for version, tag, text in rows:
        cell = ""
        if version not in seen:
            seen.add(version)
            span = sum(r[0] == version for r in rows)
            cell = f'<td class="rn-c-ver" rowspan="{span}">{_patch(version)}</td>'
        out.append(f'<tr>{cell}<td>{_text(text)}</td><td class="rn-c-tag">{t(tag)}</td></tr>')
    return f'<table class="rn-changes">{"".join(out)}</table>'


def _two_tables(rows):
    """Side by side, cut between two patches as near to the middle as it goes."""
    cuts = [k for k in range(1, len(rows)) if rows[k][0] != rows[k - 1][0]]
    cut = min(cuts, key=lambda k: abs(k - len(rows) / 2))
    return f'<div class="rn-two">{_changes_table(rows[:cut])}{_changes_table(rows[cut:])}</div>'


# ---- When and where ----
def gold(bounty, minute):
    """What a bounty rune that appears at this minute gives."""
    return bounty["first"] if minute == 0 else bounty["base"] + bounty["add"] * (minute // bounty["per"])


def _gold_rule(b):
    rule = f'{b["base"]} + {b["add"]} per {_minutes(b["per"])}'
    if b["to"] == "ally":
        return f"{rule}, to every ally"
    return f"{rule}, to the taker" if b["first"] != 40 else f'{b["first"]} to every ally, then {rule} to the taker'


def _event(minute, body, under=""):
    return (f'<div class="rn-ev" style="--m:{minute}"><span class="rn-ev-ico">{body}</span><time>{minute}:00</time>'
            f'{f"<b>{under}</b>" if under else ""}</div>')


def _lane(name, note, events, cls=""):
    return (f'<div class="rn-lane{cls}"><div class="rn-lane-name"><b>{name}</b><span>{_esc(note)}</span></div>'
            f'<div class="rn-track">{events}</div></div>')


def _times(n):
    return f"<em>&times;{n}</em>"


def _clock(period, places):
    b, power = period["bounty"], period["power"]
    # since the water runes came, the river gets bounty runes only at 0:00, at its two power rune spots
    at_start = places + (2 if period["water"] else 0)
    out = _lane("Bounty", _gold_rule(b), "".join(
        _event(m, _icon("bounty", 28) + _times(at_start if m == 0 else places), gold(b, m))
        for m in range(0, LAST_MINUTE + 1, b["every"])))
    river = "".join(_event(m, _icon("water", 28) + _times(2)) for m in WATER_MINUTES) if period["water"] else ""
    river += f'<div class="rn-band" style="--m:{power["first"]}"></div>' + _event(power["first"], _icon("power", 34, "rn-big"))
    river += "".join(_event(m, "<i></i>") for m in range(power["first"] + POWER_EVERY, LAST_MINUTE + 1, POWER_EVERY))
    note = f"a power rune every {_minutes(POWER_EVERY)} at one of the two spots" + (f', {power["note"]}' if power["note"] else "")
    out += _lane("Water and power" if period["water"] else "Power", note, river, " rn-low")
    if period["wisdom"]:
        out += _lane("Wisdom", f"{WISDOM_XP} experience per {_minutes(WISDOM_EVERY)}", "".join(
            _event(m, _icon("wisdom", 28) + _times(2), WISDOM_XP * m // WISDOM_EVERY)
            for m in range(WISDOM_EVERY, LAST_MINUTE + 1, WISDOM_EVERY)))
    return out


def _is_far(spot, others):
    return all((spot[0] - o[0]) ** 2 + (spot[1] - o[1]) ** 2 > MOVED ** 2 for o in others)


def _map(version, now, before, project):
    lo, size = OLD_FRAME if version_key(version.partition("-")[0]) < version_key(FIRST_BIG_MAP) else FULL_FRAME

    def at(spot):
        x, y = (100 * v / MAP_VB for v in project(*spot))
        return f"left:{(x - lo) / size * 100:.2f}%;top:{(y - lo) / size * 100:.2f}%"

    marks = was = ""
    for kind, spots in now.items():
        old = before.get(kind, []) if before else None
        for s in spots:
            moved = " rn-moved" if old is not None and _is_far(s, old) else ""
            marks += f'<span class="rn-spot{moved}" style="{at(s)}">{_icon(kind, MAP_ICON.get(kind, 18))}</span>'
        was += "".join(f'<i class="rn-was" style="{at(s)}"></i>' for s in old or () if _is_far(s, spots))
    frame = f"width:{1e4 / size:.1f}%;margin:-{lo / size * 100:.1f}%"
    return (f'<div class="rn-map"><img src="icons/maps/runes/{version}.webp" style="{frame}" alt="Rune spots on the map" loading="lazy">'
            f'{marks}{was}</div>')


def period_name(periods, k):
    """"7.33 – 7.37e": from the period's first patch to the last one before the next period; "7.39 – now"."""
    first = periods[k]["from"]
    if k == len(periods) - 1:
        return f"{first} – now"
    versions = sorted((p["version"] for p in RELEASE_HISTORY), key=version_key)
    last = versions[versions.index(periods[k + 1]["from"]) - 1]
    return first if last == first else f"{first} – {last}"


def _when_and_where(periods, all_spots):
    project = _projector(_load_map_meta())
    newest = len(periods) - 1
    panes = ""
    for k, p in enumerate(periods):
        now = all_spots[p["map"]]
        before = all_spots[periods[k - 1]["map"]] if k else None
        changes = _changes_table([[p["from"], *c] for c in p["changes"]])
        panes += (f'<div class="rn-pane" data-runes="{k}"{"" if k == newest else " hidden"}>{_map(p["map"], now, before, project)}'
                  f'<div class="rn-side">{_clock(p, len(now["bounty"]))}{changes}</div></div>')
    options = "".join(f'<option value="{k}">{period_name(periods, k)}</option>' for k in reversed(range(len(periods))))
    return ('<section class="ipot-sec ipot-rule rn-when"><div class="rn-pick"><h3 class="ipot-title">When and where</h3>'
            f'<select class="cal-mode-select" id="runes-patch" aria-label="Patch" autocomplete="off">{options}</select></div>{panes}</section>')


# ---- the cards ----
def _card(rune, wide=False):
    seconds = rune.get("seconds")
    numbers = "".join(f"<div><b>{_esc(a)}</b><span>{_esc(b)}</span></div>" for a, b in rune["numbers"])
    numbers = f'<div class="rn-nums">{numbers}</div>' if numbers else ""
    right = f'<span class="rn-sec">{seconds}s</span>' if seconds else f'<span class="rn-at">{_esc(rune["when"])}</span>'
    bar = f'<div class="rn-bar"><i style="width:{100 * seconds / LONGEST:.0f}%"></i></div>' if seconds else ""
    note = f'<p>{_esc(rune["note"])}</p>' if rune.get("note") else ""
    cls = f'ipot-rule rn-card rn-{rune["key"]}' + (" rn-wide" if wide else "") + (" rn-gone" if rune.get("removed") else "")
    return (f'<article class="{cls}"><header>{_icon(rune["key"], 56)}<h4>{_esc(rune["name"])}</h4>{numbers if wide else ""}{right}</header>'
            f'{bar}{"" if wide else numbers}{note}{(_two_tables if wide else _changes_table)(rune["history"])}</article>')


def _cards(runes, group):
    return f'<div class="rn-grid">{"".join(_card(r, wide=r["key"] == "bounty") for r in runes if r["group"] == group)}</div>'


def render_html() -> str:
    rules = _json.loads(RULES.read_text(encoding="utf-8"))
    spots = _json.loads(SPOTS.read_text(encoding="utf-8"))
    runes = rules["runes"]
    body = ('<div class="tag-marks rn-page">' + _when_and_where(rules["periods"], spots)
            + _section("Current bounty and water", _cards(runes, "bounty"))
            + _section("Current power runes", _cards(runes, "power")) + "</div>")
    return page_shell("runes", "Runes", body)


def main() -> int:
    html = render_html()
    cards = html.count("<article")
    if cards < 9:                                    # a page with no cards is a broken build, not "0 results"
        raise RuntimeError(f"runes.html: {cards} cards — data/rules/runes.json did not load")
    out = _HERE / "dist" / "runes.html"
    out.parent.mkdir(exist_ok=True)
    atomic_write_text(out, html)
    print(f"  -> dist/runes.html: {len(html):,} bytes ({cards} runes, {html.count('rn-pane')} periods)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
