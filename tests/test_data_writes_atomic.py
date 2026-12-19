"""Files under data/ that the build and later runs read are written all or nothing (test audit 2026-12-19): a run cut
off mid-write left half a JSON, and fetch_stats skips a file that exists, so the half file stayed for good."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WRITERS = ("tools/new_patch.py", "tools/fetch_stats.py", "tools/resync_snapshots.py", "scripts/fetch/fetch_itemlist.py",
           "tools/fetch_item_adoption.py", "patch/game_files.py", "scripts/fetch/fetch_branch_builds.py",
           "tools/liquipedia_cache.py", "patch/rosters.py")
DIRECT = re.compile(r"\.write_text\(|\.write_bytes\(|open\([^)\n]*['\"][wa]b?['\"]")


@pytest.mark.parametrize("rel", WRITERS)
def test_data_writers_go_through_atomic_write(rel):
    src = (ROOT / rel).read_text(encoding="utf-8")
    code = "\n".join(line for line in src.splitlines() if not line.lstrip().startswith("#"))
    assert not DIRECT.findall(code), f"{rel}: write data through patch.atomic_write, not directly"
    assert "atomic_write" in src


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
