"""build_site.py runs each builder with UTF-8 output and turns a hung step into a FAIL line (audit 2026-10-26).
The main loop: a failed step gives exit 1 and prunes nothing, icons/ref never reaches the site (test audit 2026-12-19:
breaking either was caught by no test)."""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import build_site  # noqa: E402


class _Done:
    returncode = 0


def test_builders_get_utf8_output(monkeypatch):
    seen = {}
    monkeypatch.delenv("PYTHONIOENCODING", raising=False)
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: seen.update(kw) or _Done())
    assert build_site._run_step(["x"]) is True
    assert seen["env"]["PYTHONIOENCODING"] == "utf-8" and seen["timeout"] == build_site.STEP_TIMEOUT


def test_a_step_past_the_timeout_fails_without_a_traceback(monkeypatch, capsys):
    def hang(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, kw["timeout"])
    monkeypatch.setattr(subprocess, "run", hang)
    assert build_site._run_step(["x"]) is False
    assert "stopped" in capsys.readouterr().err


def _fake_site(tmp_path, monkeypatch, step_ok):
    """A full build in a temporary ROOT: two fake steps, the second one's result is step_ok; an old page that no
    step wrote sits in dist/, icons/ref holds a reference picture that must never reach the site."""
    from patch import game_files
    (tmp_path / "src").mkdir()
    (tmp_path / "icons" / "ref").mkdir(parents=True)
    (tmp_path / "icons" / "ui.png").write_bytes(b"png")
    (tmp_path / "icons" / "ref" / "ref.png").write_bytes(b"png")
    (tmp_path / "dist" / "patches").mkdir(parents=True)
    old = tmp_path / "dist" / "patches" / "7.20.html"
    old.write_text("x", encoding="utf-8")
    past = time.time() - 3600
    os.utime(old, (past, past))
    monkeypatch.setattr(build_site, "ROOT", tmp_path)
    monkeypatch.setattr(build_site, "STEPS", [("a", "a.py", "Step A"), ("b", "b.py", "Step B")])
    monkeypatch.setattr(build_site.sys, "argv", ["build_site.py"])
    monkeypatch.setattr(game_files, "missing_raw", lambda version: [])
    monkeypatch.setattr(build_site, "_run_step", lambda cmd: step_ok or cmd[-1] != "b.py")
    return old


def test_a_failed_step_fails_the_build_and_deletes_nothing(tmp_path, monkeypatch):
    old = _fake_site(tmp_path, monkeypatch, step_ok=False)
    assert build_site.main() == 1
    assert old.exists(), "a failed build must not prune pages: the step that writes them may be the one that failed"


def test_a_full_good_build_prunes_old_pages_and_keeps_reference_icons_off_the_site(tmp_path, monkeypatch):
    old = _fake_site(tmp_path, monkeypatch, step_ok=True)
    assert build_site.main() == 0
    dist = tmp_path / "dist"
    assert not old.exists()
    assert (dist / "icons" / "ui.png").exists() and not (dist / "icons" / "ref").exists()
    assert (dist / "styles.css").stat().st_size > 1000
