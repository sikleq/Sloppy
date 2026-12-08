"""Terrain Stats — the map history under Materials ▸ Terrain (the owner 2026-10-04: "add the Oldgrowth table
somewhere, carefully, not breaking the Terrain page visually or technically — a sub-tab of the Terrain button,
Terrain Stats, with more info"; then: no intro, nothing centred, the "65 map files" tile links to the repository,
a better chart with faint axes and values on hover, the table full width, a Shrines icon, a little map square instead
of "picture", dd-mm-yy dates, icons on Date / Map file, what moved shown in the cells in yellow)."""
from patch.css_bundle import read_css
from patch.js_bundle import read_js
import glob
import os
import re
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
import patch.site_common as site  # noqa: E402
import builders.terrain_stats as ts  # noqa: E402


def test_every_map_file_is_one_row_with_the_patches_that_shipped_it():
    files = ts.load()
    # 66 since 2026-10-20: 7.41f-v2, the map file of the 2026-10-07 client update inside 7.41f; 67 with 7.42;
    # 68 with 7.42-v2, the client update of the same evening (one tree fewer at the Dire base); 69 with 7.42-v3,
    # build 6980 of the next night (3 trees fewer in the bottom-lane corner); 70 with 7.42a-v2, build 7006 (2 trees more);
    # 71 with 7.42a-v3, build 7013 (the Dire base: 17 trees removed, 26 added)
    assert len(files) == 71 and files[0]["patch"] == "7.08" and files[-1]["patch"] == "7.42a-v3"
    by = {f["patch"]: f for f in files}
    assert by["7.42-v2"]["n"]["trees"] == by["7.42"]["n"]["trees"] - 1 and ts.is_update("7.42-v2")
    assert by["7.42-v3"]["n"]["trees"] == by["7.42-v2"]["n"]["trees"] - 3 and ts.is_update("7.42-v3")
    assert by["7.42-v3"]["also"] == ["7.42a"]
    assert by["7.42a-v2"]["n"]["trees"] == by["7.42-v3"]["n"]["trees"] + 2 and ts.is_update("7.42a-v2")
    assert by["7.42a-v3"]["n"]["trees"] == by["7.42a-v2"]["n"]["trees"] + 9 and ts.is_update("7.42a-v3")
    assert by["7.22"]["also"][:2] == ["7.22b", "7.22c"]
    assert by["7.41"]["n"]["watchers"] == 10 and by["7.41"]["n"]["outposts"] == 2      # lanterns, not outposts
    assert [by["7.41"]["n"][f"tier{t}"] for t in range(4)] == [6, 14, 6, 2]
    assert by["7.38"]["moves"]["trees"] == {"add": 1017, "rem": 1052} and by["7.41"]["moves"]["camps"] == {"moved": 7}
    assert ts.short_date("2026-09-15") == "15-09-26"


def test_cells_show_added_removed_and_moved():
    files = ts.load()
    table = ts.table_html(files, {"7.41", "7.40"})
    rows = ts.group(files)                                             # identical files glued (7.41a … 7.41f)
    assert table.count("<tr>") == len(rows) + 1 and len(rows) < len(files)
    assert table.index(">7.41a<") < table.index(">7.08<")              # newest first
    glued = next(r for r in rows if r["patch"] == "7.41a")
    assert glued["also"] == ["7.41b", "7.41c", "7.41d", "7.41e", "7.41f", "7.41f-v2"]   # nothing counted moved
    assert '7.41a<span class="ts-range"> – 7.41f-v2</span>' in table                # a range, not a list (the owner)
    assert '7.35<span class="ts-range"> – 7.37e</span>' in table and "also " not in table
    assert ">Map version<" in table and ">Map file<" not in table
    assert "Spawn boxes" not in table and "icon_calendar" not in table and "icon_terrain" not in table
    assert '<a href="terrain_741.html">7.41</a>' in table and '<a href="terrain_739.html">' not in table
    row = table.split('<a href="terrain_741.html">7.41</a>', 1)[1].split("</tr>", 1)[0]
    assert '<span class="ts-up">+20</span>' in row and "+324" not in row          # trees: the result, not +324 −304
    assert '<span class="ts-moved">7 moved</span>' in row and '<span class="ts-moved">2 moved</span>' in row
    assert "What moved" not in table and "picture" not in table
    assert 'src="icons/maps/thumbs/' in table and 'class="ts-thumb"' in table
    assert 'icons/ui/gothic/tc_shrines.png' in table and ">27-03-26<" in table   # 7.41a: 27.03 since 11-11
    for f in files:                                                    # every square and icon is there
        assert os.path.exists(os.path.join(_ROOT, "icons", "maps", "thumbs", f["sha8"] + ".webp")), f["patch"]
    for _k, _label, icon in ts.COLUMNS:
        assert os.path.exists(os.path.join(_ROOT, "icons", icon + ".png")), icon


def test_tiles_chart_and_the_terrain_menu():
    files = ts.load()
    tiles = ts.tiles_html(files, 118)
    assert '<a class="tf-tile ts-tile-link" href="https://github.com/sikleq/Oldgrowth">' in tiles
    chart = ts.chart_svg(files)
    # 10-04: no labels; a version without a letter is a bolder point; a faint trend line through it all
    assert 'class="ts-mark"' not in chart and chart.count('class="ts-trend"') == 1
    majors = sum(1 for f in files if re.fullmatch(r"\d+\.\d+", f["patch"]))        # not "7.41f-v2"
    assert chart.count('class="ts-dot ts-dot-major"') == majors and majors > 10
    assert chart.count('class="ts-pt"') == len(files) and '">7.38 · 2496</text>' in chart       # version + count on hover
    assert 'class="ts-grid ts-grid-major" x1=' in chart and 'class="ts-axis"' in chart
    groups = {g[0]: g for g in site.MATERIALS_GROUPS}
    assert [c[0] for c in groups["terrain_grp"][3]] == ["terrain", "terrain_stats"]
    assert 'href="terrain_stats.html">Terrain Stats</a>' in site.render_materials_subnav("terrain_stats")


def test_a_client_update_map_file_sorts_after_its_patch_and_is_not_a_patch():
    # 2026-10-17: Valve shipped a new map file inside 7.41f (2026-10-07, no patch notes), keyed '7.41f-1007' until
    # 2026-11-19, now '7.41f-v2' (the owner: "v2"); a third file of one patch is v3, after v2 (not "v10" < "v2")
    keys = ["7.42a", "7.42-v10", "7.42-v2", "7.42", "7.41f-v2", "7.41f", "7.41e", "7.41"]
    assert sorted(keys, key=ts._key) == ["7.41", "7.41e", "7.41f", "7.41f-v2", "7.42", "7.42-v2", "7.42-v10", "7.42a"]
    assert not ts.is_update("7.41f-1007")                                          # the old key is gone
    assert ts.is_update("7.41f-v2") and not ts.is_update("7.41f") and not ts.is_update("7.41")
    assert ts.count_patches([{"patch": "7.41f"}, {"patch": "7.41f-v2"}, {"patch": "7.42"}]) == 2


def test_terrain_pages_never_delete_the_stats_page_and_styles_stay_scoped():
    src = open(os.path.join(_ROOT, "builders", "terrain.py"), encoding="utf-8").read()
    assert '"terrain_[0-9]*.html"' in src and '"terrain_*.html"' not in src
    assert not [f for f in glob.glob(os.path.join(_ROOT, "dist", "terrain_[0-9]*.html")) if "stats" in f]
    css = read_css()
    block = css.split("/* ---- Terrain Stats", 1)[1].split("a.ts-thumb:hover img", 1)[0]
    assert ".ts-table tbody tr.ts-row-selected > td" in css             # a clicked row is framed, like other tables
    js = read_js()
    assert "table.querySelectorAll('tr.ts-row-selected')" in js and "if (e.target.closest('a')) return;" in js
    wrap = block.split(".terrain-stats-page .ts-wrap {", 1)[1].split("}", 1)[0]
    assert "auto" not in wrap and "max-width" not in wrap               # never centred
    for line in block.splitlines():                                   # every rule scoped to the page or its parts
        if line.startswith(".") and "{" in line:
            assert line.startswith((".terrain-stats-page", ".ts-chart", ".ts-table")), line
