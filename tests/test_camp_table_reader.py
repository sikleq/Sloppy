"""scripts/gen/camp_table.py on a tiny hand-made PE (2026-12-01): no installed game needed, so the reader is checked on
every run, not only when the game's build equals the stored one. Guards: the tier size follows the table's own
count (a patch that adds a make-up still reads), a slot counts only with a DIR64 relocation, the closing make-up
must be empty, names are checked against npc_units, changes against the previous patch are listed."""
import json
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "gen"))
import camp_table as ct  # noqa: E402

BASE = 0x180000000
RDATA, DATA, RELOC = 0x1000, 0x2000, 0x3000
N = "npc_dota_neutral_"


def make_pe(tmp_path, makeups, count=None, drop_reloc=False, sentinel=None):
    """A PE32+ with the camp table in .data (count + 1 make-ups per tier), names in .rdata, DIR64 relocs."""
    count = len(makeups[0]) if count is None else count
    names = sorted({u for tier in makeups for row in tier for u in row} | {""})
    rdata, addr = b"\0", {}
    for n in names:
        addr[n] = RDATA + len(rdata)
        rdata += n.encode() + b"\0"
    data, relocs = b"", []
    for tier in makeups:
        data += struct.pack("<II", count, 0)
        rows = list(tier) + [sentinel or []]
        for row in rows:
            for s in range(5):
                rva = DATA + len(data)
                name = row[s] if s < len(row) else ""
                data += struct.pack("<Q", BASE + addr[name])
                relocs.append(rva)
    if drop_reloc:
        relocs = relocs[1:]
    block = b""
    for page in sorted({r & ~0xFFF for r in relocs}):
        ents = [(10 << 12) | (r & 0xFFF) for r in relocs if r & ~0xFFF == page]
        ents += [0] * (len(ents) % 2)
        block += struct.pack("<II", page, 8 + 2 * len(ents)) + struct.pack(f"<{len(ents)}H", *ents)
    secs = [(b".rdata", RDATA, rdata), (b".data", DATA, data), (b".reloc", RELOC, block)]
    pe, opt_size = 0x40, 240
    opt = pe + 24
    head = bytearray(0x400)
    head[:2] = b"MZ"
    struct.pack_into("<I", head, 0x3C, pe)
    head[pe:pe + 4] = b"PE\0\0"
    struct.pack_into("<HH", head, pe + 4, 0x8664, len(secs))
    struct.pack_into("<H", head, pe + 20, opt_size)
    struct.pack_into("<HQ", head, opt, 0x20B, 0)
    struct.pack_into("<Q", head, opt + 24, BASE)
    struct.pack_into("<II", head, opt + 112 + 5 * 8, RELOC, len(block))
    body, ptr = b"", 0x400
    for i, (name, va, raw) in enumerate(secs):
        raw = raw + b"\0" * (-len(raw) % 0x200)
        struct.pack_into("<8sIIII", head, opt + opt_size + 40 * i, name, len(raw), va, len(raw), ptr)
        body += raw
        ptr += len(raw)
    p = tmp_path / "server.dll"
    p.write_bytes(bytes(head) + body)
    return str(p)


def tiers_742():
    t0 = [[N + "kobold", N + "kobold", N + "kobold_tunneler", N + "kobold_taskmaster"], [N + "gnoll_assassin"] * 3]
    t1 = [[N + "ogre_mauler", N + "ogre_mauler", N + "ogre_magi"], [N + "radigull"] * 2]
    t2 = [[N + "centaur_khan", N + "centaur_outrunner", N + "centaur_outrunner"], [N + "eimermole"]]
    t3 = [[N + "granite_golem", N + "rock_golem", N + "rock_golem"], [N + "black_dragon"]]
    return [t0, t1, t2, t3]


def test_reads_the_table_and_keeps_the_closing_row(tmp_path):
    rva, tiers = ct.find_table(ct.Image(make_pe(tmp_path, tiers_742())))
    assert rva == DATA
    assert tiers["1"] == [[N + "ogre_mauler", N + "ogre_mauler", N + "ogre_magi"], [N + "radigull"] * 2, []]


def test_a_patch_with_more_make_ups_reads_without_a_code_change(tmp_path):
    t = tiers_742()
    for tier in t:
        tier += [[N + "harpy_scout"], [N + "ghost"], [N + "fel_beast"], [N + "mud_golem"], [N + "dark_troll"],
                 [N + "wildkin"], [N + "satyr_trickster"]]                     # 9 make-ups (7.42 has 7)
    _rva, tiers = ct.find_table(ct.Image(make_pe(tmp_path, t)))
    assert [len(rows) for rows in tiers.values()] == [10, 10, 10, 10]


def test_slot_without_relocation_or_full_closing_row_is_not_the_table(tmp_path):
    with pytest.raises(SystemExit):
        ct.find_table(ct.Image(make_pe(tmp_path, tiers_742(), drop_reloc=True)))
    with pytest.raises(SystemExit):
        ct.find_table(ct.Image(make_pe(tmp_path, tiers_742(), sentinel=[N + "kobold"])))


def test_names_checked_and_changes_listed(tmp_path):
    _rva, tiers = ct.find_table(ct.Image(make_pe(tmp_path, tiers_742())))
    stats = tmp_path / "stats" / "7.99"
    stats.mkdir(parents=True)
    (stats / "npc_units.json").write_text(json.dumps({n: {} for rows in tiers.values() for r in rows for n in r}))
    assert ct.check_names(tiers, "7.99", str(tmp_path / "stats")) is True
    assert ct.check_names(tiers, "7.98", str(tmp_path / "stats")) is False
    (stats / "npc_units.json").write_text("{}")
    with pytest.raises(SystemExit):
        ct.check_names(tiers, "7.99", str(tmp_path / "stats"))
    new = json.loads(json.dumps(tiers))
    new["1"][1] = [N + "satyr_trickster"]
    assert ct.changes(tiers, new) == ["tier 1, make-up 2: ['radigull', 'radigull'] -> ['satyr_trickster']"]
    assert ct.changes(tiers, tiers) == []
