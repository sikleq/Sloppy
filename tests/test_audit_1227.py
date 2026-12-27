"""Guards of the audit of 2026-12-27: what a new patch may leave behind, and the weight of the big tables."""
import datetime
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from builders import mr_table as mt  # noqa: E402
from tools import new_patch, notes_refresh, patch_check  # noqa: E402

DAY = datetime.date(2026, 11, 24)
FULL = {"versions": {"7.42": {}, "7.42a": {}}}


def _status(today, fetched, adoption=FULL, neutral=FULL):
    return patch_check.weights_status("7.42a", DAY, today, {"fetched": fetched}, adoption, neutral)


def test_weights_are_judged_by_the_date_in_the_data():
    after = datetime.date(2026, 12, 27)
    assert _status(after, "2026-12-12")[0] == "OK"
    status, note = _status(after, "2026-11-25")                 # the day after the patch: no matches of it yet
    assert status == "WARN" and "due since 2026-12-08" in note
    assert _status(datetime.date(2026, 11, 30), "2026-11-01")[0] == "OK"      # not due yet
    assert "no item purchases" in _status(after, "2026-12-12", adoption={"versions": {}})[1]
    assert "build_neutral_share" in _status(after, "2026-12-12", neutral={"versions": {}})[1]


def test_patch_check_names_a_reference_table_that_stopped_at_an_older_patch(monkeypatch):
    real = patch_check._json

    def old(path):
        name = os.path.basename(path)
        if name == "neutral_tier_times.json":
            return {"versions": {"7.41": {}}}
        if name == "abilities_not_in_game.json":
            return {"abilities": {"x": {"last": "7.41f"}}}
        return {} if name == "creep_since.json" else real(path)
    assert all(r[2][0] == "OK" for r in patch_check.check_reference("7.42"))
    monkeypatch.setattr(patch_check, "_json", old)
    monkeypatch.setattr(patch_check, "_new_neutrals", lambda v: {"npc_dota_neutral_tadpole"})
    rows = list(patch_check.check_reference("7.42"))
    assert len(rows) == 3 and all(r[2][0] == "MISSING" for r in rows), rows


def test_the_new_patch_command_rebuilds_the_reference_tables_and_reads_the_notes():
    names = [s.name for s in new_patch.plan("9.01", "01.01.2099", "gametracking")]
    for step in ("creep_since", "neutral_tiers", "ability_registry"):
        assert names.index("store") < names.index(step) < names.index("build")
    assert names.index("notes") < names.index("check")


def test_changed_notes_do_not_stop_the_command_but_fail_it(monkeypatch, capsys):
    ran = []
    monkeypatch.setattr(new_patch, "_run", lambda step, v, d: ran.append(step.name) or int(step.name == "notes"))
    assert new_patch.main(["7.41f", "--source", "gametracking", "--from", "notes"]) == 1
    assert ran == ["notes", "check"] and "notes_refresh.py <v> --write" in capsys.readouterr().out


@pytest.fixture
def notes_store(monkeypatch, tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "7.42_datafeed.json").write_text('{"generic": [{"note": "every minute"}]}', encoding="utf-8")
    monkeypatch.setattr(notes_refresh, "ROOT", tmp_path)
    return tmp_path


def test_notes_refresh_fails_until_the_new_words_are_stored(monkeypatch, notes_store):
    monkeypatch.setattr(notes_refresh, "fetch", lambda v: {"generic": [{"note": "every cycle"}]})
    assert notes_refresh.main(["7.42"]) == 1
    assert notes_refresh.main(["7.42", "--write"]) == 0
    assert notes_refresh.main(["7.42"]) == 0
    assert notes_refresh.main(["7.43"]) == 1                    # no snapshot: nothing was compared, so not a success


def test_a_line_that_left_one_hero_is_found_though_another_hero_has_the_same_words():
    """218 of 7.42's 1682 notes share their text with another note."""
    line = {"note": "Base Armor increased by 1"}
    both = {"heroes": [{"hero_id": 1, "hero_notes": [line]}, {"hero_id": 2, "hero_notes": [line]}]}
    one = {"heroes": [{"hero_id": 1, "hero_notes": [line]}, {"hero_id": 2, "hero_notes": []}]}
    removed, added = notes_refresh.diff(both, one)
    assert [t for t, _ in removed] == ["Base Armor increased by 1"] and not added
    removed, added = notes_refresh.diff(one, both)
    assert [t for t, _ in added] == ["Base Armor increased by 1"] and not removed


def test_latest_takes_the_newest_patches():
    from patch.meta import RELEASE_HISTORY
    assert notes_refresh.latest(2) == [r["version"] for r in RELEASE_HISTORY[:2]]
    assert notes_refresh.main(["--latest"]) == 2


def test_the_daily_check_reads_the_notes_and_git_takes_their_snapshots():
    assert "notes_refresh.py --latest 4" in (ROOT / ".github/workflows/audit-live.yml").read_text(encoding="utf-8")
    for v in notes_refresh.latest(4):
        assert (ROOT / "data" / f"{v}_datafeed.json").exists(), f"git add data/{v}_datafeed.json"


def test_a_table_icon_is_its_small_copy_when_there_is_one():
    assert mt.thumb("icons/heroes/axe.png") == "icons/_t/heroes/axe.webp"
    assert mt.thumb("../icons/items/blink.png") == "../icons/_t/items/blink.webp"
    assert mt.thumb("icons/heroes/no_such_hero.png") == "icons/heroes/no_such_hero.png"
    assert mt.thumb("icons/misc/innate_icon.png") == "icons/misc/innate_icon.png"
    assert 'src="icons/_t/heroes/axe.webp"' in mt.icon("icons/heroes/axe.png", width=256, height=144)


@pytest.mark.parametrize("page", ["aoe_increase", "heroes_dyn", "heroes_stats"])
def test_the_big_tables_do_not_load_full_size_icons(page):
    path = ROOT / "dist" / f"{page}.html"
    if not path.exists():
        pytest.skip("site not built")
    big = {s for s in re.findall(r'src="(icons/(?:heroes|abilities)/[^"]+\.png)"', path.read_text(encoding="utf-8"))
           if mt.thumb(s) != s}
    assert not big, f"{len(big)} full-size icons, e.g. {sorted(big)[:3]}"
