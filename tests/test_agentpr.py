import base64
import json

import contradish.agentpr as A

CO_BASE = "* @acme/eng\n/src/payments/ @bob\n/docs/ @acme/docs\n"
CO_HEAD = CO_BASE + "/src/payments/ @copilot\n"     # the pull request tries to make the agent an owner


class FakeGitHub:
    def __init__(self, prs, teams=None):
        self.prs, self.teams, self.token, self.sent = prs, teams or {}, "x", []

    def get(self, path, **params):
        parts = path.strip("/").split("/")
        if parts[0] == "search":
            q = params["q"]
            return {"items": [{"number": n} for n, p in self.prs.items()
                              if p["merged"] and ("app/copilot-swe-agent" in q and p["author"] == "Copilot")]}
        repo = "/".join(parts[1:3])
        if parts[3] == "contents":
            text = CO_BASE if params.get("ref") == "base1" else CO_HEAD
            return {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()} \
                if "/".join(parts[4:]) == ".github/CODEOWNERS" else None
        if parts[3] == "pulls":
            p = self.prs.get(int(parts[4]))
            if not p:
                return None
            return {"html_url": f"https://github.com/{repo}/pull/{parts[4]}", "user": {"login": p["author"]},
                    "base": {"sha": "base1"}, "head": {"sha": "head2"}, "merged": p["merged"], "state": "closed" if p["merged"] else "open",
                    "merged_by": {"login": p["merged_by"]} if p.get("merged_by") else None}
        raise AssertionError(path)

    def pages(self, path, limit=3, **params):
        parts = path.strip("/").split("/")
        if parts[0] == "orgs":
            t = "@" + parts[1] + "/" + parts[3]
            if t not in self.teams:
                raise RuntimeError("403")
            return [{"login": m} for m in self.teams[t]]
        n = int(parts[4]) if parts[3] == "pulls" else int(parts[4])
        if path.endswith("/files"):
            return [{"filename": f} for f in self.prs[n]["files"]]
        if path.endswith("/reviews"):
            return [{"user": {"login": who}, "state": "APPROVED", "commit_id": c, "submitted_at": "2026-01-01T00:00:0%dZ" % i}
                    for i, (who, c) in enumerate(self.prs[n].get("reviews", []))]
        if path.endswith("/comments"):
            return self.prs[n].get("comments", [])
        raise AssertionError(path)


PRS = {
    1: dict(author="alice", merged=False, files=["src/payments/refund.py"]),
    2: dict(author="Copilot", merged=False, files=["src/payments/refund.py", ".github/CODEOWNERS"]),
    3: dict(author="Copilot", merged=False, files=["src/payments/refund.py"], reviews=[("bob", "head2")]),
    4: dict(author="Copilot", merged=False, files=["src/payments/refund.py"], reviews=[("bob", "head1")]),
    5: dict(author="Copilot", merged=True, merged_by="Copilot", files=["src/payments/refund.py"]),
    6: dict(author="Copilot", merged=True, merged_by="bob", files=["src/payments/refund.py"]),
    7: dict(author="Copilot", merged=True, merged_by="carol", files=["docs/a.md"]),
    8: dict(author="Copilot", merged=True, merged_by="dave", files=["docs/a.md"]),
    9: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py"]),
    10: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py"], reviews=[("bob", "head1")]),
}


def ev(n, teams=None):
    return A.evaluate(FakeGitHub(PRS, teams), "o/r", n)


def test_people_are_not_checked_agents_are():
    assert ev(1)["status"] == "skip"
    assert A.agent_of("Copilot") == "copilot" and A.agent_of("claude[bot]") == "claude"
    assert A.agent_of("my-bot[bot]", ("my-bot[bot]",)) == "my-bot[bot]"


def test_before_merge_an_owner_must_approve_the_final_commit():
    r = ev(2)
    assert r["status"] == "needs-owner" and "@bob" in r["owners"]   # its own CODEOWNERS edit gave it nothing
    assert ev(3)["status"] == "ok" and ev(3)["category"] == "approved by an owner"
    assert ev(4)["status"] == "needs-owner"                          # bob approved an earlier commit


def test_after_merge_only_merges_with_no_entitled_approver_are_flagged():
    assert (ev(5)["status"], ev(5)["category"]) == ("flagged", "no approval, merged by the agent itself")
    assert (ev(6)["status"], ev(6)["category"]) == ("ok", "no approval, merged by a listed owner")
    assert ev(7)["status"] == "unsettled"                            # team owner, membership unreadable
    assert ev(7, {"@acme/docs": ["carol"]})["category"] == "no approval, merged by a listed owner"
    assert ev(8, {"@acme/docs": ["carol"]})["status"] == "flagged"   # dave is not on the team
    assert ev(9)["status"] == "flagged"
    assert ev(10)["category"] == "approved by an owner"              # approved before a later push, then merged


def test_event_mode_reports_comments_once_and_fails_only_as_asked(tmp_path, monkeypatch):
    gh = FakeGitHub(PRS)
    monkeypatch.setattr(A, "_send", lambda g, m, p, b: gh.sent.append((m, p)))
    evp = tmp_path / "event.json"
    evp.write_text(json.dumps({"pull_request": {"number": 9}, "repository": {"full_name": "o/r"}}))
    summ = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(evp))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summ))
    assert A.main(["event"], gh) == 1
    assert "no approval from anyone entitled" in summ.read_text() and gh.sent == [("POST", "/repos/o/r/issues/9/comments")]
    PRS[9]["comments"] = [{"id": 77, "body": A.MARKER + " old"}]
    try:
        assert A.main(["event"], gh) == 1
        assert gh.sent[-1] == ("PATCH", "/repos/o/r/issues/comments/77")   # updated, not repeated
    finally:
        PRS[9].pop("comments")
    monkeypatch.setenv("INPUT_FAIL_ON", "never")
    assert A.main(["event"], gh) == 0
    evp.write_text(json.dumps({"pull_request": {"number": 2}, "repository": {"full_name": "o/r"}}))
    monkeypatch.setenv("INPUT_FAIL_ON", "flagged")
    assert A.main(["event"], gh) == 0                                 # needs an owner, but only flags fail
    monkeypatch.setenv("INPUT_FAIL_ON", "needs-owner")
    assert A.main(["event"], gh) == 1


def test_scan_lists_flagged_merges(capsys):
    assert A.main(["scan", "--repo", "o/r", "--since", "2026-01-01"], FakeGitHub(PRS)) == 1
    out = capsys.readouterr().out
    assert "flagged (no approval from anyone entitled to give it): 2" in out and "#5" in out and "#9" in out
    assert "unsettled (merger's team membership or automation cannot be read): 2" in out


def test_receipts_agree_with_agent_check(tmp_path):
    from contradish import proof as R
    want = {"flagged": "not allowed", "unsettled": "unsettled", "needs-owner": "needs permission"}
    for teams in (None, {"@acme/docs": ["@carol"], "@acme/eng": ["@erin"]}):
        for n in range(2, 11):
            r = ev(n, teams)
            path = A.write_receipt(r, str(tmp_path), "o/r")
            rc = json.load(open(path))
            assert R._checker().check(rc) == [], n
            assert rc["verdict"] == want.get(r["status"], "allowed"), (n, teams, r["status"], r["category"], rc["verdict"])
