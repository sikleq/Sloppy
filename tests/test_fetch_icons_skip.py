"""fetch_icons.py never fetches back an icon the owner took out (7.42: it brought back 9)."""
import json
import os
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "fetch", "fetch_icons.py")
LIST = os.path.join(ROOT, "data", "rules", "icons_removed.json")


def _skip_set():
    # only the function: the script imports requests and fetches at import, and CI has no requests
    import ast
    import sys
    from pathlib import Path
    tree = ast.parse(open(SCRIPT, encoding="utf-8").read())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "removed_on_purpose")
    mod = types.ModuleType("fetch_icons_skip")
    mod.__dict__.update(ROOT=Path(ROOT), sys=sys, Path=Path)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), SCRIPT, "exec"), mod.__dict__)
    return mod.removed_on_purpose()


def test_removed_icons_are_skipped():
    skip = _skip_set()
    assert "juggernaut_bladeform" in skip      # data/rules/icons_removed.json
    assert "silencer_brain_drain" in skip      # KNOWN_INNATE_NO_CDN_ICON
    assert {"skeleton_king_vampiric_spirit", "vengefulspirit_retribution"} <= skip   # on the CDN, not the game's
    assert "chaos_knight_armageddon" not in skip


def test_innates_the_game_draws_with_their_own_picture():
    """DOTA_ABILITY_BEHAVIOR_FORCE_NO_INNATE_UI and a picture in the client VPK (owner 2026-12-03: add them): four since
    build 7001, seven since 6978, Break of Dawn and Dauntless since 7020."""
    skip = _skip_set()
    for slug in ("ursa_maul", "dark_seer_aggrandize", "axe_one_man_army", "largo_encore",
                 "dawnbreaker_break_of_dawn", "mars_dauntless",
                 "hoodwink_mistwoods_wayfarer", "lina_slow_burn", "pugna_oblivion_savant", "shredder_exposure_therapy",
                 "snapfire_boomstick", "sniper_keen_scope", "void_spirit_intrinsic_edge"):
        assert slug not in skip, slug
        with open(os.path.join(ROOT, "icons", "abilities", f"{slug}.png"), "rb") as f:
            assert f.read(8) == b"\x89PNG\r\n\x1a\n", slug


def test_the_skip_is_applied_to_the_fetch_list():
    src = open(SCRIPT, encoding="utf-8").read()
    assert "if s not in _SKIP" in src


def test_no_listed_removed_icon_is_in_the_repo():
    with open(LIST, encoding="utf-8") as f:
        listed = json.load(f)["icons"]
    back = [s for s in listed if os.path.exists(os.path.join(ROOT, "icons", "abilities", f"{s}.png"))]
    assert not back, f"listed as removed but present (take it off the list if it is back on purpose): {back}"


def test_a_card_names_the_slug_of_an_innate_that_has_its_own_picture():
    """2026-12-03: 7.41's One Man Army, Slow Burn and Boomstick cards had no slug=, so their new pictures did not show."""
    import re
    from pathlib import Path
    with open(os.path.join(ROOT, "data", "abilities_slim.json"), encoding="utf-8") as f:
        slim = json.load(f)
    drawn = {a["dname"]: s for s, a in slim.items() if a.get("is_innate") and a.get("dname")
             and os.path.exists(os.path.join(ROOT, "icons", "abilities", f"{s}.png"))}
    assert drawn.get("Boomstick") == "snapfire_boomstick"
    bad = []
    for path in sorted(Path(ROOT, "content").glob("p*.py")):
        for m in re.finditer(r'(?:old|new)=dict\(\s*name="([^"]+)",(.*?)desc=', path.read_text(encoding="utf-8"), re.S):
            if m.group(1) in drawn and "slug=" not in m.group(2) and "icon" not in m.group(2):
                bad.append(f'{path.name}: {m.group(1)} needs slug="{drawn[m.group(1)]}"')
    assert not bad, bad
