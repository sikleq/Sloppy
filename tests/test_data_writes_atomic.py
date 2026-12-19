"""Files the build, the site and later runs read are written all or nothing (test audit 2026-12-19): a run cut off
mid-write left half a file, and fetch_stats and the game-file cache skip a file that exists, so the half file stayed.
Every script in tools/, scripts/, builders/, patch/ writes through patch.atomic_write (atomic_write_text / _bytes,
`with atomic_open(...)`); only a temporary file that the script itself then renames into place is written directly."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CODE = sorted(p for d in ("tools", "scripts", "builders", "patch") for p in (ROOT / d).rglob("*.py")
              if p.name != "atomic_write.py")
# open(<anything, also os.path.join(a, b)>, "w") — the first version wanted a comma-free path and missed those
DIRECT = re.compile(r"(\S*)\.write_(?:text|bytes)\(|(?<![\w.])open\((.*?),\s*(?:mode\s*=\s*)?['\"][wa]b?['\"]"
                    r"|gzip\.open\([^)\n]*['\"]wb")
TEMPORARY = re.compile(r"tmp|\.part")          # a temporary file, renamed into place by the script


def test_every_script_writes_files_all_or_nothing():
    bad = []
    for p in CODE:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("#"):
                continue
            for m in DIRECT.finditer(line):
                target = m.group(1) or m.group(2) or ""
                if not TEMPORARY.search(target):
                    bad.append(f"{p.relative_to(ROOT)}:{n}: {line.strip()[:90]}")
    assert not bad, "write through patch.atomic_write:\n" + "\n".join(bad)


def test_atomic_open_leaves_the_old_file_when_the_block_fails(tmp_path):
    from patch.atomic_write import atomic_open
    path = tmp_path / "x.json"
    path.write_text("old", encoding="utf-8")
    with pytest.raises(RuntimeError):
        with atomic_open(path, "w") as f:
            f.write("half")
            raise RuntimeError("cut off")
    assert path.read_text(encoding="utf-8") == "old" and [q.name for q in tmp_path.iterdir()] == ["x.json"]
    with atomic_open(path, "w", newline="\n") as f:
        f.write("new\n")
    assert path.read_bytes() == b"new\n"
    with pytest.raises(ValueError):
        with atomic_open(path, "a"):
            pass


def test_item_adoption_file_is_whole_json_or_the_old_one(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import fetch_item_adoption as fia
    import patch.atomic_write as aw
    path = tmp_path / "item_adoption.json"
    fia.write(path, "doc", {"7.42": {"blink": 0.5}})
    assert json.loads(path.read_text(encoding="utf-8")) == {"_doc": "doc", "versions": {"7.42": {"blink": 0.5}}}

    def cut(p, data):
        raise OSError("disk full")
    monkeypatch.setattr(aw, "atomic_write_bytes", cut)
    with pytest.raises(OSError):
        fia.write(path, "doc", {"7.43": {}})
    assert json.loads(path.read_text(encoding="utf-8"))["versions"] == {"7.42": {"blink": 0.5}}
