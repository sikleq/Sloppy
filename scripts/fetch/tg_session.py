"""Telegram login (Telethon session) kept encrypted on disk with Windows DPAPI.

The plain `~/.sloppy/.tg_signatures.session` let anyone who copied it (a stolen disk, a backup) use the owner's
account. Now the file on disk is `.tg_signatures.session.dpapi`: only this Windows user on this computer can decrypt
it. The database is opened in memory and written back encrypted on every save; no plain copy ever touches the disk.
Taken from the tg-emoji project (2026-12-21) with its own ENTROPY; fetch_signatures.py is the only Telegram client.

    from tg_session import open_session
    TelegramClient(open_session(SESSION_NAME), api_id, api_hash)

    python scripts/fetch/tg_session.py encrypt <base>   # one time: plain <base>.session -> .session.dpapi
    python scripts/fetch/tg_session.py check <base>     # decrypts in memory, shows the data centre and chats count

Does not protect against a program running as this same Windows user: it can decrypt the file just like the scripts.
Encrypting an old plain file does not erase copies of it (backups, shadow copies, free disk space): end that login
in Telegram -> Settings -> Devices and log in again with open_session(..., allow_new=True) for a fresh key.
"""
import ctypes
import ctypes.wintypes as W
import os
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

from telethon.sessions import SQLiteSession

ENC_SUFFIX = ".session.dpapi"
PLAIN_SUFFIX = ".session"
ENTROPY = b"sloppy signatures telegram session v1"  # extra key part: another program's DPAPI blob will not open as ours
CRYPTPROTECT_UI_FORBIDDEN = 0x1


class _Blob(ctypes.Structure):
    _fields_ = [("cbData", W.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _blob(data):
    buf = ctypes.create_string_buffer(data, len(data))
    return _Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf


_crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_P = ctypes.POINTER(_Blob)
for _fn, _descr in ((_crypt32.CryptProtectData, W.LPCWSTR), (_crypt32.CryptUnprotectData, ctypes.c_void_p)):
    _fn.argtypes = [_P, _descr, _P, ctypes.c_void_p, ctypes.c_void_p, W.DWORD, _P]
    _fn.restype = W.BOOL
_kernel32.LocalFree.argtypes = [ctypes.c_void_p]
_kernel32.LocalFree.restype = ctypes.c_void_p


def _call(fn, data, descr):
    src, _keep = _blob(data)
    ent, _keep2 = _blob(ENTROPY)
    out = _Blob()
    if not fn(ctypes.byref(src), descr, ctypes.byref(ent), None, None, CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(out)):
        raise OSError(ctypes.get_last_error(), f"{fn.__name__} failed")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        _kernel32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))


def protect(data: bytes) -> bytes:
    """Encrypt for this Windows user (DPAPI CryptProtectData)."""
    return _call(_crypt32.CryptProtectData, data, "tg session")


def unprotect(data: bytes) -> bytes:
    """Decrypt; fails for another user, another computer, a changed file or other entropy."""
    return _call(_crypt32.CryptUnprotectData, data, None)


REPLACE_TRIES, REPLACE_PAUSE = 5, 0.2  # an antivirus or backup scanner can hold the file for a moment


def write_atomic(path: Path, data: bytes):
    """Unique temp file + os.replace: two scripts saving at once never mix their bytes (a mixed DPAPI blob would
    lose the login for good); the previous good file is kept as <name>.bak (also encrypted)."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if path.exists():
            shutil.copyfile(path, path.with_name(path.name + ".bak"))
        for attempt in range(REPLACE_TRIES):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                if attempt == REPLACE_TRIES - 1:
                    raise
                time.sleep(REPLACE_PAUSE)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


class EncryptedSession(SQLiteSession):
    """SQLiteSession whose database lives in memory and on disk only encrypted."""

    def __init__(self, enc_path: Path):
        self._enc_path = Path(enc_path)
        self._saved_changes = None  # total_changes at the last write: nothing new -> no write
        super().__init__(None)  # ':memory:' name; _cursor below fills it from the encrypted file

    def _cursor(self):
        if self._conn is None:
            conn = sqlite3.connect(":memory:", check_same_thread=False)
            conn.execute("pragma temp_store = memory")  # no sqlite temp file can hold a piece of the login
            if self._enc_path.exists():
                conn.deserialize(unprotect(self._enc_path.read_bytes()))
                conn.execute("pragma temp_store = memory")  # deserialize replaces the database: set again
                self._saved_changes = conn.total_changes
            self._conn = conn
        return self._conn.cursor()

    def save(self):
        if self._conn is None:
            return
        self._conn.commit()
        if self._conn.total_changes == self._saved_changes and self._enc_path.exists():
            return
        write_atomic(self._enc_path, protect(self._conn.serialize()))
        self._saved_changes = self._conn.total_changes

    def close(self):
        if self._conn is not None:
            self.save()
            self._conn.close()
            self._conn = None

    def clone(self, to_instance=None):
        """Telethon clones the session for a CDN download: give it a plain in-memory one, never this file (its DC
        and key would overwrite the owner's login)."""
        cloned = to_instance or SQLiteSession(None)
        cloned.save_entities = self.save_entities
        return super(SQLiteSession, self).clone(cloned)

    def delete(self):
        if self._conn is not None:
            self._conn.close()
            self._conn = None  # a later close() must not write the deleted login back
        try:
            self._enc_path.unlink()
            return True
        except OSError:
            return False


def open_session(base, allow_new=False) -> EncryptedSession:
    """The encrypted session for `base` (path without extension, e.g. ~/.sloppy/.tg_signatures).
    Refuses when a plain .session lies there (run `tg_session.py encrypt` first) and, unless `allow_new`, when no
    encrypted file exists: Telethon would start a new login and ask for the phone, which hangs a scheduled task."""
    base = Path(base)
    enc, plain = base.with_name(base.name + ENC_SUFFIX), base.with_name(base.name + PLAIN_SUFFIX)
    if plain.exists():
        raise RuntimeError(f"plain login file {plain.name} found: run `python tg_session.py encrypt {base}` first")
    if not enc.exists() and not allow_new:
        raise RuntimeError(f"no encrypted login {enc.name}: log in again with open_session(..., allow_new=True)")
    return EncryptedSession(enc)


def encrypt_plain(base) -> Path:
    """Plain .session -> .session.dpapi; the plain file is removed only after the encrypted one decrypts to the
    same database."""
    base = Path(base)
    enc, plain = base.with_name(base.name + ENC_SUFFIX), base.with_name(base.name + PLAIN_SUFFIX)
    if not plain.exists():
        raise RuntimeError(f"no plain login file {plain}")
    if enc.exists():
        raise RuntimeError(f"{enc.name} already exists: not overwriting it")
    src = sqlite3.connect(plain.resolve().as_uri() + "?mode=ro", uri=True)  # `with` commits but does not close: the file stays locked
    try:
        data = src.serialize()
        rows = src.execute("select count(*) from sessions where auth_key is not null").fetchone()[0]
    finally:
        src.close()
    if not rows:
        raise RuntimeError(f"{plain.name} holds no login")
    write_atomic(enc, protect(data))
    if unprotect(enc.read_bytes()) != data:
        enc.unlink()
        raise RuntimeError("encrypted copy does not decrypt to the same data: plain file kept")
    plain.unlink()
    journal = plain.with_name(plain.name + "-journal")
    if journal.exists():
        journal.unlink()
    return enc


def _check(base):
    s = open_session(base)
    c = s._cursor()
    dc = c.execute("select dc_id from sessions where auth_key is not null").fetchall()
    chats = c.execute("select count(*) from entities").fetchone()[0]
    s._conn.close()
    return dc, chats


def main(argv):
    if len(argv) != 3 or argv[1] not in ("encrypt", "check"):
        print(__doc__)
        return 2
    if argv[1] == "encrypt":
        print("encrypted:", encrypt_plain(argv[2]))
    else:
        dc, chats = _check(argv[2])
        print(f"login present: {bool(dc)}, data centre {[d for d, in dc]}, cached chats {chats}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
