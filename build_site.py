"""Single build entrypoint for the Sloppy static site.

Run:  python build_site.py
      python build_site.py patch creeps   # build only specific pages

Pages are built in dependency order:
  patch   -- index, calendar, and all patch changelogs (writes data/site_meta.json)
  silent  -- silent-changes sub-pages (depends on patch for meta)
  creeps  -- neutral stats + abilities tables
  mana    -- mana items table
  stats   -- hero stats table
  aoe     -- AoE Increase table
  lab     -- hero lab calculator
  hdyn    -- hero dynamics matrix
  idyn    -- item dynamics matrix
  terrain -- terrain comparison
  tstats  -- Terrain Stats (the map history 7.08 -> now)
  echg    -- Hero / Item Changes pages
"""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent        # the site is built into ROOT / "dist" (a test points it at a temporary folder)


def _prune_stale_pages(dist: Path, started: float) -> None:
    """Delete the HTML pages a FULL, successful build did not write (audit 2026-10-05). dist/ is never wiped, so
    pages of patches, items and units the site dropped stayed behind: 76 old patch fragments (7.09-7.32e) and 66
    item/unit pages linking to them — local only (CI builds from scratch), but they filled the local server and
    every link/HTML check with false errors. Copied folders (src/, icons/) keep their own mtimes and are skipped."""
    copied = {dist / "src", dist / "icons"}
    stale = [f for f in dist.rglob("*.html")
             if f.stat().st_mtime < started and not any(c in f.parents for c in copied)]
    for f in stale:
        f.unlink()
    if stale:
        print(f"  Removed {len(stale)} stale page(s) the build no longer writes")


def _minify_assets(dist: Path):
    """Minify CSS and JS files in dist/ (source files untouched)."""
    try:
        import rcssmin
        css = dist / "styles.css"
        if css.exists():
            raw = css.read_text(encoding="utf-8")
            mini = rcssmin.cssmin(raw)
            css.write_text(mini, encoding="utf-8")
            pct = (1 - len(mini) / len(raw)) * 100 if raw else 0
            print(f"  minified styles.css: {len(raw):,} -> {len(mini):,} ({pct:.0f}% smaller)")
    except ImportError:
        print("  [skip] rcssmin not installed -- CSS not minified")
    try:
        import rjsmin
        for js in sorted((dist / "src").glob("scripts*.js")):
            raw = js.read_text(encoding="utf-8")
            mini = rjsmin.jsmin(raw)
            js.write_text(mini, encoding="utf-8")
            pct = (1 - len(mini) / len(raw)) * 100 if raw else 0
            print(f"  minified {js.name}: {len(raw):,} -> {len(mini):,} ({pct:.0f}% smaller)")
    except ImportError:
        print("  [skip] rjsmin not installed -- JS not minified")

STEPS = [
    ("patch",   "builders/build_patches.py",       "Patch pages (index + calendar + changelogs)"),
    ("silent",  "builders/silent.py",       "Silent changes pages"),
    # the Hero / Item / Unit pages before the tables: a table links each name to its page only if it exists
    ("echg",    "builders/entity_changes.py", "Hero / Item Changes pages"),
    ("creeps",  "builders/creeps.py",       "Neutral Stats / Abilities tables"),
    ("mana",    "builders/mana_items.py",   "Mana Items table"),
    ("stats",   "builders/heroes_stats.py", "Hero Stats table"),
    ("aoe",     "builders/aoe_increase.py", "AoE Increase table"),
    ("ipot",    "builders/item_potency.py", "Item Potency table"),
    ("curio",   "builders/dormant_curio.py", "Dormant Curio table"),
    ("runes",   "builders/runes.py",        "Runes page"),
    ("formulas", "builders/formulas.py",    "Formulas page"),
    ("lab",     "builders/hero_lab.py",     "Hero Lab calculator"),
    ("hdyn",    "builders/heroes_dyn.py",   "Hero Dynamics matrix"),
    ("idyn",    "builders/items_dyn.py",    "Item Dynamics matrix"),
    ("terrain", "builders/terrain.py",      "Terrain comparison"),
    ("tstats",  "builders/terrain_stats.py", "Terrain Stats (map history)"),
    # every build checks the Aghanim's texts its cards are made of (owner 2026-10-25: "генератор должен уметь");
    # CI checks all 118 patches
    ("aghs",    "scripts/audit/check_aghs_texts.py --site", "Aghanim's Scepter / Shard texts audit"),
]

# Map: artifact filename -> key of the step that produces it.
_PRODUCERS = {
    "_dynamics.json": "patch",
}

def _build_dependents() -> dict[str, list[str]]:
    """Auto-detect step dependencies by scanning builder scripts for artifact references.

    For each artifact in _PRODUCERS, find every other builder script that
    references that filename — those steps must rebuild whenever the producer runs.
    """
    root = Path(__file__).parent
    step_scripts = {key: root / script.split()[0] for key, script, _ in STEPS}
    result: dict[str, list[str]] = {}
    for artifact, producer_key in _PRODUCERS.items():
        consumers = []
        for key, path in step_scripts.items():
            if key == producer_key:
                continue
            try:
                if artifact in path.read_text(encoding="utf-8"):
                    consumers.append(key)
            except OSError:
                pass
        if consumers:
            result[producer_key] = consumers
    return result

DEPENDENTS = _build_dependents()

STEP_TIMEOUT = 300                  # seconds; the full build takes ~2 min


def _run_step(cmd) -> bool:
    """Run one builder; True when it succeeded. Its output is UTF-8 even when redirected to a file on Windows (audit
    2026-10-26: 18 builders print without a UTF-8 wrapper, `> build.log` risked UnicodeEncodeError), and a step that
    runs past STEP_TIMEOUT is a FAIL line, not a traceback."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    try:
        return subprocess.run(cmd, cwd=Path(__file__).parent, timeout=STEP_TIMEOUT, env=env).returncode == 0
    except subprocess.TimeoutExpired:
        print(f"  step ran past {STEP_TIMEOUT}s and was stopped", file=sys.stderr)
        return False


SEP  = "-" * 60
SEP2 = "=" * 60

def main() -> int:
    args = sys.argv[1:]
    latest = "--latest" in args
    filter_keys = set(a for a in args if not a.startswith("-"))
    # --latest with no explicit keys: only the patch step (skips creeps/terrain/etc.)
    if latest and not filter_keys:
        filter_keys = {"patch"}
    # Expand filter_keys with any dependents that must rebuild when a dep changes.
    # (not for --latest: it writes one patch page, not the data the dependents are built from)
    if filter_keys and not latest:
        extra = set()
        for key in filter_keys:
            extra.update(DEPENDENTS.get(key, []))
        filter_keys = filter_keys | (extra - filter_keys)
    steps = [(k, s, d) for k, s, d in STEPS if not filter_keys or k in filter_keys]

    if not steps:
        known = ", ".join(k for k, _, _ in STEPS)
        print(f"Unknown page key(s). Known: {known}", file=sys.stderr)
        return 1

    # raw game files are not in git (2026-10-24): stop with what to do instead of tracebacks in three builders
    from patch.meta import latest_stats_version
    from patch import game_files
    missing = game_files.missing_raw(latest_stats_version())
    if missing:
        print(game_files.NO_RAW_FILES.format(version=latest_stats_version(), missing=", ".join(missing),
                                             store=game_files.STORE), file=sys.stderr)
        return 2

    if latest:
        print("  [--latest] building only the newest patch page (patch step only)")

    t0 = time.monotonic()
    build_started = time.time() - 2          # mtime floor of the pages this run writes (2s clock slack)
    failed = []

    for key, script, desc in steps:
        print(f"\n{SEP}")
        print(f"  {desc}")
        print(SEP)
        t = time.monotonic()
        cmd = [sys.executable, *script.split()]
        if latest and key == "patch":
            cmd.append("--latest")
        ok = _run_step(cmd)
        elapsed = time.monotonic() - t
        print(f"  [{'OK' if ok else 'FAIL'}] {elapsed:.1f}s")
        if not ok:
            failed.append(desc)

    # Copy static assets into dist/ so local `python -m http.server --directory dist` works.
    # CI deploys dist/ as is, so this copy is the only one (no separate workflow copy step).
    _root = ROOT
    _dist = _root / "dist"
    print(f"\n{SEP}")
    print("  Copying static assets into dist/")
    print(SEP)
    for name, src in (("_dynamics.json", _root / ".cache" / "_dynamics.json"),):
        if src.exists():
            shutil.copy2(src, _dist / name)
    for name in ("src", "icons"):
        src = _root / name
        if src.exists():
            dst = _dist / name
            if dst.exists():
                shutil.rmtree(dst)
            # icons/ref holds third-party / reference pictures that .gitignore keeps out of the site — never deploy it
            ignore = {"icons": ("ref",), "src": ("js", "css")}[name]       # src/js and src/css are glued below
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*ignore))
    from patch.css_bundle import read_css
    from patch.js_bundle import JS_PAGES, read_js
    # no whole bundle: every kind of page loads its own parts, a 250 KB file nothing asked for was deployed with them
    # (code audit 2026-11-10); a copy left by an earlier build goes
    (_dist / "src" / "scripts.js").unlink(missing_ok=True)
    for kind in JS_PAGES:
        (_dist / "src" / f"scripts-{kind}.js").write_text(read_js(kind), encoding="utf-8")
    (_dist / "styles.css").write_text(read_css(), encoding="utf-8")
    # Minify CSS and JS copies in dist/ (source files stay readable)
    _minify_assets(_dist)
    print("  [OK]")
    if not failed and not filter_keys:
        _prune_stale_pages(_dist, build_started)

    total = time.monotonic() - t0
    print(f"\n{SEP2}")
    if failed:
        print(f"  FAILED ({len(failed)}/{len(steps)} steps):")
        for f in failed:
            print(f"    x {f}")
        print(f"  Total: {total:.1f}s")
        print(SEP2)
        return 1

    print(f"  All {len(steps)} steps OK -- {total:.1f}s total")
    print(SEP2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
