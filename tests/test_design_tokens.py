"""The site's look comes from named values (src/css/tokens.css), not numbers typed in place (the owner 2026-12-17:
"токены и всё-всё нужное улучшаем"). One kind of value at a time; each kind gets its guard here.

Layers (z-index): every page-level layer (30 and up) is a --z-* name; small numbers 1-10 that only order the parts of
one element (a stack of icons, a table's sticky cells among themselves) stay numbers. And a name in var(--...) must
exist: a typo there silently drops the whole declaration."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSS = sorted((ROOT / "src" / "css").glob("*.css"))
CODE = sorted((ROOT / "src" / "js").glob("*.js")) + sorted((ROOT / "builders").glob("*.py")) + \
    sorted((ROOT / "patch").glob("*.py"))
LOCAL_LAYER_MAX = 10


def _text(p):
    return re.sub(r"/\*.*?\*/", "", p.read_text(encoding="utf-8"), flags=re.S)


def test_page_level_layers_are_named():
    bad = []
    for p in CSS + CODE:
        if p.name in ("tokens.css", "colorblind.generated.css"):
            continue
        for m in re.finditer(r"(?:z-index\s*:\s*|zIndex\s*=\s*['\"])(-?\d+)", _text(p)):
            if int(m.group(1)) > LOCAL_LAYER_MAX:
                bad.append(f"{p.name}: {m.group(0)}")
    assert not bad, "page-level z-index must be a --z-* name from tokens.css: " + ", ".join(bad)


def test_layer_names_keep_their_order():
    tokens = (ROOT / "src" / "css" / "tokens.css").read_text(encoding="utf-8")
    values = [int(v) for v in re.findall(r"--z-[\w-]+:\s*(\d+);", tokens)]
    assert values == sorted(values) and len(values) == len(set(values)), "the --z-* ladder is written lowest first"
    assert values[0] > LOCAL_LAYER_MAX


def _declared():
    names = set()
    for p in CSS:
        names |= set(re.findall(r"(--[\w-]+)\s*:", p.read_text(encoding="utf-8")))
    # a per-element value is set in the markup: `style="--pot:63%"` (content/p*.py, tools/patchgen)
    markup = sorted((ROOT / "content").glob("*.py")) + sorted((ROOT / "tools" / "patchgen").glob("*.py"))
    for p in CODE + markup:
        t = p.read_text(encoding="utf-8")
        names |= set(re.findall(r"setProperty\(\s*['\"](--[\w-]+)", t))
        names |= set(re.findall(r"(--[\w-]+)\s*:", t))
    return names


def test_every_named_value_used_is_declared():
    names = _declared()
    missing = set()
    for p in CSS + CODE:
        for m in re.finditer(r"var\(\s*(--[\w-]+)\s*(,)?", _text(p)):
            if m.group(1) not in names and not m.group(2):       # var(--x, fallback) is allowed to be unset
                missing.add(f"{p.name}: {m.group(1)}")
    assert not missing, "var(--...) of a name declared nowhere: " + ", ".join(sorted(missing))
