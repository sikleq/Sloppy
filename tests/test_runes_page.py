"""The Runes page (builders/runes.py, owner 2026-12-29): its data stay true to Valve's notes and the map files, and a new patch that
touches runes or moves their spots fails here instead of leaving the page behind in silence."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "builders")]

import runes  # noqa: E402
from patch.meta import RELEASE_HISTORY  # noqa: E402
from patch.versions import version_key  # noqa: E402

RULES = json.loads(runes.RULES.read_text(encoding="utf-8"))
SPOTS = json.loads(runes.SPOTS.read_text(encoding="utf-8"))
PERIODS, RUNES = RULES["periods"], {r["key"]: r for r in RULES["runes"]}
RUNE = re.compile(r"\brunes?\b", re.I)
TAGS = {"BUFF", "NERF", "REWORK", "NEW", "DEL"}


def rune_notes(general):
    """The General section's rows about runes: with the word, or under a sub-title that has it (7.38 "Bounty Runes", 7.40 "Runes")."""
    out = []
    for block in general or ():
        under = bool(RUNE.search(block.get("title") or ""))
        for row in block.get("generic") or ():
            text = row.get("note") or ""
            if "Subtitle" in text:
                under = bool(RUNE.search(text))
            elif under or RUNE.search(text):
                out.append(re.sub(r"<[^>]+>", "", text).strip())
    return [s for s in out if s]                    # a row of markup alone (7.40) is only a gap


def _general(o):
    if isinstance(o, dict):
        if "general_notes" in o:
            return o["general_notes"]
        for v in o.values():
            found = _general(v)
            if found is not None:
                return found
    return None


def test_every_patch_note_about_runes_was_read():
    """Only the patches whose notes are here: git holds a few of the files (the newest patches' among them), the owner's disk all."""
    now = {}
    for path in ROOT.glob("data/7.*_datafeed.json"):
        now[path.name.split("_")[0]] = rune_notes(_general(json.loads(path.read_text(encoding="utf-8"))))
    assert sum(map(bool, now.values())) >= 3, "the notes were not read"
    changed = {v: notes for v, notes in now.items() if len(notes) != RULES["seen"].get(v, 0)}
    assert not changed, ("read these notes, bring data/rules/runes.json up to date (numbers, history, a new period if the clock or the "
                         f"spots changed), then write their number into its \"seen\": {json.dumps(changed, ensure_ascii=False, indent=1)}")


def test_the_last_period_has_the_spots_of_the_newest_map():
    files = {p.stem.split("_")[1]: p for p in ROOT.glob("data/map/mapdata_7*.json")}
    newest = max(files, key=lambda c: (version_key(f"7.{c.split('-')[0][1:]}"), int((c.split("-v") + ["1"])[1])))
    data = json.loads(files[newest].read_text(encoding="utf-8"))["data"]
    kinds = {"bounty": "dota_item_rune_spawner_bounty", "power": "dota_item_rune_spawner_powerup", "wisdom": "dota_item_rune_spawner_xp"}
    now = {k: sorted([s["x"], s["y"]] for s in data[c]) for k, c in kinds.items() if data.get(c)}
    assert now == SPOTS[PERIODS[-1]["map"]], (f"the map {newest} moved the rune spots: add a period to data/rules/runes.json, "
                                              "then python scripts/gen/rune_maps.py")


def test_periods_follow_each_other_and_have_their_map():
    froms = [p["from"] for p in PERIODS]
    versions = {p["version"] for p in RELEASE_HISTORY}
    assert froms == sorted(set(froms), key=version_key) and set(froms) <= versions and froms[0] == "7.08"
    for p in PERIODS:
        assert (ROOT / "icons" / "maps" / "runes" / f'{p["map"]}.webp').exists(), p["map"]
        assert bool(SPOTS[p["map"]].get("wisdom")) == p["wisdom"], p["from"]
        assert len(SPOTS[p["map"]]["power"]) == 2 and len(SPOTS[p["map"]]["bounty"]) in (2, 4)
        assert p["changes"] and all(tag in TAGS for tag, _ in p["changes"])


@pytest.mark.parametrize("period, gold", [
    ("7.08", {0: 100, 2: 58, 20: 130}), ("7.10", {0: 40, 2: 68}), ("7.15", {0: 40, 5: 55, 20: 100}), ("7.16", {0: 40, 5: 50}),
    ("7.33", {0: 40, 3: 36, 6: 45, 9: 45, 12: 54, 15: 63, 18: 63}),       # 36 + 9 for every whole 5 minutes, as on the 7.38 page
    ("7.39", {0: 40, 4: 46, 8: 52, 20: 70}),
])
def test_bounty_gold_by_the_minute(period, gold):
    bounty = next(p["bounty"] for p in PERIODS if p["from"] == period)
    assert {m: runes.gold(bounty, m) for m in gold} == gold


def test_the_newest_power_runes_numbers():
    """The verified base's numbers of now (build 7052: runes.md F14-F28); a patch that changes one changes it here too."""
    assert {k: r.get("seconds") for k, r in RUNES.items() if r["group"] == "power" and not r.get("removed")} == {
        "doubledamage": 45, "arcane": 50, "haste": 22, "illusion": 75, "invisibility": 45, "regeneration": 30, "shield": 75}
    assert max(r.get("seconds", 0) for r in RUNES.values()) <= runes.LONGEST


def test_history_is_newest_first_with_known_tags_and_patches():
    versions = {p["version"] for p in RELEASE_HISTORY}
    for key, r in RUNES.items():
        rows = r["history"]
        assert rows, key
        assert [v for v, _, _ in rows] == sorted((v for v, _, _ in rows), key=version_key, reverse=True), key
        assert {v for v, _, _ in rows} <= versions and {tag for _, tag, _ in rows} <= TAGS, key


def test_page_has_every_rune_and_period():
    page = runes.render_html()
    assert page.count("<article") == len(RUNES) == 10
    assert page.count('class="rn-pane"') == page.count("<option") == len(PERIODS)
    assert page.count('<option value="13">7.39 – now</option>') == 1 and '7.33 – 7.37e</option>' in page
    assert len(re.findall(r'class="rn-pane" data-runes="\d+">', page)) == 1           # without the script: the newest one shown
    for src in set(re.findall(r'<img[^>]*src="(icons/(?:runes|maps)/[^"]+)"', page)):
        assert (ROOT / src).exists(), src
    assert "·" not in page[page.index("rn-page"):] and " | " not in page[page.index("rn-page"):]


def test_spots_lie_on_the_picture():
    page = runes.render_html()
    places = [(float(a), float(b)) for a, b in re.findall(r'class="rn-(?:spot|was)[^"]*" style="left:([\d.-]+)%;top:([\d.-]+)%', page)]
    assert len(places) > 60 and all(2 < v < 98 for p in places for v in p)


def test_illusion_rune_of_item_potency_leads_here():
    rules = json.loads((ROOT / "data" / "rules" / "item_potency_abilities.json").read_text(encoding="utf-8"))
    assert rules["other_links"] == {"Illusion Rune": "runes.html"}
