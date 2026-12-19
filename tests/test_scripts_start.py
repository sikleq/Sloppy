"""Every script in tools/ and scripts/ finds the project's modules when run as a script: `python scripts/gen/x.py` puts
only the script's own folder on the import path, so `from patch...` needs the repo root added first (2026-12-19: the
bulk move to patch.atomic_write broke gen_colorblind_css.py, and the test suite, which imports scripts its own way,
stayed green). Only each file's header runs (its imports, path set-up and plain assignments, up to the first other
statement) in a fresh interpreter set up like a script run: some scripts act at import, fetching or writing. A
missing third-party library is not a failure here (CI has no Pillow / numpy), a missing project module is."""
import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = sorted(p for d in ("tools", "scripts") for p in (ROOT / d).rglob("*.py")
                 if not (p.parent / "__init__.py").exists())
PROJECT = ("patch", "builders", "tools", "scripts", "content")
PROBE = r"""
import sys
path, header = sys.argv[1], open(sys.argv[2], encoding="utf-8").read()
sys.argv = [path]
sys.path.insert(0, path.rsplit("/", 1)[0])
try:
    exec(compile(header, path, "exec"), {"__file__": path, "__name__": "__probe__"})
except ModuleNotFoundError as e:
    sys.exit(3 if (e.name or "").split(".")[0] in %r else 0)
except BaseException:
    sys.exit(0)
""" % (PROJECT,)


def _is_header(node):
    if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign, ast.AnnAssign)):
        return True
    if isinstance(node, ast.Expr):
        if isinstance(node.value, ast.Constant):                       # the docstring
            return True
        f = getattr(node.value, "func", None)
        return isinstance(f, ast.Attribute) and ast.unparse(f).startswith("sys.path.")
    if isinstance(node, ast.Try):                                       # try: import x / except ImportError
        return all(isinstance(n, (ast.Import, ast.ImportFrom, ast.Assign, ast.Expr)) for n in node.body)
    return False


def header(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    body = []
    for node in tree.body:
        if not _is_header(node):
            break
        body.append(node)
    return ast.unparse(ast.Module(body=body, type_ignores=[]))


@pytest.mark.parametrize("path", SCRIPTS, ids=[str(p.relative_to(ROOT)).replace("\\", "/") for p in SCRIPTS])
def test_the_script_finds_the_project_modules(path, tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    head = tmp_path / "header.py"
    head.write_text(header(path), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", "-c", PROBE, str(path).replace("\\", "/"), str(head)], cwd=tmp_path,
                       env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    assert r.returncode != 3, f"{path.name} cannot import a project module when run as a script:\n{r.stderr[-600:]}"
