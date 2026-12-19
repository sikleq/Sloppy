"""Where the GitHub token goes (test audit 2026-12-19: where it comes FROM was tested, not where it is sent).
SLOPPY_GITHUB_TOKEN can write to the site's repo: it travels to api.github.com and to this repo's paths only.
fetch_stats reads public raw files without it."""
import base64
import importlib.util
import os
from urllib.parse import urlparse

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _module(rel):
    path = os.path.join(_ROOT, *rel.split("/"))
    spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Resp:
    def __init__(self, status, data=None, content=b""):
        self.status_code, self._data, self.content, self.headers, self.text = status, data or {}, content, {}, ""

    def json(self):
        return self._data


class _Session:
    """requests.Session as far as the scripts use it: session headers merged with the call's, None drops one."""
    def __init__(self, answer):
        self.headers, self.sent, self.answer = {"Authorization": "Bearer SECRET"}, [], answer

    def _go(self, method, url, headers=None, **kw):
        merged = {**self.headers, **(headers or {})}
        self.sent.append((method, url, merged.get("Authorization")))
        return self.answer(method, url)

    def get(self, url, **kw):
        return self._go("GET", url, **kw)

    def post(self, url, **kw):
        return self._go("POST", url, **kw)

    def patch(self, url, **kw):
        return self._go("PATCH", url, **kw)


def _github_answer(method, url):
    if "/contents/" in url:
        return _Resp(200, {"encoding": "none", "content": "", "sha": "b1"})          # a big file: read by blob
    if "/git/blobs/" in url:
        return _Resp(200, {"content": base64.b64encode(b"old").decode()})
    if url.endswith("/git/ref/heads/main"):
        return _Resp(200, {"object": {"sha": "h1"}})
    if "/git/commits/" in url:
        return _Resp(200, {"tree": {"sha": "t0"}})
    if url.endswith("/git/trees"):
        return _Resp(201, {"sha": "t1"})
    return _Resp(201, {"sha": "x1", "html_url": "https://github.com/sikleq/Sloppy/commit/x1"})


def test_the_upload_sends_the_token_to_this_repos_api_only():
    ep = _module("scripts/fetch/extract_patchnotes.py")
    s = _Session(_github_answer)
    api = f"https://api.github.com/repos/{ep.GITHUB_OWNER}/{ep.GITHUB_REPO}"
    plan = ep.plan_file(s, api + "/contents", "data/stats/7.42/items.txt", b"new", "items.txt")
    ep.commit_batch(s, ep.GITHUB_OWNER, ep.GITHUB_REPO, [plan], "sync")
    assert len(s.sent) >= 7
    for method, url, auth in s.sent:
        u = urlparse(url)
        assert (u.scheme, u.netloc) == ("https", "api.github.com") and u.path.startswith("/repos/sikleq/Sloppy/"), url


def test_raw_game_files_are_fetched_without_the_token():
    fs = _module("tools/fetch_stats.py")
    s = _Session(lambda m, url: _Resp(200, content=b"kv"))
    assert fs.download_raw(s, "abc", "game/dota/scripts/npc/items.txt") == b"kv"
    (method, url, auth), = s.sent
    assert urlparse(url).netloc == "raw.githubusercontent.com" and auth is None
