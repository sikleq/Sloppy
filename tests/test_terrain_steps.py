"""One Terrain page per patch whose map file changed (the owner 2026-10-02: "the difference between the letter
patches has to be shown too, not just two major versions" — 7.39b's own changes were folded into 7.39 -> 7.40)."""
from patch.css_bundle import read_css
from patch.js_bundle import read_js
import json
import os
import re
import sys

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
import patch.map_versions as mv  # noqa: E402
import builders.terrain as terrain  # noqa: E402
from patch import terrain_index  # noqa: E402


def test_a_step_is_a_patch_whose_map_file_changed():
    pm = {"7.40": "a", "7.40b": "a", "7.40c": "b", "7.41": "c"}
    got = mv.steps(pm, {"7.40", "7.40c", "7.41"})
    assert got == [mv.Step("7.40c", "7.40b", "7.40", "7.40c"), mv.Step("7.41", "7.40c", "7.40c", "7.41")]


def test_a_step_needs_both_pictures():
    assert mv.steps({"7.37e": "x", "7.38": "y"}, {"7.38"}) == []


def test_the_site_has_every_map_file_from_738_on():
    # 7.37e's picture is 7.38's old side. The pictures of 7.36, 7.37c and 7.37d were removed on 2026-12-27 (15 MB): those
    # patches moved nothing on the map and have no page; the pictures are in git before that day and in Oldgrowth's store
    got = [s.patch for s in mv.steps()]
    assert got == ["7.38", "7.38b", "7.38c", "7.39", "7.39b", "7.39c", "7.39d", "7.39e", "7.40", "7.40c",
                   "7.41", "7.41a", "7.41c", "7.41d", "7.41e", "7.41f", "7.42", "7.42-v2", "7.42-v3", "7.42a-v2", "7.42a-v3"]
    same = mv.same_file_as()
    assert same["7.40b"] == "7.40" and same["7.41b"] == "7.41a"


def test_every_step_has_its_pictures_objects_and_diff():
    for s in mv.steps():
        for pic in (s.old_pic, s.new_pic):
            assert os.path.exists(os.path.join(_ROOT, "icons", "maps", f"map_{pic}.webp")), pic
            assert os.path.exists(os.path.join(_ROOT, "data", "map", f"mapdata_{mv.code(pic)}.json")), pic
        with open(os.path.join(_ROOT, "data", "terrain", f"terrain_diff_{s.patch}.json"), encoding="utf-8") as f:
            d = json.load(f)
        assert (d["oldVer"], d["newVer"]) == (s.old_pic, s.new_pic)


def test_what_moved_is_read_off_the_diff():
    diff = {"treesOld": [[0, 0], [1, 1], [2, 2]], "treesNew": [[0, 0], [5, 5]],
            "campsOld": [{"x": 0, "y": 0, "tier": 1}, {"x": 9, "y": 9, "tier": 2}],
            "campsNew": [{"x": 0, "y": 0, "tier": 2}, {"x": 8, "y": 9, "tier": 2}],
            "entities": {"watchers": {"old": [[1, 1]], "new": [[1, 1], [2, 2]]},
                         "towers": {"old": [[3, 3]], "new": [[3, 3]]}}}
    assert terrain_index._moved_summary(diff) == ["trees +1 −2", "camps moved: 1", "camp tiers changed: 1",
                                            "watchers +1 −0"]
    assert terrain_index._moved_summary(None) == []


def test_7_39b_moved_what_its_notes_say():
    """7.39b's notes: trees cut and planted, Bottom Radiant T1 moved, two camps, one watcher. The map file also moved
    the Radiant bottom lane path past that tower (two path corners, 2026-10-06 layers) — the notes don't say so."""
    assert terrain_index._moved_summary(terrain_index._load_diff("7.39b")) == [
        "trees +38 −27", "camps moved: 2", "camp spawn boxes changed: 2", "towers moved: 1", "watchers moved: 1",
        "lane paths changed: 1"]


def test_every_block_linked_to_the_map_is_read():
    """The owner: "check the changed terrain for other errors too" — 7.38b's map notes sat in the General list and
    7.38c's under "Dire Safe Lane Jungle" / "Top Roshan Pit" / "Bottom Lane", so both pages said "no terrain
    changes". A block with terrain_link= is map notes, whatever its title."""
    notes = terrain_index._terrain_notes_by_patch()
    assert len(notes["7.38b"]) == 2 and len(notes["7.38c"]) == 15
    assert {r[2] for r in notes["7.38c"]} == {"Dire Safe Lane Jungle", "Top Roshan Pit", "Bottom Lane"}
    assert all(r[2] != "Terrain Changes" for rows in notes.values() for r in rows)   # that title is no subgroup


def test_a_rows_inline_note_comes_along():
    """7.41's "Result:" lines are the Watcher row's inline note; the Terrain page shows them as the patch page does."""
    rows = terrain_index._terrain_notes_by_patch()["7.41"]
    watcher = next(r for r in rows if r[0].startswith("The watcher between"))
    assert watcher[3].startswith("Tormentor is on the low ground")
    html = terrain._changes_html([("7.41", [watcher])], skip_first_head=True)
    assert 'class="li-tail"' in html and 'class="info-tip"' in html and "Twin Gate highground" in html


def test_camp_tier_changes_follow_the_camp_not_its_name():
    """7.40 demoted 4 camps (2 of them also moved — an exact-position match read 2); 7.41 too. 7.38 renumbered its
    camps, so matching by name would call camps 12000 units apart the same camp."""
    for patch in ("7.40", "7.41"):
        assert "camp tiers changed: 4" in terrain_index._moved_summary(terrain_index._load_diff(patch))
    old = [{"x": 0, "y": 0, "tier": 2}, {"x": 5000, "y": 0, "tier": 1}]
    new = [{"x": 300, "y": 0, "tier": 1}, {"x": 5000, "y": 3000, "tier": 3}]
    assert terrain_index._retiered(old, new) == 1                       # the far one is another camp, not a promotion


def test_7_39d_bigger_triangle_ancient_boxes_show():
    """The owner: 7.39d "Increased spawnboxes of Triangle Ancient camps", yet the map showed no difference — the
    summary didn't count boxes, and the old dashed box hid a few px inside the new one."""
    diff = terrain_index._load_diff("7.39d")
    # + "Fixed a ward spot in Radiant safe lane hard camp": 10 gridnav cells turned no-ward
    assert terrain_index._moved_summary(diff) == ["trees +0 −3", "camp spawn boxes changed: 2", "no-ward cells +10 −0"]
    svg, _counts = terrain._markers_svg(diff, "739d")
    assert svg.count("tc-sb-new tc-sb-changed") == 2 and svg.count("tc-sb-old tc-sb-changed") == 2
    assert svg.count("tc-sb-same") == 26


def _page(ver):
    steps = {s.patch: s for s in mv.steps()}
    return terrain._build_terrain_page(ver, list(steps), {}, steps[ver], terrain_index._load_diff(ver), "")


def test_a_patch_without_terrain_notes_says_nothing_and_shows_what_moved():
    """No "Patch notes / No terrain changes" (the owner 2026-10-03: "we won't write anything if there were no
    changes") — the empty list (the subpatch arrows hang off it), then the facts."""
    html = _page("7.38b")
    assert "Patch notes" not in html and "No terrain changes" not in html and "terrain-notes-none" not in html
    assert '<ul class="changes terrain-list">\n\n</ul>\n<div class="terrain-facts">' in html
    assert '<div class="tf-head">Changed in the map file<span class="tf-kinds">' in html
    # the result, not both halves (the owner 2026-10-04: "not +734 −548 — write the result"): 7.38b trees +2 −11
    assert 'alt="Trees" width="16" height="16"><span class="tm-rem-text">−9</span></button>' in html
    assert 'src="icons/maps/map_7.38_2k.webp' in html and 'src="icons/maps/map_7.38b_2k.webp' in html
    assert '<span class="tm-rem-text">OLD</span> 7.38<' in html and '<span class="tm-add-text">NEW</span> 7.38b<' in html


def test_the_page_opens_on_the_small_pictures_and_keeps_the_full_ones_for_zoom():
    """Each map picture opens as its 2048-px copy (~0.85 MB against ~4.2 MB; the owner 2026-10-03: "on weak
    computers it may lag"); the 4096 picture waits in data-full, and the lens images carry no src until the lens
    is switched on (scripts.js fitSrc)."""
    html = _page("7.41")
    old = '<img class="tc-img tc-old" src="icons/maps/map_7.40c_2k.webp?v='
    assert old in html and 'data-full="icons/maps/map_7.40c.webp?v=' in html
    assert '<img class="tc-img tc-new" src="icons/maps/map_7.41_2k.webp?v=' in html
    lens = html.split('<div class="tc-lens"', 1)[1].split("</div>", 1)[0]
    assert lens.count("<img ") == 2 and " src=" not in lens and lens.count("data-full=") == 2
    for ver in ("7.38", "7.41f"):
        assert os.path.exists(os.path.join(_ROOT, "icons", "maps", f"map_{ver}_2k.webp"))


def test_small_pictures_are_swapped_for_full_ones_only_when_drawn_bigger():
    """fitSrc swaps to data-full once the drawn width times the pixel ratio passes 2048, never back; the lens
    fits on switch-on, fullscreen zoom on every resize (updateTiles)."""
    js = read_js()
    fit = js.split("function fitSrc(img, cssW) {", 1)[1].split("\n    }\n", 1)[0]
    assert "devicePixelRatio" in fit and "SMALL_PX * 1.05" in fit and "img.dataset.sharp" in fit
    assert "if (loupeMode) { fitSrc(lensOld, w); fitSrc(lensNew, w); }" in js
    assert "if (fsActive && w) fitBase(w);" in js.split("function updateTiles() {", 1)[1][:200]


def _quiet_set():
    steps = {s.patch: s for s in mv.steps()}
    notes = terrain_index._terrain_notes_by_patch()
    return steps, notes, terrain_index._quiet(steps, notes, {p: terrain_index._load_diff(p) for p in steps})


def test_a_patch_that_changed_nothing_gets_no_page_but_the_newest_does():
    """The owner: "if nothing changed in a patch, there's nothing to compare" — no object moved, no notes. 2026-10-03:
    the newest patch keeps its page all the same, "or one could think the patch doesn't exist" (7.41f)."""
    steps, notes, quiet = _quiet_set()
    # 7.41c-e changed where wards can stand; 7.41f changed nothing and lost its page once 7.42 became the newest
    assert quiet == {"7.39e", "7.40c", "7.41f"}
    pages = terrain_index._pages([p for p in steps if p not in quiet], notes)
    assert pages == ["7.42a-v3", "7.42a-v2", "7.42-v3", "7.42-v2", "7.42", "7.41e", "7.41d", "7.41c", "7.41a", "7.41", "7.40", "7.39d",
                     "7.39c", "7.39b", "7.39", "7.38c", "7.38b", "7.38"]
    html = terrain._build_terrain_page("7.42", pages, notes, steps["7.42"], terrain_index._load_diff("7.42"), "")
    assert '<div class="tf-none">Nothing</div>' not in html and '<span class="tm-add-text">NEW</span> 7.42<' in html


def test_the_version_label_of_a_map_update_links_to_its_patchs_page():
    """2026-12-08: the label "7.42a-v3" over the card linked to patches/7.42a-v3.html, a page that does not exist; an
    update's map file goes to its patch's page (7.42a), the same link terrain.js builds."""
    with open(os.path.join(_ROOT, "src", "js", "terrain.js"), encoding="utf-8") as f:
        js = f.read()
    assert "'patches/' + ver.replace(/-v\\d+$/, '') + '.html'" in js
    patch_pages = {f[1:-3] for f in os.listdir(os.path.join(_ROOT, "content")) if re.fullmatch(r"p\d+[a-z]?\.py", f)}
    for ver in terrain_index.page_patches()[0]:
        base = re.sub(r"-v\d+$", "", ver)
        assert base.replace(".", "") in patch_pages, ver


def test_a_zoom_tile_that_fails_leaves_no_broken_image():
    """The owner 2026-12-04: an unpublished map's tiles showed broken-image icons in the fullscreen zoom."""
    with open(os.path.join(_ROOT, "src", "js", "terrain.js"), encoding="utf-8") as f:
        js = f.read()
    assert "im.onerror = tileFailed;" in js and "im.remove();" in js[js.index("function tileFailed"):]


def test_map_file_updates_are_a_sub_list_under_their_patch():
    """The owner 2026-11-19: 7.42's client-update map files (v2: one tree, v3: the lane corners) are picked on the
    Terrain page "as a sub-list", not as rows of their own; the Terrain tab still opens on 7.42."""
    import re
    pages = ["7.42-v3", "7.42-v2", "7.42", "7.41e"]
    menu = terrain._picker_html(pages, "7.42-v2")
    names = re.findall(r'<span class="vi-name">([^<]+)</span>', menu)
    assert names == ["7.42", "7.42-v3", "7.42-v2", "7.41e"]                        # under 7.42, newest first
    assert len(re.findall(r"version-subitem\b(?!s)", menu)) == 2 and 'data-rank="1"' in menu   # the arrows keep the time order
    assert 'class="version-item version-subitem current" href="terrain_742-v2.html"' in menu
    # folded under 7.42 behind a "▸ 2" button; open only when the page is one of them (the owner: "picked, not
    # always open")
    assert '<div class="version-group open">' in menu and 'aria-expanded="true"' in menu
    closed = terrain._picker_html(pages, "7.42")
    assert '<div class="version-group">' in closed and '<span class="vi-sub-chev">▸</span>2</button>' in closed
    assert terrain_index.latest_page_file() == "terrain_742.html"
    # 7.42a has no page of its own: its update folds under 7.42 too (the owner 2026-12-04: "не под выпадашкой"); every
    # row says its full name ("у v2/v3 непонятно, 7.42 или 7.42a это") in one size
    menu = terrain._picker_html(["7.42a-v2"] + pages, "7.42a-v2")
    assert re.findall(r'<span class="vi-name">([^<]+)</span>', menu) == ["7.42", "7.42a-v2", "7.42-v3", "7.42-v2", "7.41e"]
    assert 'class="version-item version-subitem current" href="terrain_742a-v2.html"' in menu
    assert '<span class="vi-sub-chev">▸</span>3</button>' in menu
    # 7.42a-v3 (build 7013) joins it, newest first
    menu = terrain._picker_html(["7.42a-v3", "7.42a-v2"] + pages, "7.42a-v3")
    assert re.findall(r'<span class="vi-name">([^<]+)</span>', menu) == ["7.42", "7.42a-v3", "7.42a-v2", "7.42-v3",
                                                                         "7.42-v2", "7.41e"]
    assert 'class="version-item version-subitem current" href="terrain_742a-v3.html"' in menu
    # whatever the list, an update is never a row of its own: the site's real pages, and patches without a page
    for pages in (terrain_index.page_patches()[0], ["7.43a-v3", "7.43a-v2", "7.42"], ["7.43-v2", "7.42"],
                  ["7.43b-v2", "7.43a-v2", "7.43a", "7.42"]):
        menu = terrain._picker_html(pages, pages[0])
        top = re.sub(r'<div class="version-subitems">.*?</div>', "", menu)
        assert not re.search(r'vi-name">[^<]*-v\d', top), pages
        assert sorted(re.findall(r'data-label="([^"]+)"', menu)) == sorted(pages)          # every page once
    menu = terrain._picker_html(["7.43a-v2", "7.42"], "7.42")
    assert '<span class="version-item"><span class="vi-name">7.43</span></span>' in menu
    with open(os.path.join(_ROOT, "src", "css", "version-nav.css"), encoding="utf-8") as f:
        assert not re.search(r"version-subitem\b[^{]*\{[^}]*(font-size|font-weight|padding)", f.read())
    diff = terrain_index._load_diff("7.42-v3")
    assert (diff["oldVer"], diff["newVer"]) == ("7.42-v2", "7.42-v3") and len(diff["treesNew"]) == 2394


def test_7_38_has_its_page_and_its_map_notes():
    """The owner: "make the 7.37e picture so 7.38 has a page"; 7.38's map notes sit under "Wandering Waters" and
    "Other Terrain Changes", and its Lotus Pools were npc_dota_mango_tree before."""
    assert mv.Step("7.38", "7.37e", "7.37e", "7.38") in mv.steps()
    rows = terrain_index._terrain_notes_by_patch()["7.38"]
    assert {r[2] for r in rows} == {"Wandering Waters", "Other Terrain Changes"}
    moved = terrain_index._moved_summary(terrain_index._load_diff("7.38"))
    assert "lotus pools moved: 2" in moved and "wisdom runes +0 −2" in moved and "wisdom shrines +2 −0" in moved


def test_the_patches_that_changed_nothing_are_not_mentioned():
    """The owner 2026-10-02: "remove 'Unchanged in 7.41f'" — no page and no line about them."""
    steps, notes, quiet = _quiet_set()
    pages = terrain_index._pages([p for p in steps if p not in quiet], notes)
    html = terrain._build_terrain_page("7.39d", pages, notes, steps["7.39d"], terrain_index._load_diff("7.39d"), "")
    body = html.split('<div class="terrain-wrap">')[1]
    assert "7.39e" not in body and "Unchanged" not in body
    assert 'href="terrain_739e.html"' not in html


def test_the_facts_read_like_the_list():
    """The owner: four lines of text "should be laid out better", then the tables "aren't harmonious" — headings like
    the list's subgroup heads, five tiles (trees, then camps small → ancient), the changes as "icon: change" chips
    with "n/of all" ("Bounty runes 1 moved (1/2)"; not "Added / removed: No-ward cells +2")."""
    diff = terrain_index._load_diff("7.40")
    _svg, counts = terrain._markers_svg(diff, "740")
    step = next(s for s in mv.steps() if s.patch == "7.40")
    html = terrain._facts_html(counts, step, diff)
    # On the map, Changed in the map file, and (since 2026-10-05) Heights — the height switches
    assert "<table" not in html and html.count('<div class="tf-head">') == 3
    first = html.split('<div class="tf-tiles tf-tiles-more">')[0]
    assert first.count('<div class="tf-tile">') == 5 and 'icons/camps/creepcamp_ancient_16.png' in first
    names = [n.split(" ")[0].split("<")[0] for n in first.split('<div class="tf-name">')[1:]]
    assert names == ["trees", "small", "medium", "large", "ancient"]
    assert '<div class="tf-name">large <span class="tm-rem-text">−4</span></div>' in html
    assert '<div class="tf-name">medium <span class="tm-add-text">+4</span></div>' in html
    assert "tf-verb" not in html and "Moved</div>" not in html
    # the word in its own span since 2026-10-05 (fullscreen hides it: icon + "9/28")
    # one chip per object since 2026-11-18 (the owner, 7.42: "один чип"): camps moved / re-tiered / boxes resized
    assert ('alt="Camps" width="16" height="16"><span class="tf-chip-lines">'
            '<span class="tf-chip-line"><b>9/28</b> <span class="tf-chip-word">moved</span></span>'
            '<span class="tf-chip-line"><b>4/28</b> <span class="tf-chip-word">re-tiered</span></span>'
            '<span class="tf-chip-line"><b>10/28</b> <span class="tf-chip-word">boxes resized</span></span>'
            '</span></button>') in html
    assert 'data-hl="camps camptiers"' in html and 'alt="Camp tiers"' not in html
    assert 'alt="Towers" width="16" height="16"><b>1/22</b> <span class="tf-chip-word">moved</span></button>' in html
    assert '<div class="tf-none">Nothing</div>' in terrain._facts_html({}, step, {"treesOld": [], "treesNew": []})


def test_one_chip_per_object_names_each_part():
    # the owner 2026-11-18 (7.42): "2/6 changed" and "2/6 moved" with the same lanes icon looked like a repeat
    groups = terrain._chip_groups([("lane paths", "changed", 2, 0, 6), ("towers", "moved", 4, 0, 22),
                                   ("lane creep spawns", "moved", 2, 0, 6)])
    assert [[g[0] for g in grp] for grp in groups] == [["lane paths", "lane creep spawns"], ["towers"]]
    html = terrain._chip_of(groups[0])
    assert html.count('class="tf-chip-line"') == 2 and 'data-hl="lanes lanespawns"' in html
    assert '<span class="tf-chip-word">paths changed</span>' in html
    assert '<span class="tf-chip-word">spawns moved</span>' in html


def test_a_chip_of_several_kinds_is_as_tall_as_the_others():
    # the owner 2026-11-19: stacked kinds made the Camps / Lanes chips 2-3 times taller than the one-kind chips
    import pathlib
    css = (pathlib.Path(__file__).resolve().parents[1] / "src" / "css" / "terrain-controls.css").read_text(encoding="utf-8")
    assert ".tf-chip-lines { display: inline-flex; flex-direction: row; align-items: center; flex-wrap: nowrap; }" in css
    assert ".tf-chip-line + .tf-chip-line { margin-left: var(--sp-8); padding-left: var(--sp-8); border-left: var(--bw-1) solid" in css


def test_every_kind_of_object_has_a_tile_under_trees_and_camps():
    """The owner 2026-10-03: "add all the other objects the way you show trees and camps — only with a gap, so trees
    and camps stand on one row and everything else on the others"."""
    diff = terrain_index._load_diff("7.40")
    _svg, counts = terrain._markers_svg(diff, "740")
    step = next(s for s in mv.steps() if s.patch == "7.40")
    html = terrain._facts_html(counts, step, diff)
    first, more = html.split('<div class="tf-tiles">')[1].split('<div class="tf-tiles tf-tiles-more">')
    assert first.count('<div class="tf-tile">') == 5
    names = [n.split(" <")[0].split("<")[0] for n in more.split('<div class="tf-name">')[1:]]
    assert names == ["towers", "lotus pools", "twin gates", "Tormentors", "bounty runes", "power runes",
                     "wisdom shrines", "outposts", "watchers", "Roshan pits"]
    assert 'tc_towers.png" alt="" width="16" height="16">22</div><div class="tf-name">towers</div>' in more
    assert '<div class="tf-name">watchers <span class="tm-rem-text">−4</span></div>' in more    # 7.40: 14 -> 10


def _hl(svg, key, side="old"):
    parts = svg.split(f"tm-hl-{key} tm-{side}")
    return parts[1].split("</svg>")[0] if len(parts) > 1 else ""


def test_a_chip_outlines_removed_on_the_old_map_added_on_the_new_moved_on_both():
    """The owner 2026-10-02: pressing a "Changed in the map file" chip outlines the changed places — not for spawn
    boxes, their layer already shows them. 2026-10-03: in the object's own shape (a square like the tree itself),
    red = removed (old map), green = added (new map), yellow = moved — where it stood on the old map and where it
    stands on the new one; the chip turns its layer on."""
    diff = terrain_index._load_diff("7.39b")
    svg, counts = terrain._markers_svg(diff, "739b")
    step = next(s for s in mv.steps() if s.patch == "7.39b")
    html = terrain._facts_html(counts, step, diff)
    assert 'class="tf-chip tf-chip-btn" data-hl="towers" data-layer="towers"' in html
    assert 'data-hl="trees" data-layer="trees"' in html
    assert 'Camp spawn boxes:' in html          # in the camps chip's tooltip (one chip per object, 2026-11-18)
    old, new = _hl(svg, "towers", "old"), _hl(svg, "towers", "new")       # the offlane tier 2 tower moved
    assert 'tm-hl-g-moved tm-hl-dashed" fill="none" stroke="#ffd23f"' in old and "<circle" in old   # dashed = old
    assert 'fill="#ffd23f" mask="url(#tm-hl-mask-towers-new-moved)"' in new
    assert "#ff4d4d" not in old + new and "#5dff8a" not in old + new
    t_old, t_new = _hl(svg, "trees", "old"), _hl(svg, "trees", "new")
    # each changed tree's OWN square (6.4 wide, the tree layer's size) in its change colour — owner 2026-10-04
    # (the line on the square's OUTER edge, owner 2026-10-05: 6.4 square + 0.59 dashed / 0.7 solid line)
    assert 'width="7.0" height="7.0"' in t_old and "<circle" not in t_old and "<path" not in t_old
    assert 'tm-hl-sq" fill="none"' in t_new and "mask=" not in t_new and 'width="7.1"' in t_new
    assert "#ff4d4d" in t_old and "#5dff8a" not in t_old and "#5dff8a" in t_new and "#ff4d4d" not in t_new
    assert 'data-layer="trees"' in svg.split("tm-hl-trees tm-old")[1][:40]


def test_moved_removed_added_switches_sit_by_the_heading():
    """The owner 2026-10-03: "somehow choose what to show: moved, removed or added"."""
    diff = terrain_index._load_diff("7.39b")
    _svg, counts = terrain._markers_svg(diff, "739b")
    step = next(s for s in mv.steps() if s.patch == "7.39b")
    html = terrain._facts_html(counts, step, diff)
    head = html.split('<div class="tf-head">Changed in the map file')[1].split("</div>")[0]
    assert [k.split('"')[0] for k in head.split('data-kind="')[1:]] == ["moved", "removed", "added"]
    assert 'aria-pressed="true"' in head and "tf-kind-sw tf-kind-moved" in head


def test_no_ward_cells_added_are_green_and_removed_red_filled():
    """The owner 2026-10-03: 7.41d's "+23" no-ward cells were drawn red — "it should be green, since they were
    added" — and filled half-transparent like the magenta layer, not outlined; 7.41c's 149 cells that turned
    wardable are the removed ones, red on the old map."""
    d_svg = terrain._markers_svg(terrain_index._load_diff("7.41d"), "741d")[0]
    c_svg = terrain._markers_svg(terrain_index._load_diff("7.41c"), "741c")[0]
    added, removed = _hl(d_svg, "nowards", "new"), _hl(c_svg, "nowards", "old")
    assert 'fill="#5dff8a" fill-opacity="0.55"' in added and added.count("Z") == 23
    assert 'fill="#ff4d4d" fill-opacity="0.55"' in removed and removed.count("Z") == 149
    assert _hl(d_svg, "nowards", "old") == "" and _hl(c_svg, "nowards", "new") == ""


def test_the_old_map_is_left_of_the_handle_under_its_chip():
    """The owner 2026-10-03 read a change outlined on 7.41c as "drawn on 7.41d": the new map was revealed from the
    left while the corner chips said "← OLD" left, "NEW →" right. Now the sides match the chips. 2026-12-04: the chips
    stand at the slider's line and move with it, without arrows ("смахнул влево, а указатель говорит о новой версии")."""
    html = _page("7.38b")
    chips = re.findall(r'<span class="tc-ver [^"]*">(.*?)</span>\n', html)
    assert len(chips) == 2 and not any(a in c for c in chips for a in "←→")
    with open(os.path.join(_ROOT, "src", "js", "terrain.js"), encoding="utf-8") as f:
        js = f.read()
    assert "placeSides();" in js[js.index("function apply(p)"):js.index("apply(pos);")]
    assert "addEventListener('scroll', sidesSoon, { passive: true, capture: true })" in js   # .creeps-scroll scrolls, not the window
    css = read_css()
    assert ".tm-old { clip-path: inset(0 calc(100% - var(--pos)) 0 0); }" in css
    assert ".tm-new { clip-path: inset(0 0 0 var(--pos)); }" in css
    assert ".tc-lens-new { clip-path: inset(0 0 0 var(--pos)); }" in css
    new_layer = css.split(".tc-new-layer {")[1].split("}")[0]
    assert "clip-path: inset(0 0 0 var(--pos));" in new_layer


def test_overlapping_outlines_merge_into_one():
    """The owner 2026-10-03 (a slightly moved object showed "two frames"): each shape is drawn widened by half the
    stroke and cut by itself narrowed by half the stroke, so overlapping ones leave one outer contour."""
    svg = terrain._outline_union("tm-hl-mask-w", "moved", [(100, 100), (100, 108)], ("circle", 19), "#ffd23f")
    assert ('<g transform="translate(100 100)"><g class="tm-pt"><circle r="20.2"/>' in svg
            and '<g transform="translate(100 108)"><g class="tm-pt"><circle r="17.8"/>' in svg)
    assert svg.startswith('<g class="tm-hl-g tm-hl-g-moved">')
    assert svg.index("<mask") < svg.index('mask="url(#tm-hl-mask-w)"')
    sq = terrain._outline_union("m", "removed", [(10, 10)], ("rect", 5), "#ff4d4d", 2)
    assert '<g transform="translate(10 10)"><g class="tm-pt"><rect x="-6.0" y="-6.0" width="12.0" height="12.0"/>' in sq
    assert '<rect x="-4.0" y="-4.0" width="8.0" height="8.0"/>' in sq
    assert terrain._outline_union("unused", "added", [], ("circle", 19), "#5dff8a") == ""
    removed, added, moved = terrain._pair_moves([(0, 0), (500, 500)], [(10, 0), (900, 900)], 38)
    assert (removed, added, moved) == ([(500, 500)], [(900, 900)], [((0, 0), (10, 0))])


def test_the_zoom_tiles_are_named_on_the_slider(monkeypatch):
    """The owner: "is this quality normal when zoomed?" — fullscreen zoom lays 8192 tiles from Oldgrowth over the
    4096 pictures; the slider says where each side's tiles are, only for pictures that have them."""
    monkeypatch.setattr(terrain, "_tiled_pictures", lambda: {"7.39", "7.39b"})
    html = terrain._compare_html("7.39", "7.39b", "", "7.39", "7.39b")
    assert 'data-tiles-old="https://sikleq.github.io/Oldgrowth/tiles/7.39/"' in html
    assert 'data-tiles-new="https://sikleq.github.io/Oldgrowth/tiles/7.39b/"' in html
    monkeypatch.setattr(terrain, "_tiled_pictures", lambda: {"7.39b"})
    assert "data-tiles-old" not in terrain._compare_html("7.39", "7.39b", "", "7.39", "7.39b")


def test_map_tiles_cut_the_squeezed_square():
    pytest = __import__("pytest")
    Image = pytest.importorskip("PIL.Image")
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "gen"))
    import map_tiles
    full = Image.new("RGB", (100, 120), (10, 20, 30))
    got = map_tiles.tiles(full, size=64, grid=4)
    assert len(got) == 16 and {im.size for _r, _c, im in got} == {(16, 16)}
    assert (got[5][0], got[5][1]) == (1, 1)


def test_an_all_layers_button_leads_the_layer_toggles():
    """The owner: add an "all" filter that turns every object layer on; its icon is drawn by the generator."""
    import re
    top, fs = terrain._controls_html(layers=True)
    for bar in (top, fs):
        layers = re.findall(r'data-layer="(\w+)"', bar)
        # 15 + the 2026-10-06 map-file layers: lanes, currents, shops, spawns
        assert layers[0] == "all" and "trees" in layers and "nowards" in layers and len(layers) == 19
        assert layers[-4:] == ["lanes", "currents", "shops", "spawns"]
    assert 'src="icons/ui/gothic/tc_all.png"' in top
    assert os.path.exists(os.path.join(_ROOT, "icons", "ui", "gothic", "tc_all.png"))
    assert "data-layer" not in terrain._controls_html(layers=False)[0]


def test_fullscreen_has_a_folding_panel_with_the_change_filters():
    """The owner 2026-10-03: the "Changed in the map file" filters in fullscreen too, in "a separate panel that opens
    and closes" — the same chips and switches as under the list."""
    steps = {s.patch: s for s in mv.steps()}
    html = terrain._build_terrain_page("7.40", list(steps), {}, steps["7.40"], terrain_index._load_diff("7.40"), "")
    panel = html.split('<div class="tc-fs-bar"')[1].split('<div class="terrain-list-box">')[0]
    assert 'class="tc-btn tc-btn-icon tc-fsp-toggle" aria-expanded="true"' in panel
    assert '<div class="tc-fsp-title">Layers</div>' in panel and 'data-layer="nowards"' in panel
    assert '<div class="tc-fsp-title">Changed in the map file</div>' in panel
    facts = html.split('<div class="terrain-facts">')[1]
    for key in ("trees", "camps camptiers", "towers", "nowards"):
        assert panel.count(f'data-hl="{key}"') == 1 and facts.count(f'data-hl="{key}"') == 1
    assert panel.count('class="tf-kind"') == facts.count('class="tf-kind"') == 3
    assert 'class="tc-sep"' not in panel                    # the grid needs no separators


def test_the_slider_writes_clip_paths_not_an_inherited_property():
    """2026-10-03 probe: setting --pos on the stage re-styled every marker under it on each move (13 s of style
    recalc per drag on a 4x-throttled CPU); the slider now writes each split element's clip-path itself."""
    js = read_js()
    apply = js.split("function apply(p) {")[1].split("apply(pos);")[0]
    assert "setProperty('--pos'" not in apply and "el.style.clipPath = clipNew" in apply
    assert "handle.style.left = pos + '%'" in apply


def test_a_terrain_note_shows_its_micro_screenshots():
    """The owner 2026-10-03: terrain rows were "all under one tag, mush — maybe micro-screenshots". A row matched in
    data/terrain_spots.json carries its old | new pictures, hidden until the words naming its object are pressed (the
    owner 2026-10-03: "no Show buttons in the tags' place: the screenshot opens from the name of the objective that
    moved — 'tier 1 safe lane towers' …; the rows are just numbered instead of tag chips", from 1 in each category);
    no link to the Terrain page — "View on map" is for that; a click opens the large copy; every picture exists
    twice."""
    from patch.terrain_notes import terrain_note, _terrain_spot_index
    row = "The tier 1 safe lane towers have been moved slightly away from their pull camps and where the creeps meet"
    phrase, html = terrain_note("7.41", row)
    btn = '<button type="button" class="tshots-btn" aria-expanded="false">tier 1 safe lane towers</button>'
    assert phrase == "tier 1 safe lane towers" and html.startswith('<span class="tshots" hidden>')
    assert html.count("<img") == 2 and "<a " not in html and 'data-large="../icons/terrain/741_' in html
    assert 'width="480" height="238"' in html and "Show" not in html
    assert terrain_note("7.41", "Some row no spot matches") == ("", "")
    from patch.terrain_notes import _TSPOT_SEEN
    _TSPOT_SEEN.clear()                 # same words twice on one page are two rows (7.38c); each call here is its own
    li = terrain._change_li(row, "REWORK", None, "7.41", num=2)
    assert li.startswith('<li class="terrain-row" data-tag="rework"><span class="badge tnum">2</span>'
                         f'<span class="row-text">The {btn} have been moved')
    assert '</span><span class="tshots" hidden><img src="icons/terrain/741_' in li and "REWORK" not in li
    assert terrain._change_li("Watchers now can't be activated", "NERF", None, "7.41", num=1).startswith(
        '<li class="terrain-row" data-tag="nerf"><span class="badge tnum">1</span><span class="row-text">Watchers')
    from patch import elements
    saved = elements._State.current_patch_version
    elements._State.current_patch_version = "7.41"
    try:
        elements.plain_header("Terrain Changes", dynamics=False, terrain_link="7.41")
        _TSPOT_SEEN.clear()
        page_li = elements.li(row, '<span class="badge rework" data-tag="rework">REWORK</span>')
        plain_li = elements.li("A rule", '<span class="badge nerf-text" data-tag="nerf">NERF</span>')
        elements.subgroup("Camps")
        next_li = elements.li("Another rule", '<span class="badge nerf-text" data-tag="nerf">NERF</span>')
        elements.plain_header("General Changes", dynamics=False)
        _TSPOT_SEEN.clear()
        outside = elements.li(row, '<span class="badge rework" data-tag="rework">REWORK</span>')
    finally:
        elements._State.current_patch_version = saved
    assert 'class="terrain-row"' in page_li and '<span class="badge tnum">1</span><span class="row-text">' in page_li
    assert btn in page_li and 'class="badge rework"' not in page_li and 'data-tag="rework"' in page_li
    assert '<span class="badge tnum">2</span>' in plain_li and 'class="badge nerf-text"' not in plain_li
    assert '<span class="badge tnum">1</span>' in next_li                         # each category counts from 1
    assert 'class="badge rework"' in outside and "terrain-row" not in outside and btn in outside  # elsewhere: the tag
    for patch, rows in _terrain_spot_index().items():
        for _match, names, _phrase, *_part in rows:
            for n in names:
                assert os.path.exists(os.path.join(_ROOT, "icons", "terrain", n)), n
                assert os.path.exists(os.path.join(_ROOT, "icons", "terrain", n[:-5] + "_lg.webp")), n


def test_a_note_outlines_only_its_own_objects():
    """The owner 2026-10-03: "a camps note shows only the camps, not the trees and everything else" — the first
    object word decides; the ground (cliff, ramp, path) gives none; 'show' in terrain_spots.json overrides."""
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "gen"))
    import terrain_shots as ts
    assert ts.show_keys("Moved the safelane medium amphibian neutral camp closest to the Tier 2 tower") == set(ts.CAMP_KEYS)
    assert ts.show_keys("Removed several trees from Dire Safelane small pull camp") == {"trees"}
    assert ts.show_keys("The tier 1 safe lane towers have been moved slightly away from their pull camps") == {"towers"}
    assert ts.show_keys("The ramp leading to the river and the Roshan Pit from the Dire Safe Lane pull area") == set()
    assert ts.show_keys("The cliff above the Dire Safe Lane small camp has been extended") == set()
    assert ts.show_keys("Twin Gates slightly moved away from the stairs") == {"twinGates"}
    assert ts.spot_keys({"match": "Cleared up some areas around the Tormentor locations", "show": ["trees"]}) == {"trees"}


def test_the_button_is_the_name_of_what_changed():
    """The owner 2026-10-03, examples of the words that open the pictures: "tier 1 safe lane towers", "several trees",
    "medium flooded camp", "safe lane small camp", "Tormentor spawns" — the subject word with the words describing it,
    up to an article, a side, a verb, a preposition or an adverb; and every note with pictures finds its words in its
    row, on the patch page and on the Terrain page."""
    from patch.terrain_notes import note_phrase, wrap_phrase
    assert note_phrase("The tier 1 safe lane towers have been moved slightly away") == "tier 1 safe lane towers"
    assert note_phrase("Removed several trees from Dire Safelane small pull camp") == "several trees"
    assert note_phrase("The medium flooded camp near the safe lane tier 2 towers moved closer") == "medium flooded camp"
    assert note_phrase("Radiant safe lane small camp has been slightly moved north") == "safe lane small camp"
    assert note_phrase("Tormentor spawns have been positioned closer towards Lotus Pools") == "Tormentor spawns"
    assert note_phrase("Radiant safe lane large camp's spawn box has been moved") == "safe lane large camp's spawn box"
    assert note_phrase("Twin Gates slightly moved away from the stairs") == "Twin Gates"
    assert note_phrase("The ramp leading from the Radiant tier 1 tower to the stream") == "ramp"
    assert note_phrase("Watchers now can't be activated") == "Watchers"
    assert wrap_phrase('a <b class="ramp">ramp</b> ramps', "ramp", "[{}]".format) == 'a <b class="ramp">[ramp]</b> ramps'
    assert wrap_phrase("trampoline", "ramp", "[{}]".format) is None
    from patch.terrain_notes import terrain_note
    with open(os.path.join(_ROOT, "data", "terrain_spots.json"), encoding="utf-8") as f:
        spots = json.load(f)
    for patch, entries in spots.items():
        for e in entries if not patch.startswith("_") else []:
            phrase, _shots = terrain_note(patch, e["match"] + " …")
            # a row with a picture under each of its words gives them all (7.38 "the map", "neutral camps", …)
            if e.get("part"):
                assert isinstance(phrase, tuple) and e["phrase"] in phrase, (patch, e["match"])
            else:
                assert phrase and phrase in e["match"], (patch, e["match"])


def test_moved_objects_leave_a_dashed_ghost_on_the_new_side():
    """The owner 2026-10-03: "on the new map show with a light dashed line where the object was before" — the new
    side's SVG carries a dashed outline at each moved object's old spot, in the moved group (so the switch hides it);
    the old side has none."""
    diff = terrain_index._load_diff("7.41")
    svg = terrain._highlights_svg(diff, lambda x, y: (x, y))
    new_camps = svg.split('tm-hl-camps tm-new"', 1)[1].split("</svg>", 1)[0]
    old_camps = svg.split('tm-hl-camps tm-old"', 1)[1].split("</svg>", 1)[0]
    assert 'class="tm-hl-g tm-hl-g-moved tm-hl-ghost"' in new_camps and "stroke-dasharray" in new_camps
    assert 'opacity="0.6"' in new_camps
    assert "tm-hl-ghost" not in old_camps
    js_css = read_css()
    assert ".terrain-compare.hl-hide-moved .tm-hl-g-moved" in js_css
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "gen"))
    import terrain_shots as ts
    src = open(ts.__file__, encoding="utf-8").read()
    # the ghost of a moved one's old spot on the new side: red dashed, faint (owner 2026-10-28: two colours only)
    assert 'if side == "new" and key != "trees":' in src and 'COLOUR["removed"] + (160,)' in src and "def _dashed(" in src
    # a camp's spawn box that moved a little: the old box dashed red on top of the new one (the owner 2026-10-03)
    boxes = src.split("def _boxes(", 1)[1].split("\ndef ", 1)[0]
    assert 'if side == "new":                # on top' in boxes and "_dashed_poly(" in boxes


def test_everything_on_the_old_side_is_dashed():
    """The owner 2026-10-03: "on the old versions let everything be dashed — then, looking at the new map layer, dashed
    clearly means old". 10-04, on striped dashes: "too thick, too few gaps — take the outline we already draw round
    a tree and just make it dashed": the old side strokes the merged squares' outer edge with thin, close dashes (the
    new side stays solid, with its dashed ghosts); a note picture draws the old side's outline with gaps too."""
    svg = terrain._highlights_svg(terrain_index._load_diff("7.41"), lambda x, y: (x, y))
    old_camps = svg.split('tm-hl-camps tm-old"', 1)[1].split("</svg>", 1)[0]
    new_camps = svg.split('tm-hl-camps tm-new"', 1)[1].split("</svg>", 1)[0]
    assert 'class="tm-hl-g tm-hl-g-moved tm-hl-dashed" fill="none" stroke="#ffd23f" stroke-width="2.04" ' \
           'stroke-dasharray="3.0 2.16"' in old_camps
    assert "mask=" not in old_camps and "tm-hl-dashed" not in new_camps
    trees = svg.split('tm-hl-trees tm-old"', 1)[1].split("</svg>", 1)[0]
    assert 'stroke-width="0.59" stroke-dasharray="0.88 0.63"' in trees   # trees: 0.7 line (2026-10-05), dashes 0.85x
    pytest.importorskip("PIL")
    from PIL import Image
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "gen"))
    import terrain_shots as ts

    def drawn(side, kind):
        img = Image.new("RGB", (200, 200))
        ts._outlines(img, 0, 0, 700, {"camps": {kind: [(0, 0)]}}, side, {"camps"}, 200, 3)
        return sum(1 for x in range(img.width) for y in range(img.height) if img.getpixel((x, y)) != (0, 0, 0))
    assert 0 < drawn("old", "removed") < 0.85 * drawn("new", "added")


def test_the_offlane_tower_note_shows_where_it_stands_and_where_it_moved():
    """The owner 2026-10-03 asked for pictures of 7.41's "Radiant offlane tier 2 tower has been adjusted slightly to
    the left": the map file moved it in 7.40, not 7.41. Two pictures: 7.40c → 7.41 with the tower marked white (it
    stands still), and 7.39e → 7.40 — a spot's third element names the patch whose maps it compares."""
    from patch.terrain_notes import terrain_note
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "gen"))
    import terrain_shots as ts
    row = "Radiant offlane tier 2 tower has been adjusted slightly to the left, such that creeps do not path on both sides"
    phrase, shots = terrain_note("7.41", row)
    assert phrase == "offlane tier 2 tower" and shots.count("<img") == 2
    entry = next(e for e in ts.spot_list()["7.41"] if row.startswith(e["match"]))
    assert [ts.spot_patch(s, "7.41") for s in entry["spots"]] == ["7.41", "7.40"]
    assert entry["mark_kind"] == "towers" and ts.MARK_KINDS["towers"] == ("npc_dota_tower", False)
    moved = terrain._changed_points(terrain_index._load_diff("7.40"))["towers"]["moved"]
    assert ((-6464, -872), (-6501, -872)) in moved                        # 37 units left, in 7.40
    moved_741 = terrain._changed_points(terrain_index._load_diff("7.41"))["towers"]["moved"]
    assert all(abs(a[0] + 6501) > 500 for a, _b in moved_741)            # and not in 7.41


def test_terrain_lists_keep_valves_order_without_tags():
    """No tags to sort by (2026-10-03): the Terrain page and the patch page keep Valve's order; the page's tag-order
    sorter leaves terrain rows alone."""
    html = terrain._changes_html([("7.41", [("A", "NERF", "Camps"), ("B", "BUFF", "Camps"), ("C", "REWORK", "Other")])],
                                 skip_first_head=True)
    assert html.index('row-text">A') < html.index('row-text">B') and "badge nerf" not in html
    from patch import page
    assert page._li_rank('<li class="terrain-row" data-tag="buff"><span class="badge-group"></span></li>') == 8


def test_the_patch_label_opens_its_notes_and_the_tiles_pop_out():
    """The owner 2026-10-03: "make the patch switcher clickable — it jumps to that patch (with the back arrow there)";
    "the On the map tiles slide out softly on hover, like our dynamics cells". The label is a link to the patch
    page's first terrain block (#terrain, on its View on map button) with ?from=<this Terrain page>, which gives the
    patch page a back arrow to the map."""
    from patch import elements
    elements._State.terrain_anchor = False
    first = elements.plain_header("Terrain Changes", dynamics=False, terrain_link="7.41")
    second = elements.plain_header("Terrain Changes", dynamics=False, terrain_link="7.41")
    elements.plain_header("General Changes", dynamics=False)
    assert '<a class="terrain-jump-btn" id="terrain" href="../terrain_741.html"' in first
    assert 'id="terrain"' not in second
    js = read_js()
    picker = js.split("function initSubpatchPicker()", 1)[1].split("function initChangeHighlights()", 1)[0]
    assert "document.createElement('a')" in picker and "'patches/' + ver.replace(/-v\\d+$/, '') + '.html'" in picker
    # a map update's page (terrain_742a-v3) has a '-' in its name: it gives the patch page a back arrow too (2026-12-08)
    assert "match(/(terrain_[0-9a-z-]+)\\.html$/)" in picker
    assert "'?from=' + here" in picker and "'#terrain'" in picker and "linkTo(groups[i].ver)" in picker
    assert "/^terrain_[0-9a-z-]+$/.test(fromParam)" in js and "back.href = '../' + fromParam + '.html'" in js
    css = read_css()
    hover = css.split(".tf-tile:hover {", 1)[1].split("}", 1)[0]
    assert "transform: scale(1.12)" in hover and "z-index: 2" in hover
    assert "a.tsp-label {" in css


def test_note_pictures_mark_camps_and_show_tier_icons():
    """Evolution / pull-timer notes mark the camp they are about (white); tier changes carry the camp icons, before
    and after (the owner 2026-10-03); a ground note can outline its changed no-ward cells."""
    sys.path.insert(0, os.path.join(_ROOT, "scripts", "gen"))
    import terrain_shots as ts
    spots = ts.spot_list()
    by_match = {e["match"]: e for es in spots.values() for e in es}
    e = by_match["The medium flooded camp near the bounty runes can now evolve twice"]
    assert e["mark"] and e["tiers"] == {"old": ["mid", "big"], "new": ["mid", "big", "ancient"]}
    assert by_match["Medium neutral camp near offlane defender's gate has been demoted"]["tiers"] == {
        "old": ["mid"], "new": ["small"]}
    assert ts.spot_keys(by_match["The ramp leading from the Radiant tier 1 tower to the stream"]) == {"nowards"}
    for es in spots.values():
        for e in es:
            for side in e.get("tiers", {}).values():
                assert all(t in ts.TIER_ICON for t in side), e["match"]


def test_a_chip_turns_off_the_layer_it_turned_on():
    """The owner 2026-10-03: a chip that switched its layer on switches it off again with the chip; a layer the viewer
    had on (or clicked meanwhile, "All" too) stays."""
    js = read_js()
    block = js.split("function initChangeHighlights() {", 1)[1].split("\n  }\n", 1)[0]
    assert "autoLayers[layer] = true;" in block
    assert "!on && autoLayers[layer] && !layerChipsOn(layer)" in block
    assert "if (!chipClick) {" in block and "b.dataset.layer !== 'all'" in block


def test_note_pictures_open_large_and_fold_under_the_button():
    js = read_js()
    block = js.split("Terrain note pictures", 1)[1][:3000]
    assert ".tshots-btn" in block and "pics.hidden = !open" in block and "img.dataset.large" in block
    css = read_css()
    assert ".tshots[hidden] { display: none; }" in css and "cursor: zoom-in" in css


def test_patch_pages_add_decoding_only_where_an_image_lacks_it():
    """patch/page.py gives every <img> decoding="async"; one that already has it (the terrain micro-screenshots)
    must not get it twice (2026-10-03)."""
    src = open(os.path.join(_ROOT, "patch", "page.py"), encoding="utf-8").read()
    assert "out.replace('<img ', '<img decoding=\"async\" ')" not in src
    import re
    rx = re.compile(r'<img (?![^>]*\bdecoding=)')
    html = '<img src="a.png"><img src="b.webp" loading="lazy" decoding="async">'
    assert rx.sub('<img decoding="async" ', html).count("decoding=") == 2


def test_the_picker_lists_patches_not_ranges():
    html = terrain._picker_html(["7.39b", "7.39"], "7.39b")
    assert '<a class="version-item current" href="terrain_739b.html"' in html and "–" not in html


def test_a_patch_page_links_to_its_own_terrain_page():
    from patch.elements import plain_header
    assert 'href="../terrain_739b.html"' in plain_header("Terrain Changes", dynamics=False, terrain_link="7.39b")


def test_a_changed_tree_outlines_its_own_square_dashed_on_the_old_map():
    """The owner 2026-10-04 (a red dashed contour round a grove vs the row pictures' coloured squares): "outline the
    square itself in the colour of its change, only dashed". Old side: each tree's own 6.4 square, dashed, over a
    faded solid of the same colour (the green border must not show in the gaps); new side: solid squares where they
    stand, a faint dashed square where a moved tree stood."""
    sq = terrain._square_outlines("removed", [(10, 10), (12, 10)], 3.2, "#ff4d4d", 0.7, dashed=True)
    # the line sits OUTSIDE the square (owner 2026-10-05: "on the outer edge"): 3.2 + 0.59 / 2 = 3.5
    assert sq.count('<rect x="6.5" y="6.5" width="7.0" height="7.0"/>') == 2         # underlay + dashes
    assert '<g stroke-width="0.59" stroke-opacity="0.35">' in sq and 'stroke-dasharray="0.88 0.63"' in sq
    solid = terrain._square_outlines("added", [(10, 10)], 3.2, "#5dff8a", 0.7, dashed=False)
    assert '<rect x="6.45" y="6.45" width="7.1" height="7.1"/>' in solid
    assert "stroke-dasharray" not in solid and 'stroke-width="0.7"' in solid
    ghost = terrain._square_outlines("moved", [(10, 10)], 3.2, "#ffd23f", 1.6, dashed=True, ghost=True)
    assert "tm-hl-ghost" in ghost and 'opacity="0.6"' in ghost
    assert terrain._square_outlines("moved", [], 3.2, "#ffd23f", 1.6, dashed=True) == ""


def test_a_teaser_row_shows_the_teaser_icon_not_the_word():
    # owner 2026-11-19: "почему в terrain слова teaser, а не иконка"
    # ... and the diamonds as on the patch pages, the tentacle in the teaser's place (owner 2026-11-19)
    from patch.tag_marks import terrain_rows_tagged
    li = terrain_rows_tagged(terrain._change_li("Y'ai 'ng'ngah, Shuggoth h'ee", "TEASER", None, "7.42", num=3))
    assert 'class="tnum-dia tnum-teaser"' in li and ">TEASER<" not in li and ">3<" not in li
    assert ".tnum-dia.tnum-teaser::before" in read_css()
    assert "tnum-dia" in terrain_rows_tagged(terrain._change_li("Trees moved", "REWORK", None, "7.42", num=1))


def test_point_markers_grow_slower_than_the_map_in_zoom():
    """The owner 2026-12-10, on a fullscreen zoom where camp and rune icons covered the ground: "иконки при зуме
    большие". Camp icons, entity markers and their change outlines are drawn round (0, 0) inside .tm-pt, which the
    page scales by --tm-pt-k = zoom^(0.3 - 1): zoom x4 draws them x1.5, not x4."""
    diff = terrain_index._load_diff("7.41")
    svg, _counts = terrain._markers_svg(diff)
    camps = svg.split('tm-layer-camps', 1)[1].split("</svg>", 1)[0]
    towers = svg.split('tm-layer-towers tm-new', 1)[1].split("</svg>", 1)[0]
    for layer in (camps, towers):
        assert '<g class="tm-pt">' in layer and 'transform="translate(' in layer
    assert '<image href="icons/camps/' in camps and 'x="-15.0" y="-15.0"' in camps     # centred on the spot
    assert 'cx=' not in towers                                                         # discs sit at (0, 0)
    hl = terrain._highlights_svg(diff, lambda x, y: (x, y))
    old_camps = hl.split('tm-hl-camps tm-old"', 1)[1].split("</svg>", 1)[0]
    assert '<g class="tm-pt"><rect x="-18.0"' in old_camps                             # the outline scales with it
    assert re.search(r"\.tm-pt\{[^}]*transform:scale\(var\(--tm-pt-k,1\)\)", re.sub(r"\s+", "", read_css()))
    js = read_js()
    assert "var PT_GROW = 0.3;" in js and "Math.pow(z, PT_GROW - 1)" in js
    assert "root.style.setProperty('--tm-pt-k'" in js
