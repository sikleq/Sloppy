"""server.dll's neutral camp table -> data/rules/camp_table.json[<version>] — no IDA, no address to look up by hand
(owner 2026-11-22: "нельзя автоматически научить?").

The table (read once with the IDA researcher, server.dll 6975 / 6989): 4 tiers (spawner neutralType 0 small, 1 medium,
2 large, 3 ancient). Each tier is an int32 make-up count N (+4 zero bytes), then N make-ups and one empty closing
make-up, 5 char* npc names each (0x28); an empty string or a null pointer is no unit. With N = 7 a tier is 0x148 bytes.
Make-up i is the map's spawn type i+1. A flooded camp grows by reading its make-up one tier up.

Found by its shape, not its address: every qword pointing at the string "npc_dota_neutral_kobold" is tried as a slot of
tier 0; the base whose four tiers all read as neutral creep names is the table. Exactly one must fit, else it stops.
2026-12-01 (second look at leamare/dota2-tools-linux neutral_camps.py, same 28 make-ups on 6989 / 6996 / 6999):
- the tier size comes from the table's own count, so a new make-up in a patch reads without a code change;
- a unit slot counts only if the DLL's base-relocation table lists it as a pointer (no chance bytes);
- the closing make-up must be empty and every tier must have the same count;
- names are checked against data/stats/<version>/npc_units.json when it exists;
- changes against the previous stored patch are printed;
- the installed game's server.dll is kept in .cache/server_dll/<build>/ (not in git) to re-read old builds later.
The json keeps N + 1 rows per tier (the empty closing make-up last), as before.

    python scripts/gen/camp_table.py 7.42                       # the installed game's server.dll
    python scripts/gen/camp_table.py 7.41f --dll path/to/server.dll
"""
import argparse
import json
import os
import shutil
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(_ROOT, "data", "rules", "camp_table.json")
KEEP = os.path.join(_ROOT, ".cache", "server_dll")
GAME = os.environ.get("DOTA_DIR", r"C:\Program Files (x86)\Steam\steamapps\common\dota 2 beta")
DLL = os.path.join(GAME, "game", "dota", "bin", "win64", "server.dll")
MAKEUP, SLOTS, TIERS = 0x28, 5, 4
MAX_MAKEUPS = 32                  # a sanity limit on the stored count, not a game value (7 in 7.42)
PREFIX = b"npc_dota_neutral_"
DIR64 = 10                        # IMAGE_REL_BASED_DIR64


def tier_size(count):
    return 8 + (count + 1) * MAKEUP


class Image:
    """A PE file's sections and DIR64 relocations, enough to follow pointers (no pefile needed in CI)."""

    def __init__(self, path):
        with open(path, "rb") as f:
            self.raw = f.read()
        r = self.raw
        if r[:2] != b"MZ":
            raise SystemExit(f"{path}: not a PE file")
        pe = int.from_bytes(r[0x3C:0x40], "little")
        nsec = int.from_bytes(r[pe + 6:pe + 8], "little")
        opt = pe + 24
        self.base = int.from_bytes(r[opt + 24:opt + 32], "little")
        sec = opt + int.from_bytes(r[pe + 20:pe + 22], "little")
        self.secs = []
        for i in range(nsec):
            s = sec + 40 * i
            vsize, va, rsize, ptr = (int.from_bytes(r[s + o:s + o + 4], "little") for o in (8, 12, 16, 20))
            self.secs.append((va, max(vsize, rsize), ptr, rsize))
        self.relocs = set()
        rva = int.from_bytes(r[opt + 112 + 5 * 8:opt + 116 + 5 * 8], "little")
        end = rva + int.from_bytes(r[opt + 116 + 5 * 8:opt + 120 + 5 * 8], "little")
        while rva < end:
            o = self.off(rva)
            if o is None:
                raise SystemExit(f"{path}: relocation table outside the file")
            page = int.from_bytes(r[o:o + 4], "little")
            size = int.from_bytes(r[o + 4:o + 8], "little")
            if size < 8:
                raise SystemExit(f"{path}: broken relocation block")
            for i in range(8, size, 2):
                e = int.from_bytes(r[o + i:o + i + 2], "little")
                if e >> 12 == DIR64:
                    self.relocs.add(page + (e & 0xFFF))
            rva += size
        if not self.relocs:
            raise SystemExit(f"{path}: no DIR64 relocations — cannot tell pointers from chance bytes")

    def off(self, rva):
        for va, size, ptr, rsize in self.secs:
            if va <= rva < va + size:
                return ptr + rva - va if rva - va < rsize else None
        return None

    def rva_of(self, off):
        for va, _size, ptr, rsize in self.secs:
            if ptr <= off < ptr + rsize:
                return va + off - ptr
        return None

    def dword(self, rva):
        o = self.off(rva)
        return None if o is None else int.from_bytes(self.raw[o:o + 4], "little")

    def qword(self, rva):
        o = self.off(rva)
        return None if o is None else int.from_bytes(self.raw[o:o + 8], "little")

    def cstr(self, va):
        o = self.off(va - self.base)
        if o is None:
            return None
        end = self.raw.find(b"\0", o, o + 96)
        return None if end < 0 else self.raw[o:end]

    def unit(self, rva):
        """The npc name in a slot: '' for no unit, None when the slot is not a unit slot."""
        p = self.qword(rva)
        if p is None:
            return None
        if rva not in self.relocs:
            return "" if p == 0 else None
        name = self.cstr(p)
        if name is None or (name and not name.startswith(PREFIX)):
            return None
        return name.decode()


def read_table(img, base):
    """{tier: [[npc, …] × (count + 1)]} at `base`, or None when it is not the table."""
    count = img.dword(base)
    if count is None or not 1 <= count <= MAX_MAKEUPS or img.dword(base + 4) != 0:
        return None
    size = tier_size(count)
    tiers = {}
    for t in range(TIERS):
        tb = base + t * size
        if img.dword(tb) != count or img.dword(tb + 4) != 0:
            return None
        rows = []
        for m in range(count + 1):
            row = []
            for s in range(SLOTS):
                name = img.unit(tb + 8 + m * MAKEUP + s * 8)
                if name is None:
                    return None
                if name:
                    row.append(name)
            rows.append(row)
        if rows[-1] or not any(rows[:-1]):
            return None                                   # the closing make-up is empty, the rest are not all empty
        tiers[str(t)] = rows
    flat0 = sum(tiers["0"], [])
    ancient = sum(tiers["3"], [])
    if "npc_dota_neutral_kobold" not in flat0 or not any(n in ancient for n in (
            "npc_dota_neutral_black_dragon", "npc_dota_neutral_granite_golem")):
        return None
    return tiers


def find_table(img):
    """(rva, tiers) of the one place the table fits; raises when none or several do."""
    target = img.raw.find(b"\0npc_dota_neutral_kobold\0")
    if target < 0:
        raise SystemExit("server.dll has no npc_dota_neutral_kobold string")
    va = img.base + img.rva_of(target + 1)
    needle = va.to_bytes(8, "little")
    found, tried = {}, set()
    pos = img.raw.find(needle)
    while pos >= 0:
        ref = img.rva_of(pos)
        if ref is not None and ref in img.relocs:
            for m in range(MAX_MAKEUPS):
                for s in range(SLOTS):
                    base = ref - 8 - m * MAKEUP - s * 8
                    if base not in tried:
                        tried.add(base)
                        t = read_table(img, base)
                        if t:
                            found[base] = t
        pos = img.raw.find(needle, pos + 1)
    if len(found) != 1:
        raise SystemExit(f"camp table: {len(found)} places fit ({[hex(b) for b in found]}) — read it with the IDA "
                         "researcher and fix the layout in this script")
    return next(iter(found.items()))


def check_names(tiers, version, stats_dir=None):
    """Every unit must be an npc of the patch (data/stats/<version>/npc_units.json); False when there is no list."""
    path = os.path.join(stats_dir or os.path.join(_ROOT, "data", "stats"), version, "npc_units.json")
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        known = json.load(f)
    unknown = sorted({n for rows in tiers.values() for row in rows for n in row if n not in known})
    if unknown:
        raise SystemExit(f"camp table: not in {path}: {unknown}")
    return True


def changes(old, new):
    """Lines 'tier t, make-up m: old -> new' between two tables."""
    out = []
    for t in sorted(set(old) | set(new), key=int):
        a, b = old.get(t, []), new.get(t, [])
        for m in range(max(len(a), len(b))):
            x = sorted(a[m]) if m < len(a) else []
            y = sorted(b[m]) if m < len(b) else []
            if x != y:
                out.append(f"tier {t}, make-up {m + 1}: {[n[len(PREFIX):] for n in x]} -> {[n[len(PREFIX):] for n in y]}")
    return out


def keep_dll(path, build):
    """A copy of the installed server.dll by build, to re-read later (local, .cache is not in git)."""
    if build is None:
        return None
    dst = os.path.join(KEEP, str(build), "server.dll")
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(path, dst + ".part")
        os.replace(dst + ".part", dst)
    return dst


def installed_build(dll):
    inf = os.path.join(os.path.dirname(dll), "..", "..", "steam.inf")
    try:
        with open(inf, encoding="utf-8") as f:
            return next(int(line.split("=")[1]) for line in f if line.startswith("ClientVersion"))
    except (OSError, StopIteration, ValueError):
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version")
    ap.add_argument("--dll", default=DLL)
    ap.add_argument("--build", type=int, help="the build number to record (default: from steam.inf)")
    args = ap.parse_args(argv)
    img = Image(args.dll)
    rva, tiers = find_table(img)
    build = args.build if args.build is not None else installed_build(args.dll)
    named = check_names(tiers, args.version)
    with open(OUT, encoding="utf-8") as f:
        data = json.load(f)
    prev = [v for v in data if not v.startswith("_") and v != args.version]
    data[args.version] = {"build": build, "table_rva": hex(rva), "tiers": tiers}
    tmp = OUT + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, OUT)
    print(f"{args.version}: camp table at {hex(rva)} (build {build}), make-ups per tier "
          f"{ {t: sum(1 for r in rows if r) for t, rows in tiers.items()} }"
          + ("" if named else f" — names NOT checked: no data/stats/{args.version}/npc_units.json"))
    if prev:
        diff = changes(data[prev[-1]]["tiers"], tiers)
        print(f"against {prev[-1]}: " + ("no change" if not diff else f"{len(diff)} make-ups changed"))
        for line in diff:
            print("  " + line)
    if os.path.abspath(args.dll) == os.path.abspath(DLL):
        kept = keep_dll(args.dll, build)
        if kept:
            print(f"server.dll kept: {kept}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
