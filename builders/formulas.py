"""Build formulas.html — the "Formulas" page (Materials → Mechanics; owner 2026-10-27 "запоминать все формулы … пригодится на
отдельной страничке", mockup approved 2026-12-29): the game's formulas by group; each with fields to change, a line and a table of
its numbers by patch. The page carries the data, src/js/formulas.js counts and draws.
Data: data/rules/formulas.json. A formula's versions are newest first: [patch, expression, "other"?]; patch "now" — since when is
not known, "" — before the patch of the row above; "other" — other variables, no numbers; "@name" — a table by level.

    python builders/formulas.py
"""
from __future__ import annotations

import json as _json
import math as _math
import re as _re
import sys as _sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent.parent
_sys.path.insert(0, str(_HERE))
_sys.path.insert(0, str(_HERE / "builders"))

from item_potency import _esc, page_shell  # noqa: E402
from patch.atomic_write import atomic_write_text  # noqa: E402
from patch.meta import PATCHES, RELEASE_HISTORY  # noqa: E402
from patch.versions import version_key  # noqa: E402

RULES = _HERE / "data" / "rules" / "formulas.json"
FUNCTIONS = {"floor": _math.floor, "max": max, "abs": abs}
LEVELS = 30
AT_LEAST = 40                    # fewer formulas than this is a broken file, not a short page
_NAME = _re.compile(r"[A-Za-z]\w*")
_SAFE = _re.compile(r"[\w\s.,()+*/-]+")


def load() -> dict:
    return _json.loads(RULES.read_text(encoding="utf-8"))


def columns(formula):
    first, last, step = formula["columns"]
    return [first + step * i for i in range(round((last - first) / step) + 1)]


def value(rules, formula, version, given):
    """The number the game gets; src/js/formulas.js counts the same way (tests/test_formulas_page.py compares the two)."""
    expr = formula["versions"][version][1]
    env = {}
    for name, x in {**formula["start"], **given}.items():
        v = rules["variables"][name]
        env[name] = max(v["min"], min(v["max"], x))
        if env[name] < v.get("zero_below", -_math.inf):
            return 0
    if expr.startswith("@"):
        return rules["tables"][expr[1:]][int(env["Level"]) - 1]
    found = eval(expr, {"__builtins__": {}}, {**FUNCTIONS, **env})          # our own data, checked by check()
    return found if "decimals" in formula else _math.floor(found + 1e-9)


def _check_versions(rules, f):
    known = {p["version"] for p in RELEASE_HISTORY}
    named = [v[0] for v in f["versions"] if v[0] not in ("", "now")]
    if set(named) - known:
        raise ValueError(f"{f['id']}: no such patch {sorted(set(named) - known)}")
    if named != sorted(set(named), key=version_key, reverse=True):
        raise ValueError(f"{f['id']}: versions must go newest first")
    if any(v[0] == "" for v in f["versions"][:-1]) or f["versions"][0][0] == "":
        raise ValueError(f'{f["id"]}: "" (before …) is only for the last of several versions')
    for _patch, expr, *other in f["versions"]:
        if expr.startswith("@"):
            if len(rules["tables"][expr[1:]]) != LEVELS:
                raise ValueError(f"{expr}: not {LEVELS} levels")
            continue
        names = set(_NAME.findall(expr)) - set(FUNCTIONS)
        allowed = set(rules["variables"]) if other else set(f["start"])
        if not _SAFE.fullmatch(expr) or names - allowed:
            raise ValueError(f"{f['id']}: {expr!r} has something unknown {sorted(names - allowed)}")


def check(rules):
    """A wrong file stops the build: the page would only show an empty chart."""
    formulas = rules["formulas"]
    if len(formulas) < AT_LEAST:
        raise RuntimeError(f"formulas.html: {len(formulas)} formulas — data/rules/formulas.json did not load")
    if len({f["id"] for f in formulas}) != len(formulas):
        raise ValueError("formulas.json: two formulas with one id")
    if list(dict.fromkeys(f["group"] for f in formulas)) != rules["groups"]:
        raise ValueError("formulas.json: the formulas must stand by group, in the order of groups")
    for f in formulas:
        if f["x"] not in f["start"] or set(f["start"]) - set(rules["variables"]):
            raise ValueError(f"{f['id']}: start must have x and only known variables")
        _check_versions(rules, f)
        for x in columns(f):
            value(rules, f, 0, {f["x"]: x})


def _menu(rules):
    """The list on the left; one group open at a time (src/js/formulas.js)."""
    out = []
    for g in rules["groups"]:
        items = "".join(f'<button type="button" data-id="{f["id"]}">{_esc(f["name"])}</button>' for f in rules["formulas"] if f["group"] == g)
        out.append(f'<div class="fm-group" data-group="{g}"><button type="button" class="fm-gname">{g}</button><div class="fm-items">{items}</div></div>')
    return f'<nav class="ipot-rule fm-list" aria-label="Formulas">{"".join(out)}</nav>'


def _select(rules):
    """The same list on a narrow screen."""
    out = []
    for g in rules["groups"]:
        options = "".join(f'<option value="{f["id"]}">{_esc(f["title"])}</option>' for f in rules["formulas"] if f["group"] == g)
        out.append(f'<optgroup label="{g}">{options}</optgroup>')
    return f'<select class="cal-mode-select fm-select" aria-label="Formula" autocomplete="off">{"".join(out)}</select>'


def render_html() -> str:
    rules = load()
    check(rules)
    data = {k: rules[k] for k in ("variables", "tables", "formulas")}
    data["pages"] = [p["version"] for p in PATCHES if p.get("filename")]
    blob = _json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return page_shell("formulas", "Formulas", f'<div class="fm-page">{_menu(rules)}{_select(rules)}<div class="fm-cards"></div></div>'
                      f'<script type="application/json" id="formulas-data">{blob}</script>')


def main() -> int:
    html = render_html()
    out = _HERE / "dist" / "formulas.html"
    out.parent.mkdir(exist_ok=True)
    atomic_write_text(out, html)
    print(f"  -> dist/formulas.html: {len(html):,} bytes ({html.count('<option')} formulas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
