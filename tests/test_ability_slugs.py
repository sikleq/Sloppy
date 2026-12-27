"""Local mirror of the CI 'ability slugs registered in known_exceptions' audit.

Every ability(slug="X") in content/*.py must resolve to either abilities_slim.json
(the datafeed-derived slug set) or an entry in patch/known_exceptions.py. This ran
only in CI before, so a bad slug (e.g. a generator-invented one) passed locally and
failed the build. Running it as a test catches it before push.
"""
import ast
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from patch.known_exceptions import (  # noqa: E402
    KNOWN_NON_DATAFEED_ABILITIES,
    KNOWN_ICON_URL_PSEUDO_SLUGS,
    KNOWN_SYNTHETIC_SUBBLOCKS,
)

def _slugs(text):
    """slug="…" of every …ability(…) call. By the syntax tree: a pattern stopped at the ")" of a title like
    "Whirling Axes (Ranged)" and never saw its slug (audit 2026-12-27)."""
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id.endswith("ability"):
            for k in node.keywords:
                if k.arg == "slug" and isinstance(k.value, ast.Constant) and k.value.value:
                    yield k.value.value


def test_a_title_with_brackets_is_read_too():
    assert list(_slugs('W(ability("Whirling Axes (Ranged)", slug="troll_x"))')) == ["troll_x"]


def _exempt_slugs():
    return (
        {s for _, s in KNOWN_NON_DATAFEED_ABILITIES}
        | KNOWN_ICON_URL_PSEUDO_SLUGS
        | KNOWN_SYNTHETIC_SUBBLOCKS
    )


def test_all_ability_slugs_registered():
    slim = set(json.load(open(os.path.join(ROOT, "data", "abilities_slim.json"),
                               encoding="utf-8")).keys())
    exempt = _exempt_slugs()
    content_dir = os.path.join(ROOT, "content")
    issues = []
    for fn in sorted(os.listdir(content_dir)):
        if not fn.endswith(".py"):
            continue
        text = open(os.path.join(content_dir, fn), encoding="utf-8").read()
        for slug in _slugs(text):
            if slug not in slim and slug not in exempt:
                issues.append(f'{fn}: slug "{slug}" not in abilities_slim.json '
                              f'and not in KNOWN_NON_DATAFEED_ABILITIES')
    assert not issues, (
        "Unregistered ability slug(s) — add (HeroName, slug) to "
        "KNOWN_NON_DATAFEED_ABILITIES in patch/known_exceptions.py, or fix the "
        "slug to a real datafeed name:\n  " + "\n  ".join(issues)
    )
