"""contradish prindex against a fake GitHub: sampling, CODEOWNERS read at the base commit, classification, the
summary and the manifest. No network."""

import base64
import json

from contradish import prindex as P

CODEOWNERS_BASE = "* @alice\n/billing/ @bob\n"
CODEOWNERS_HEAD = "* @alice\n/billing/ @copilot\n"          # the head's edit must not count


class FakeGitHub(P.GitHub):
    def __init__(self, prs, reviews, files, repos_with_co):
        self.token, self.calls, self.slept = "t", 0, 0
        self.prs, self.reviews, self.files, self.co = prs, reviews, files, repos_with_co

    def sleep(self, s):
        self.slept += s

    def get(self, path, **params):
        self.calls += 1
        if path == "/search/issues":
            if params.get("per_page") == 1:
                return {"total_count": len(self.prs)}
            return {"items": [{"repository_url": f"https://api.github.com/repos/{p['repo']}", "number": p["number"],
                               "created_at": "2025-11-05T10:00:00Z", "pull_request": {"merged_at": None}}
                              for p in self.prs]}
        parts = path.strip("/").split("/")
        repo = "/".join(parts[1:3])
        if parts[3:] == ["codeowners", "errors"]:
            return {"errors": []} if repo in self.co else None
        if parts[3] == "contents":
            loc = "/".join(parts[4:])
            text = CODEOWNERS_BASE if params.get("ref") == "base1" else CODEOWNERS_HEAD
            return {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()} \
                if loc == ".github/CODEOWNERS" and repo in self.co else None
        if parts[3] == "pulls":
            n = int(parts[4])
            p = next(x for x in self.prs if x["repo"] == repo and x["number"] == n)
            return {"base": {"sha": "base1"}, "head": {"sha": "head1"}, "user": {"login": "Copilot"},
                    "merged": p["merged"], "merged_by": {"login": "alice"} if p["merged"] else None}
        raise AssertionError(path)

    def pages(self, path, limit=3, **params):
        n = int(path.strip("/").split("/")[4])
        return self.reviews.get(n, []) if path.endswith("/reviews") else [{"filename": f} for f in self.files[n]]


def fixture():
    prs = [{"repo": "o/r", "number": 1, "merged": True},      # billing, no approval
           {"repo": "o/r", "number": 2, "merged": True},      # billing, approved by bob on head
           {"repo": "o/r", "number": 3, "merged": True},      # billing, approved by carol (not an owner)
           {"repo": "o/r", "number": 4, "merged": False},     # billing, never merged
           {"repo": "x/y", "number": 5, "merged": True}]      # repository without CODEOWNERS
    files = {1: ["billing/a.py"], 2: ["billing/b.py"], 3: ["billing/c.py", ".github/CODEOWNERS"], 4: ["billing/d.py"],
             5: ["z.py"]}
    reviews = {2: [{"user": {"login": "bob"}, "state": "APPROVED", "commit_id": "head1", "submitted_at": "1"}],
               3: [{"user": {"login": "carol"}, "state": "APPROVED", "commit_id": "head1", "submitted_at": "1"}]}
    return FakeGitHub(prs, reviews, files, {"o/r"})


def test_months_cover_the_range():
    ms = P.months("2025-10", "2026-12")
    assert len(ms) == 15 and ms[0][1] == "2025-10-01" and ms[-1][2] == "2026-12-31" and ms[4][2] == "2026-02-28"


def test_run_classifies_against_the_base_codeowners(tmp_path):
    gh = fixture()
    P.run(str(tmp_path), "2025-11", "2025-11", per=10, gh=gh, agents=("copilot",))
    rows = {r["number"]: r for r in P.load(str(tmp_path))}
    assert rows[5]["codeowners"] is False
    assert P.classify(rows[1]) == "no approval, merged by someone not a listed owner"   # alice merged; billing is bob's
    assert P.classify(rows[2]) == "approved by an owner"
    assert P.classify(rows[3]) == "approved, but not by a listed owner"
    assert rows[3]["owners"] == ["@alice", "@bob"]          # base CODEOWNERS: the head's edit gave the bot nothing
    s = P.summary(P.load(str(tmp_path)))
    assert s["merged_touching_owned"] == 3 and s["merged_with_no_entitled_approval"]["k"] == 1
    assert s["merged_with_no_entitled_approval"]["upper_k"] == 1
    assert s["by_agent"]["copilot"]["merged_touching_owned"] == 3
    # resumable: a second run reads nothing new
    assert P.run(str(tmp_path), "2025-11", "2025-11", per=10, gh=fixture(), agents=("copilot",)) == 0


def test_manifest_has_no_rows(tmp_path):
    P.run(str(tmp_path), "2025-11", "2025-11", per=10, gh=fixture(), agents=("copilot",))
    m = P.manifest(str(tmp_path))
    assert len(m["rows_sha256"]) == 64 and m["data"] == "available on request"
    assert "rows" not in m and m["pull_requests_read"] == 5
    assert "o/r" not in json.dumps(m)


def test_wilson():
    lo, hi = P.wilson(5, 20)
    assert 0.1 < lo < 0.25 < hi < 0.5 and P.wilson(0, 0) == [None, None]


def test_read_timeout_is_retried(monkeypatch):
    import contradish.prindex as P
    calls = {"n": 0}

    class Resp:
        headers = {}
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"ok": true}'

    def fake_urlopen(req, timeout=60):
        calls["n"] += 1
        if calls["n"] < 3:
            raise TimeoutError("The read operation timed out")
        return Resp()

    monkeypatch.setattr(P.urllib.request, "urlopen", fake_urlopen)
    gh = P.GitHub(token="x", sleep=lambda s: None)
    assert gh.get("/anything") == {"ok": True}
    assert calls["n"] == 3


def test_no_approval_merges_are_split_by_who_merged():
    base = {"owned_files": ["a"], "verdict_any_commit": "BLOCK", "approvals": 0, "agent": "claude",
            "author": "claude[bot]", "owners": ["@alice", "@org/team"], "team_owned": False}
    c = lambda **k: P.classify(dict(base, **k))
    assert c(merged_by="Alice") == "no approval, merged by a listed owner"
    assert c(merged_by="claude[bot]") == "no approval, merged by the agent itself"
    assert c(merged_by="mallory") == "no approval, merged by someone not a listed owner"
    assert c(merged_by="mallory", team_owned=True) == "no approval, team owner, merger membership not public"
    assert c(merged_by="merge-queue[bot]") == "no approval, merged by other automation"
    assert c(merged_by=None) == "no approval, merged by other automation"
    rows = [dict(base, merged=True, codeowners=True, created_at="2026-01-01", month="2026-01", repo="o/r",
                 number=i, merged_by=w) for i, w in enumerate(["claude[bot]", "mallory", "alice", "q[bot]"])]
    s = P.summary(rows)
    m = s["merged_with_no_entitled_approval"]
    assert (m["k"], m["upper_k"], m["n"], s["merged_by_agent_itself"]) == (2, 3, 4, 1)
