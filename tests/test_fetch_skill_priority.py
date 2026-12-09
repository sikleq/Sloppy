"""The OpenDota top-up of the skill priority survives a transient error (2026-12-01: one HTTP 400
failed the whole monthly weights refresh) and still fails loudly when OpenDota never answers."""
import io
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import fetch_skill_priority as fsp  # noqa: E402


def _opener(failures):
    calls = {"n": 0}

    def opener(req, timeout):
        calls["n"] += 1
        if calls["n"] <= failures:
            raise OSError("HTTP Error 400: Bad Request")
        return io.StringIO(json.dumps({"rows": [{"hero_id": 1, "ability": 5003, "n": 7}]}))
    return opener, calls


def test_retries_after_a_transient_error():
    opener, calls = _opener(failures=2)
    pauses = []
    rows = fsp.fetch_opendota_rows(365, opener=opener, sleep=pauses.append)
    assert rows == [{"hero_id": 1, "ability": 5003, "n": 7}]
    assert calls["n"] == 3
    assert pauses == [fsp.OPENDOTA_BACKOFF_S, 2 * fsp.OPENDOTA_BACKOFF_S]


def test_raises_when_every_try_fails():
    opener, calls = _opener(failures=99)
    with pytest.raises(OSError):
        fsp.fetch_opendota_rows(365, opener=opener, sleep=lambda s: None)
    assert calls["n"] == fsp.OPENDOTA_TRIES
