"""The OpenDota top-up of the skill priority survives a transient error (2026-12-01: one HTTP 400
failed the whole monthly weights refresh) and still fails loudly when OpenDota never answers."""
import io
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import fetch_skill_priority as fsp  # noqa: E402


def _opener(failures):
    calls = {"n": 0}

    def opener(req, timeout):
        calls["n"] += 1
        if calls["n"] <= failures:
            raise OSError("HTTP Error 400: Bad Request")
        return io.StringIO(json.dumps({"rows": [{"hero_id": 1, "ability": 5003, "n": 7}]}))
    return opener, calls


def test_retries_after_a_transient_error():
    opener, calls = _opener(failures=2)
    pauses = []
    rows = fsp.fetch_opendota_rows(365, opener=opener, sleep=pauses.append)
    assert rows == [{"hero_id": 1, "ability": 5003, "n": 7}]
    assert calls["n"] == 3
    assert pauses == [fsp.OPENDOTA_BACKOFF_S, 2 * fsp.OPENDOTA_BACKOFF_S]


def test_raises_when_every_try_fails():
    opener, calls = _opener(failures=99)
    with pytest.raises(OSError):
        fsp.fetch_opendota_rows(365, opener=opener, sleep=lambda s: None)
    assert calls["n"] == fsp.OPENDOTA_TRIES


DOOM_KV = '''"DOTAHeroes"
{
	"npc_dota_hero_doom_bringer"
	{
		"Ability1"		"doom_bringer_devour"
		"Ability2"		"doom_bringer_scorched_earth"
		"Ability3"		"doom_bringer_infernal_blade"
		"Ability6"		"doom_bringer_doom"
		"Ability10"		"special_bonus_magic_resistance_10"
		"AbilityDraftAbilities"
		{
			"Ability11"		"satyr_soulstealer_mana_burn"	// a creep ability Devour can take
		}
	}
}
'''


def test_a_creep_ability_doom_devours_is_not_his_kit():
    """2026-12-10: the match database logs the devoured ability as a level-up, and the whole-file regex took
    Doom's nested creep list for his kit, so satyr_soulstealer_mana_burn became his 4th basic ability."""
    kit = fsp.kit_abilities(DOOM_KV)
    assert kit == {"doom_bringer_devour", "doom_bringer_scorched_earth", "doom_bringer_infernal_blade",
                   "doom_bringer_doom"}


HEROES = {1: "npc_dota_hero_axe", 2: "npc_dota_hero_arc_warden"}
KIT = {"npc_dota_hero_axe": {"axe_a", "axe_b"}, "npc_dota_hero_arc_warden": {"arc_a", "arc_b"}}


def _rows(hero_id, a, b, n_a, n_b):
    return [{"hero_id": hero_id, "slug": a, "n": n_a}, {"hero_id": hero_id, "slug": b, "n": n_b}]


def test_a_hero_the_database_cannot_score_is_taken_from_opendota():
    """2026-12-10: Arc Warden had a few builds in the database, so OpenDota skipped him, then the 200-point
    floor dropped him and his abilities fell back to 1.0. A hero the database can score keeps its rows."""
    db = _rows(1, "axe_a", "axe_b", 300, 100) + _rows(2, "arc_a", "arc_b", 20, 10)
    od = _rows(1, "axe_a", "axe_b", 1, 999) + _rows(2, "arc_a", "arc_b", 150, 250) + _rows(150, "x", "y", 9, 9)
    rows, topped = fsp.merge_sources(db, lambda: od, {}, HEROES, KIT, set())
    assert topped == {2}                                                    # an id herolist lacks is not a hero
    pts = fsp.hero_points(rows, {}, HEROES, KIT, set())
    assert pts["npc_dota_hero_axe"] == {"axe_a": 300, "axe_b": 100}        # the database, not OpenDota
    assert pts["npc_dota_hero_arc_warden"] == {"arc_a": 150, "arc_b": 250}  # OpenDota only, not mixed
    assert fsp.score(pts["npc_dota_hero_arc_warden"])["arc_b"]["mult"] == 1.188


def test_too_few_points_score_nothing():
    assert fsp.score({"a": 120, "b": 60}) is None
    assert fsp.score({"a": 400}) is None
    assert fsp.score({"a": 300, "b": 100})["a"] == {"share": 0.75, "mult": 1.3}
