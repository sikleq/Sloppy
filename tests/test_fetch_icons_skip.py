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
    assert "chaos_knight_armageddon" not in skip


def test_innates_the_game_draws_with_their_own_picture_since_build_7001():
    """2026-12-02: DOTA_ABILITY_BEHAVIOR_FORCE_NO_INNATE_UI and a picture in the client VPK (owner 2026-12-03: add them)."""
    skip = _skip_set()
    for slug in ("ursa_maul", "dark_seer_aggrandize", "axe_one_man_army", "largo_encore"):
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
