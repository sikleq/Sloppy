"""Six tools no test named (test audit 2026-12-19): match_db, refresh_weights_data, ci_local, fetch_facets,
gen_creep_since, build_neutral_tier_times."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(rel):
    path = ROOT / rel
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- tools/match_db.py: the database path is never in the repo --------------------------------------------------

def test_match_db_path_env_first_then_the_ignored_config_then_none(tmp_path, monkeypatch):
    mdb = _load("tools/match_db.py")
    monkeypatch.setattr(mdb, "__file__", str(tmp_path / "tools" / "match_db.py"))
    monkeypatch.delenv("MATCH_DB", raising=False)
    assert mdb.match_db_path() is None
    (tmp_path / ".sloppy").mkdir()
    (tmp_path / ".sloppy" / "match_db.txt").write_text("D:/db/matches.sqlite\nignored\n", encoding="utf-8")
    assert mdb.match_db_path() == "D:/db/matches.sqlite"
    monkeypatch.setenv("MATCH_DB", "E:/env.sqlite")
    assert mdb.match_db_path() == "E:/env.sqlite"
    assert ".sloppy" in (ROOT / ".gitignore").read_text(encoding="utf-8")


# ---- tools/ci_local.py: the CI audit steps it runs ----------------------------------------------------------------

def test_ci_local_takes_the_workflows_audit_steps_and_skips_install_build_and_pytest():
    ci = _load("tools/ci_local.py")
    steps = ci.steps((ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8"))
    names = [n for n, _ in steps]
    assert "Verify minification" in names
    assert not {"Install test dependencies", "Build site", "Run unit tests"} & set(names)
    heredoc = dict(steps)["Verify minification"]
    assert isinstance(heredoc, str) and "dist/styles.css" in heredoc and not heredoc.startswith(" ")


def test_ci_local_reads_run_lines_and_heredocs():
    ci = _load("tools/ci_local.py")
    text = ("    - name: Icons\n      run: python tools/check_icons.py --all\n"
            "    - name: Tests\n      run: python -m pytest tests/\n"
            "    - name: Sizes\n      run: |\n        python - <<'PY'\n        import os\n        print(1)\n        PY\n")
    assert ci.steps(text) == [("Icons", ["tools/check_icons.py", "--all"]), ("Sizes", "import os\nprint(1)")]


# ---- scripts/fetch/fetch_facets.py ---------------------------------------------------------------------------------

def test_facets_keep_the_first_patch_and_default_to_gray():
    ff = _load("scripts/fetch/fetch_facets.py")
    feed = lambda *subs: {"heroes": [{"subsections": list(subs)}]}
    a = {"style": "hero_facet", "facet": "axe_a", "title": "One Man Army", "facet_color": "Red1"}
    b = {"style": "hero_facet", "facet": "axe_b", "title": "Call Out"}
    seen = ff.collect([("7.36", feed(a, {"style": "ability", "facet": "x"})), ("7.37", feed(a, b))])
    assert seen == {"axe_a": ("One Man Army", "Red1", "7.36"), "axe_b": ("Call Out", "Gray0", "7.37")}
    assert ff.snippet(seen).splitlines()[1] == '    "axe_a": ("One Man Army", "Red1"),  # 7.36'


# ---- scripts/gen/gen_creep_since.py ----------------------------------------------------------------------------------

def test_a_creep_gets_the_first_patch_that_defines_it_and_the_first_patch_none():
    cs = _load("scripts/gen/gen_creep_since.py")
    files = {"7.08": '"npc_dota_neutral_kobold"\n', "7.33": '"npc_dota_neutral_kobold"\n"npc_dota_neutral_frog"\n',
             "7.34": '"npc_dota_neutral_frog"\n"npc_dota_neutral_kobold"\n"npc_dota_neutral_toad"\n'}

    def text(p):
        if p == "7.20":
            raise subprocess.CalledProcessError(128, "git show")     # a tag without the file
        return files[p]
    assert cs.first_patch(["7.08", "7.20", "7.33", "7.34"], text) == {"npc_dota_neutral_frog": "7.33",
                                                                      "npc_dota_neutral_toad": "7.34"}


# ---- tools/build_neutral_tier_times.py -------------------------------------------------------------------------------

def test_tier_minutes_come_from_neutral_items(monkeypatch):
    nt = _load("tools/build_neutral_tier_times.py")
    kv = ('"neutral_items" { "neutral_tiers" { "1" { "start_time" "5:00" } "2" { "start_time" "17:30" }'
          ' "3" { "start_time" "30:00" } "x" { "start_time" "1:00" } } }')
    monkeypatch.setattr(nt.game_files, "npc", lambda v, name: kv if v == "7.42" else None)
    assert nt.tier_times("7.42") == {"1": 5.0, "2": 17.5, "3": 30.0}
    assert nt.tier_times("7.41") is None
    monkeypatch.setattr(nt.game_files, "available", lambda: True)
    with pytest.raises(ValueError, match="no neutral tier start times"):
        nt.main()                                   # a patch from 7.38 on without times stops it, not "0 patches"


# ---- tools/refresh_weights_data.py ---------------------------------------------------------------------------------

def test_refresh_runs_every_step_and_fails_if_one_fails(monkeypatch, tmp_path):
    rw = _load("tools/refresh_weights_data.py")
    ran = []
    monkeypatch.setattr(rw, "run", lambda args, cwd: ran.append(args[0]) or args[0] != "b_talent_pairs.py")
    monkeypatch.setattr(rw.subprocess, "run", lambda *a, **k: None)
    monkeypatch.setattr(rw, "MODEL", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["refresh_weights_data.py", "--fast"])
    assert rw.main() == 1
    assert ran == ["tools/fetch_skill_priority.py", "tools/fetch_item_adoption.py", "k_talent_picks_fetch.py",
                   "b_talent_pairs.py", "k_talent_tiers.py"]                        # --fast: no feature pass
    ran.clear()
    monkeypatch.setattr(rw, "MODEL", str(tmp_path / "absent"))
    # no model folder: the talent tables stay old, so the command must not report success (audit 2026-12-27)
    assert rw.main() == 1 and ran == ["tools/fetch_skill_priority.py", "tools/fetch_item_adoption.py"]
