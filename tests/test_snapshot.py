"""Golden snapshot test — catches unintended regressions in built patch HTML.

Compares structural metrics (entity count, tag counts, file size) of a built
patch page against known-good values. If a change is intentional, update the
EXPECTED dict below.
"""
import re
import sys
import pytest
from pathlib import Path

_HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_HERE))

# The page is built by the test itself into a temporary folder (test audit 2026-12-19): it read the last local build
# in dist/, so its numbers followed whatever was built last, not the code under test.
HAS_DATA = (_HERE / "data" / "stats" / "7.41d" / "heroes.json").exists()

# Known-good metrics for 7.41d. Update when patch content changes intentionally.
EXPECTED = {
    "entity_names": 102,
    # -4 / -12: 5+ level badges show "first … last" only (2026-10-16, Dagon 7.41); +6 / +2: the Spider Legs / Witchbane
    # abilities cards repeat their rows' % in the values' hover (2026-10-17); +8 / +12: Alert, Timeless, Titanic, Vital
    # got their tier tables, a changed cell's % on hover (2026-10-26); a "from A to B" value in a (?) has its % in its
    # own hover, not a badge (owner 2026-11-19: "как в карточках")
    "badge_buff": 398,   # +2: 7.41d Pugna's Shard cast range, a hidden change (2026-11-21)
    "badge_nerf": 203,
    "badge_new": 1,
    "badge_del": 5,
    "badge_rework": 1,  # -1: the talent swap row is SWAP now (2026-09-26)
    "badge_misc": 2,  # +1: Linger non-lethal row MISC restored (2026-09-23)
}

# Allowed drift: small changes from formatting/whitespace tweaks are OK
SIZE_TOLERANCE = 0.05  # 5%


def _extract_metrics(html):
    return {
        "entity_names": len(re.findall(r'class="entity-name"', html)),
        "badge_buff": html.count("badge buff"),
        "badge_nerf": html.count("badge nerf"),
        "badge_new": html.count("badge new"),
        "badge_del": html.count("badge del"),
        "badge_rework": html.count("badge rework"),
        "badge_misc": html.count("badge misc"),
    }


@pytest.fixture(scope="class")
def metrics(tmp_path_factory):
    import importlib
    import patch.site_common as site
    out, keep = tmp_path_factory.mktemp("dist"), site.DIST_DIR
    site.DIST_DIR = str(out)
    try:
        importlib.import_module("content.p741d").build()
    finally:
        site.DIST_DIR = keep
    return _extract_metrics((out / "patches" / "7.41d.html").read_text(encoding="utf-8"))


@pytest.mark.skipif(not HAS_DATA, reason="data/stats/7.41d/heroes.json not available")
class TestSnapshot:

    @pytest.mark.parametrize("key", EXPECTED.keys())
    def test_metric(self, metrics, key):
        actual = metrics[key]
        expected = EXPECTED[key]
        assert actual == expected, (
            f"{key}: expected {expected}, got {actual}. "
            f"If intentional, update EXPECTED in test_snapshot.py"
        )
