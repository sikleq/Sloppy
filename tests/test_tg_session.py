"""Encrypted Telegram login (scripts/fetch/tg_session.py, from tg-emoji 2026-12-21): never a plain copy on disk, the
same data after a round trip, and every TelegramClient in the repo opens the encrypted login."""
import re
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
KEY = bytes(range(256))  # a fake 256-byte auth key


@pytest.fixture
def T():
    """The module; CI runs on Linux without telethon, and DPAPI is Windows-only."""
    if sys.platform != "win32":
        pytest.skip("DPAPI is Windows-only")
    pytest.importorskip("telethon")
    sys.path.insert(0, str(ROOT / "scripts" / "fetch"))
    import tg_session
    return tg_session


def make_plain(T, base: Path):
    """A plain Telethon session with a login and one cached chat, as the old .tg_signatures.session."""
    s = T.SQLiteSession(str(base))
    s.set_dc(2, "149.154.167.51", 443)
    s._execute("update sessions set auth_key = ?", KEY)
    s._execute("insert into entities values (?, ?, ?, ?, ?, ?)", 777, 1, "someone", None, "Some One", 0)
    s.close()
    return base.with_name(base.name + ".session")


def encrypted(T, tmp_path):
    base = tmp_path / ".tg_signatures"
    make_plain(T, base)
    T.encrypt_plain(base)
    return base, tmp_path / ".tg_signatures.session.dpapi"


def test_protect_round_trip_and_tamper(T):
    blob = T.protect(b"secret login")
    assert b"secret login" not in blob
    assert T.unprotect(blob) == b"secret login"
    broken = bytearray(blob)
    broken[-5] ^= 0xFF
    with pytest.raises(OSError):
        T.unprotect(bytes(broken))


def test_encrypt_plain_removes_plain_and_keeps_login(T, tmp_path):
    base = tmp_path / ".tg_signatures"
    plain = make_plain(T, base)
    enc = T.encrypt_plain(base)
    assert not plain.exists()
    assert KEY not in enc.read_bytes() and b"someone" not in enc.read_bytes()
    s = T.open_session(base)
    assert s.dc_id == 2 and s.auth_key.key == KEY
    assert s.get_entity_rows_by_username("someone")[0] == 777


def test_saved_changes_stay_encrypted_and_survive_reopen(T, tmp_path):
    base, enc = encrypted(T, tmp_path)
    s = T.open_session(base)
    s._execute("insert into entities values (?, ?, ?, ?, ?, ?)", 888, 2, "another", None, "Another", 0)
    s.close()
    files = sorted(p.name for p in tmp_path.iterdir())
    # no plain .session, no journal, no temp file left; .bak = the previous encrypted file
    assert files == [".tg_signatures.session.dpapi", ".tg_signatures.session.dpapi.bak"]
    assert b"another" not in enc.read_bytes()
    assert T.unprotect((tmp_path / files[1]).read_bytes())  # the backup decrypts too
    again = T.open_session(base)
    assert again.get_entity_rows_by_username("another")[0] == 888 and again.auth_key.key == KEY


def test_open_refuses_plain_file_and_missing_login(T, tmp_path):
    base = tmp_path / ".tg_signatures"
    with pytest.raises(RuntimeError, match="no encrypted login"):
        T.open_session(base)  # a scheduled run must fail, not wait for a phone number
    make_plain(T, base)
    with pytest.raises(RuntimeError, match="plain login file"):
        T.open_session(base)


def test_encrypt_never_overwrites_existing_encrypted_login(T, tmp_path):
    base, enc = encrypted(T, tmp_path)
    before = enc.read_bytes()
    make_plain(T, base)
    with pytest.raises(RuntimeError, match="already exists"):
        T.encrypt_plain(base)
    assert enc.read_bytes() == before
    assert (tmp_path / ".tg_signatures.session").exists()  # plain kept: nothing lost


def test_encrypt_refuses_file_without_login(T, tmp_path):
    con = sqlite3.connect(tmp_path / "empty.session")
    con.execute("create table sessions (auth_key blob)")
    con.close()
    with pytest.raises(RuntimeError, match="holds no login"):
        T.encrypt_plain(tmp_path / "empty")
    assert (tmp_path / "empty.session").exists()


def test_save_without_changes_does_not_rewrite(T, tmp_path):
    base, enc = encrypted(T, tmp_path)
    before = enc.read_bytes()  # DPAPI output differs on every call: equal bytes = no write
    s = T.open_session(base)
    s.save()
    s.close()
    assert enc.read_bytes() == before


def test_failed_replace_keeps_old_file_and_no_temp(T, tmp_path, monkeypatch):
    base, enc = encrypted(T, tmp_path)
    before = enc.read_bytes()
    s = T.open_session(base)
    s._execute("insert into entities values (?, ?, ?, ?, ?, ?)", 999, 3, "x", None, "x", 0)

    def locked(*a):
        raise PermissionError("held by a scanner")
    monkeypatch.setattr(T.os, "replace", locked)
    monkeypatch.setattr(T, "REPLACE_PAUSE", 0)
    with pytest.raises(PermissionError):
        s.save()
    assert enc.read_bytes() == before
    assert not list(tmp_path.glob("*.tmp"))


def test_corrupt_file_raises_and_is_not_overwritten(T, tmp_path):
    base, enc = encrypted(T, tmp_path)
    broken = bytearray(enc.read_bytes())
    broken[-3] ^= 0xFF
    enc.write_bytes(bytes(broken))
    with pytest.raises(OSError):
        T.open_session(base)
    assert enc.read_bytes() == bytes(broken)


def test_clone_is_in_memory_and_leaves_login_alone(T, tmp_path):
    base, _ = encrypted(T, tmp_path)
    s = T.open_session(base)
    c = s.clone()
    assert not isinstance(c, T.EncryptedSession) and c.filename == ":memory:"
    c.set_dc(5, "1.2.3.4", 443)  # Telethon gives the CDN copy its own DC
    c.close()
    assert T.open_session(base).dc_id == 2


def test_delete_then_close_does_not_bring_login_back(T, tmp_path):
    base, enc = encrypted(T, tmp_path)
    s = T.open_session(base)
    assert s.delete()
    s.close()
    assert not enc.exists()


def test_allow_new_creates_encrypted_file(T, tmp_path):
    s = T.open_session(tmp_path / "fresh", allow_new=True)
    s.close()
    assert (tmp_path / "fresh.session.dpapi").exists() and not (tmp_path / "fresh.session").exists()


def test_sloppy_has_its_own_entropy(T):
    # the same DPAPI blob must not open in another project's module (tg-emoji uses its own string)
    assert b"sloppy" in T.ENTROPY


CLIENT_CALL = re.compile(r"TelegramClient\(\s*([^,]+),")


def test_every_client_uses_the_encrypted_login():
    # a bare SESSION_NAME path would make Telethon create a new plain, logged-out .tg_signatures.session
    bad, seen = [], 0
    for d in ("scripts", "tools", "builders", "patch"):
        for p in (ROOT / d).rglob("*.py"):
            text = p.read_text("utf-8", errors="replace")
            for m in CLIENT_CALL.finditer(text):
                seen += 1
                arg = m.group(1).strip()
                ok = arg.startswith("open_session(") or (arg == "session" and "session = open_session(" in text)
                if not ok:
                    bad.append(f"{p.relative_to(ROOT).as_posix()}: {arg}")
    assert seen, "no TelegramClient found: the check looks in the wrong place"
    assert bad == []
