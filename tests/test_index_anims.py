"""Home page hover animations played as an intro then a loop (src/js/index-tiles.js ANIMS, owner 2026-12-19): each
row's two APNGs exist, its introMs is the intro's real length (or the swap to the loop cuts the intro short or
waits on its last frame), and its selector is on the page."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"\{ sel: '([^']+)', icon: '([^']+)', introMs: (\d+) \}")


def _rows():
    js = (ROOT / "src" / "js" / "index-tiles.js").read_text(encoding="utf-8")
    rows = ROW.findall(js)
    assert rows, "no intro / loop rows in index-tiles.js"
    return rows


def test_every_animation_has_its_intro_and_loop_and_a_home_page_hook(tmp_path, monkeypatch):
    from patch import index_page
    from patch import site_common as site
    monkeypatch.setattr(site, "DIST_DIR", str(tmp_path))
    index_page.save_index_html()
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    for sel, icon, _ms in _rows():
        for part in ("intro", "loop"):
            assert (ROOT / "icons" / "ui" / "gothic" / f"{icon}_{part}.png").exists(), (icon, part)
        assert re.search(r'class="[^"]*\b' + re.escape(sel.lstrip(".")) + r'\b', html), f"{sel} is on no tile"


def test_the_icon_generator_palette_is_frozen_and_still_the_sets():
    """flux_icons.PAL is a constant (read anew each run it drifted as the script redrew icons it reads)."""
    pytest.importorskip("PIL.Image")
    import sys
    sys.path.insert(0, str(ROOT / "tools" / "pixel_icons"))
    import flux_icons as F
    assert sorted(F.set_palette()) == sorted(F.PAL)


def test_intro_ms_is_the_intro_length():
    Image = pytest.importorskip("PIL.Image")
    for _sel, icon, ms in _rows():
        im = Image.open(ROOT / "icons" / "ui" / "gothic" / f"{icon}_intro.png")
        total = 0
        for i in range(im.n_frames):
            im.seek(i)
            total += im.info.get("duration", 0)
        assert abs(total - int(ms)) <= 1, f"{icon}: introMs {ms}, the intro plays {total} ms"
