"""The Formulas page (builders/formulas.py, owner 2026-12-29): its numbers are those of Valve's notes and the game files, the browser
counts as the builder does, and a new patch that touches a formula fails here instead of leaving the page behind in silence."""
import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "builders")]

import formulas as page  # noqa: E402
from patch.versions import version_key  # noqa: E402

RULES = page.load()
BY_ID = {f["id"]: f for f in RULES["formulas"]}
WORDS = re.compile(r"\bper (?:minute|level|point|hero level|upgrade|cycle|interval)|every 7|bount(?:y|ies)|experience|\bxp\b|respawn|assist|net ?worth"
                   r"|buyback|roshan|tormentor|reflect|barrier|the shining|courier|base (?:hero )?(?:health|armor|damage)|attribute|intelligence"
                   r"|strength|agility|cooldown reduction|evasion|gold", re.I)


def at(key, version, name=None, xs=()):
    f = BY_ID[key]
    return [round(page.value(RULES, f, version, {name: x} if name else {}), 2) for x in xs or (None,)]


@pytest.mark.parametrize("key, version, name, xs, numbers", [
    # Valve's notes
    ("streak", 0, "Streak", range(3, 11), [60, 100, 150, 210, 280, 360, 450, 550]),                    # 7.31
    ("streak", 1, "Streak", range(3, 11), [100, 135, 170, 205, 240, 275, 310, 345]),                   # 7.31
    ("streak", 2, "Streak", (3, 10), [200, 690]), ("streak", 3, "Streak", (3, 10), [60, 480]),         # 7.25
    ("wisdom", 1, "Minute", (7, 14, 21), [200, 500, 800]),                                             # 7.41
    ("levels", 0, "Level", (30,), [66600]), ("levels", 1, "Level", (30,), [64400]),                    # 7.42
    ("respawn", 2, "Level", (12, 13, 17, 18, 21, 24, 25), [48, 52, 60, 70, 78, 90, 100]),              # 7.13
    ("respawn", 1, "Level", range(1, 6), [6, 8, 10, 14, 16]),                                          # 7.24
    ("magic", 0, "Intelligence", (0, 8), [25, 26]),                                                    # 7.42
    ("tormregen", 1, "Minute", (20, 40), [110, 180]), ("tormregen", 2, "Minute", (20, 40), [140, 240]),     # 7.39
    ("torm", 2, "Minute", (20, 40), [2400, 2800]), ("torm", 3, "Minute", (20, 40), [2500, 2900]),      # 7.39
    # the mechanics base, build 7052
    ("streak", 0, "Streak", (2, 14), [0, 550]), ("kill", 0, "VictimLevel", (30,), [400]),
    ("armor", 0, "Armor", (-10, 10, 20), [-37.5, 37.5, 54.55]), ("killxp", 0, "VictimXP", (60000,), [4858]),
    ("wisdom", 0, "Minute", (7, 14, 21, 28), [200, 400, 600, 800]), ("courier", 0, "Level", (1, 10, 30), [50, 95, 195]),
    ("roshan", 0, "Minute", (20, 45), [215, 390]), ("assist", 0, "Heroes", (1, 5), [435, 99]), ("assist", 1, "Heroes", (1, 5), [430, 134]),
    ("levels", 0, "Level", (2, 6, 12, 18, 25), [250, 2850, 9875, 19700, 36600]),
    ("respawn", 0, "Level", (1, 6, 11, 12, 17, 18, 25, 30), [12, 26, 36, 44, 54, 65, 100, 100]),
    ("attack", 0, "AttackSpeed", (200,), [0.85]), ("roshmin", 0, "RoshanDeaths", (1, 4, 7), [8, 5, 5]),
    ("roshmax", 0, "RoshanDeaths", (1, 4, 7), [11, 8, 5]), ("reflect", 0, "TormentorDeaths", (0, 3, 9), [45, 60, 60]),
    ("courgold", 0, "Level", (1, 30), [25, 170]), ("courspeed", 0, "Level", (1,), [290]), ("rangedxp", 0, "Minute", (0, 7.4, 7.5), [69, 69, 77]),
])
def test_numbers_of_the_notes_and_the_base(key, version, name, xs, numbers):
    assert at(key, version, name, xs) == numbers


def test_experience_tables_are_the_steps_of_the_notes():
    def steps(name):
        t = [x for x in RULES["tables"][name] if x is not None]
        return dict(enumerate((b - a for a, b in zip(t, t[1:])), 2))
    s26, s22, s21, s19 = (steps(f"xp_{v}") for v in ("7.26b", "7.22", "7.21", "7.19b"))
    assert [s26[n] for n in range(9, 14)] == [890, 930, 970, 1010, 1050] and [s22[n] for n in range(9, 14)] == [780, 810, 840, 870, 900]
    assert (s22[5], s22[6]) == (580, 600) and (s21[5], s21[6]) == (600, 620)
    assert all(s22[n] - s21[n] == 100 for n in range(19, 26))
    assert [s21[n] for n in range(7, 13)] == [720, 750, 780, 810, 840, 870] and [s19[n] for n in range(7, 13)] == [640, 660, 680, 800, 820, 840]
    assert s19[2] == 230 and len(s19) == 24                       # 25 levels then


def _newest(name):
    found = sorted((ROOT / "data" / "stats").glob(f"*/{name}"), key=lambda p: version_key(p.parent.name))
    if not found:
        pytest.skip(f"{name} is not on this disk (tools/game_files.py materialize)")
    return found[-1].read_text(encoding="utf-8", errors="replace")


def _block(text, name):
    m = re.search(rf'^(\s*)"{name}"\s*\n\1\{{(.*?)^\1\}}', text, re.S | re.M)
    assert m, name
    return m.group(2)


def _number(block, key):
    m = re.search(rf'"{key}"\s+"([-\d.]+)"|"{key}"\s*\{{[^}}]*?"value"\s+"([-\d.]+)"', block)
    assert m, key
    return float(m.group(1) or m.group(2))


def test_now_is_what_the_newest_game_files_say():
    """What a patch may change without a word: the bases and the growth that stand in the files."""
    units, abilities = _newest("npc_units.txt"), _newest("npc_abilities.txt")
    base = _newest("npc_dota_hero_base.txt")
    melee, ranged, rosh = (_block(units, f"npc_dota_{n}") for n in ("creep_goodguys_melee", "creep_goodguys_ranged", "roshan"))

    def middle(b):
        return (_number(b, "BountyGoldMin") + _number(b, "BountyGoldMax")) / 2
    start = {"meleehp": _number(melee, "StatusHealth"), "rangedhp": _number(ranged, "StatusHealth"), "meleegold": middle(melee),
             "rangedgold": middle(ranged), "rangedxp": _number(ranged, "BountyXP"), "roshhp": _number(rosh, "StatusHealth"),
             "roshan": _number(rosh, "AttackDamageMin"), "rosharmor": _number(rosh, "ArmorPhysical")}
    assert {k: at(k, 0, "Minute", (0,))[0] for k in start} == start
    slam, roar, shield, reflect, shining, neutral = (_block(abilities, n) for n in (
        "roshan_slam", "roshan_revengeroar", "miniboss_unyielding_shield", "miniboss_reflect", "miniboss_radiance", "neutral_upgrade"))
    line = {"slam": (slam, "damage", "damage_growth"), "roar": (roar, "damage", "damage_growth"), "torm": (shield, "damage_absorb", "absorb_bonus_per_interval"),
            "tormregen": (shield, "regen_per_second", "regen_bonus_per_interval"), "shining": (shining, "aura_damage", "aura_damage_per_upgrade")}
    for key, (block, first, grow) in line.items():
        a, b = _number(block, first), _number(block, grow)
        assert at(key, 0, "Minute", (0, 10)) == [a, a + 10 * b], key
    assert at("reflect", 0, "TormentorDeaths", (0, 1)) == [_number(reflect, "passive_reflection_pct") + 20 * _number(reflect, "passive_reflection_bonus_per_interval")
                                                          + n * _number(reflect, "passive_reflection_bonus_per_kill") for n in (0, 1)]
    assert _number(neutral, "increase_time") == 450
    assert at("neutralhp", 0, "Minute", (7.5,)) == [_number(neutral, "increase_health")] and at("neutralxp", 0, "Minute", (7.5,)) == [_number(neutral, "increase_xp")]
    assert at("health", 0, "Strength", (0,)) == [_number(base, "StatusHealth")] and at("mana", 0, "Intelligence", (0,)) == [_number(base, "StatusMana")]
    assert at("hpregen", 0, "Strength", (0,)) == [_number(base, "StatusHealthRegen")] and BY_ID["attack"]["start"]["AttackTime"] == _number(base, "AttackRate")


def _notes(o):
    if isinstance(o, dict):
        if "general_notes" in o:
            return o["general_notes"]
        for v in o.values():
            found = _notes(v)
            if found is not None:
                return found
    return None


def read_notes(path):
    """The General section's rows that may be about a formula: their number and a fingerprint, so a corrected row is seen too."""
    rows = [re.sub(r"<[^>]+>", " ", row.get("note") or "") + " " + re.sub(r"<[^>]+>", " ", row.get("info") or "")
            for block in _notes(json.loads(path.read_text(encoding="utf-8"))) or () for row in block.get("generic") or ()]
    rows = [" ".join(r.split()) for r in rows if WORDS.search(r)]
    return rows, f"{len(rows)} {hashlib.sha1(chr(10).join(rows).encode()).hexdigest()[:8]}"


def test_every_patch_note_that_may_change_a_formula_was_read():
    now = {p.name.split("_")[0]: read_notes(p) for p in ROOT.glob("data/7.*_datafeed.json")}
    assert sum(bool(rows) for rows, _ in now.values()) >= 5, "the notes were not read"
    changed = {v: {"seen": mark, "rows": rows} for v, (rows, mark) in now.items() if rows and RULES["seen"].get(v) != mark}
    assert not changed, ("read these notes, bring data/rules/formulas.json up to date (a new version on top of the formula that changed), then "
                         f"write their mark into its \"seen\": {json.dumps(changed, ensure_ascii=False, indent=1)}")


def test_bounty_rune_is_the_one_of_the_runes_page():
    periods = {p["from"]: p["bounty"] for p in json.loads((ROOT / "data" / "rules" / "runes.json").read_text(encoding="utf-8"))["periods"]}
    import runes
    for i, (patch, _expr) in enumerate(BY_ID["bounty"]["versions"]):
        assert at("bounty", i, "Minute", (10, 20, 40)) == [runes.gold(periods[patch], m) for m in (10, 20, 40)], patch


def test_the_formulas_shown_on_the_patch_pages_are_these():
    same = {"Assist Gold Formula": ("assist", {"VictimNetworth": 10000, "NumHeroes": 3}), "Hero kill bounty": ("kill", {"VictimLevel": 15, "KillstreakFactor": 0})}
    found = 0
    for path in (ROOT / "content").glob("p7*.py"):
        for name, old, new in re.findall(r'formula_change\("([^"]+)", "([^"]+)", "([^"]+)"', path.read_text(encoding="utf-8")):
            assert name in same, f"{path.name}: {name} is on a patch page and not on the Formulas page"
            key, env = same[name]
            wanted = [page._math.floor(eval(e, {"__builtins__": {}}, env)) for e in (new, old)]
            assert [at(key, i)[0] for i in (0, 1)] == wanted, name
            found += 1
    assert found >= 2


@pytest.mark.skipif(not shutil.which("node"), reason="no node here")
def test_the_browser_counts_as_the_builder():
    script = (ROOT / "src" / "js" / "formulas.js").read_text(encoding="utf-8")
    part = script[script.index("// calc: begin"):script.index("// calc: end")]
    run = ("const data = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n" + part +
           "\nconsole.log(JSON.stringify(data.formulas.map((f) => f.versions.map((v, i) => v[2] ? null : "
           "[...columnsOf(f), -5, 1e7].map((x) => value(f, i, {...f.start, [f.x]: x}))))));")
    done = subprocess.run(["node", "-e", run], input=json.dumps(RULES), capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0, done.stderr
    for f, browser in zip(RULES["formulas"], json.loads(done.stdout), strict=True):
        for i, v in enumerate(f["versions"]):
            ours = None if len(v) > 2 else [page.value(RULES, f, i, {f["x"]: x}) for x in [*page.columns(f), -5, 1e7]]
            assert browser[i] == pytest.approx(ours) if ours and None not in ours else browser[i] == ours, (f["id"], v)


def test_the_page_lists_every_formula():
    html = page.render_html()
    assert len(RULES["formulas"]) == 44 and html.count("<option") == html.count("data-id=") == 44
    body = html[html.index("fm-page"):]
    assert "·" not in body and " | " not in body
    data = json.loads(re.search(r'id="formulas-data">(.*?)</script>', html, re.S).group(1))
    assert [f["id"] for f in data["formulas"]] == list(BY_ID) and "7.42" in data["pages"] and "seen" not in data


def _broken(change):
    rules = copy.deepcopy(RULES)
    change(rules, rules["formulas"][0])
    return rules


@pytest.mark.parametrize("change", [
    lambda r, f: r.__setitem__("formulas", r["formulas"][:5]),
    lambda r, f: f["versions"].__setitem__(0, ["7.99", "1"]),
    lambda r, f: f["versions"].reverse(),
    lambda r, f: f["versions"].__setitem__(0, ["7.42", "100 + 10 * Nobody"]),
    lambda r, f: f["versions"].__setitem__(0, ["7.42", "__import__('os')"]),
    lambda r, f: f.__setitem__("x", "Streak"),
    lambda r, f: r["tables"].__setitem__("xp_7.42", [1, 2]),
])
def test_a_wrong_file_stops_the_build(change):
    with pytest.raises((ValueError, RuntimeError)):
        page.check(_broken(change))
