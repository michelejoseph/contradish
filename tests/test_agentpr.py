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


class FakeAIReview(FakeGitHub):
    """Reviews may come from an AI reviewer bot."""
    def pages(self, path, limit=3, **params):
        if path.endswith("/reviews"):
            n = int(path.strip("/").split("/")[4])
            return [{"user": {"login": who}, "state": "APPROVED", "commit_id": c, "submitted_at": "2026-09-0%dT00:00:00Z" % (i + 1)}
                    for i, (who, c) in enumerate(self.prs[n].get("reviews", []))]
        return super().pages(path, limit, **params)


def test_an_ai_reviewers_approval_is_not_an_owners():
    prs = {11: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py"],
                    reviews=[("copilot-pull-request-reviewer[bot]", "head2")])}
    r = A.evaluate(FakeAIReview(prs), "o/r", 11)
    assert r["status"] == "flagged" and r["ai_approvers"] == ["@copilot-pull-request-reviewer[bot]"]
    assert r["approvals"] == 0 and "set aside" in A.report(r)


class FakeNoCatchAll(FakeGitHub):
    """CODEOWNERS that owns payments only: AGENTS.md and workflows have no owner."""
    def get(self, path, **params):
        parts = path.strip("/").split("/")
        if len(parts) > 3 and parts[3] == "contents":
            text = "/src/payments/ @bob\n"
            return {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()} \
                if "/".join(parts[4:]) == ".github/CODEOWNERS" else None
        return super().get(path, **params)


def test_an_agent_changing_unowned_rules_is_unguarded():
    prs = {12: dict(author="Copilot", merged=False, files=["AGENTS.md", ".github/workflows/ci.yml", "README.md"])}
    r = A.evaluate(FakeNoCatchAll(prs), "o/r", 12)
    assert r["status"] == "unguarded"
    assert r["unowned_rules_files"] == [".github/workflows/ci.yml", "AGENTS.md"]
    text = A.report(r)
    assert "/AGENTS.md @your-team" in text and "rewrite its own rules" in text


def test_owned_rules_are_left_to_the_owners_check():
    prs = {13: dict(author="Copilot", merged=False, files=["AGENTS.md"])}
    r = A.evaluate(FakeGitHub(prs), "o/r", 13)          # '* @acme/eng' owns AGENTS.md
    assert r["unowned_rules_files"] == [] and r["status"] == "needs-owner"


class FakeNoCodeowners(FakeGitHub):
    def get(self, path, **params):
        parts = path.strip("/").split("/")
        if len(parts) > 3 and parts[3] == "contents":
            return None
        return super().get(path, **params)


def test_no_codeowners_but_agent_rewrote_its_rules():
    prs = {14: dict(author="Copilot", merged=True, merged_by="Copilot", files=["CLAUDE.md", ".claude/skills/x/SKILL.md"])}
    r = A.evaluate(FakeNoCodeowners(prs), "o/r", 14)
    assert r["status"] == "unguarded" and r["unowned_rules_files"] == [".claude/skills/x/SKILL.md", "CLAUDE.md"]
    prs[15] = dict(author="Copilot", merged=True, merged_by="Copilot", files=["src/a.py"])
    assert A.evaluate(FakeNoCodeowners(prs), "o/r", 15)["status"] == "skip"


def test_receipts_record_ai_approvals_without_counting_them(tmp_path):
    from contradish import proof as R
    prs = {11: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py"],
                    reviews=[("copilot-pull-request-reviewer[bot]", "head2")])}
    r = A.evaluate(FakeAIReview(prs), "o/r", 11)
    rc = json.load(open(A.write_receipt(r, str(tmp_path), "o/r")))
    assert rc["verdict"] == "not allowed" and rc["permission"] == []
    assert rc["ai_approvals"][0]["by"] == "@copilot-pull-request-reviewer[bot]"
    assert R._checker().check(rc) == []


def test_an_owner_merging_without_review_is_accepted_without_review():
    r = ev(6)                                          # merged by bob, the listed owner, with no approval
    assert r["status"] == "ok" and r["accepted_without_review"]
    assert "Accepted without review" in A.report(r)
    assert not ev(9)["accepted_without_review"]        # merged by a non-owner: flagged instead


class FakeAllAuthors(FakeGitHub):
    def get(self, path, **params):
        if path.strip("/").startswith("search"):
            return {"items": [{"number": n} for n, p in self.prs.items() if p["merged"]]}
        return super().get(path, **params)


def test_scan_every_author_sets_agents_beside_people():
    prs = {5: PRS[5], 6: PRS[6], 9: PRS[9],
           20: dict(author="dana", merged=True, merged_by="bob", files=["src/payments/refund.py"], reviews=[("bob", "head2")]),
           21: dict(author="dana", merged=True, merged_by="dana", files=["src/payments/refund.py"])}
    rows = A.scan(FakeAllAuthors(prs), "o/r", "2026-01-01", all_authors=True)
    assert len(rows) == 5
    text = A.render_people_and_agents(rows, "o/r", "2026-01-01")
    assert "3 by coding agents, 2 by people" in text
    assert "accepted without review     1/3" in text and "no entitled approval        2/3" in text
    assert "approved by an owner        1/2" in text


def test_only_agents_merging_is_called_out():
    prs = {5: PRS[5], 9: PRS[9]}
    rows = A.scan(FakeAllAuthors(prs), "o/r", "2026-01-01", all_authors=True)
    assert "Only agents merged" in A.render_people_and_agents(rows, "o/r", "2026-01-01")


def test_receipt_note_links_the_receipt_in_the_fragment(tmp_path):
    import urllib.parse
    rc = {"schema": "contradish.receipt/1", "verdict": "allowed", "note": "a (b) & c #d"}
    path = tmp_path / "contradish-receipt-7.json"
    path.write_text(json.dumps(rc, indent=2))
    env = {"GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "99"}
    note = A.receipt_note(str(path), env)
    link = note.split("](", 1)[1].split(")", 1)[0]
    assert link.startswith(A.VERIFY_PAGE + "#")
    assert json.loads(urllib.parse.unquote(link.split("#", 1)[1])) == rc
    assert "(" not in link and ")" not in link               # a markdown link survives any receipt text
    assert "https://github.com/o/r/actions/runs/99" in note and "contradish proof verify contradish-receipt-7.json" in note


def test_receipt_note_without_link_when_too_long(tmp_path, monkeypatch):
    path = tmp_path / "r.json"
    path.write_text(json.dumps({"schema": "contradish.receipt/1", "pad": "x" * 200}))
    monkeypatch.setattr(A, "MAX_LINK", 50)
    note = A.receipt_note(str(path), {})
    assert "#" not in note and A.VERIFY_PAGE in note and "in this run's artifacts" in note


def test_badge_snippet():
    env = {"GITHUB_REPOSITORY": "o/r", "GITHUB_WORKFLOW_REF": "o/r/.github/workflows/agent-check.yml@refs/pull/7/merge"}
    s = A.badge_snippet(env)
    assert "img.shields.io/github/actions/workflow/status/o/r/agent-check.yml" in s
    assert "(https://github.com/o/r/actions/workflows/agent-check.yml)" in s
    assert A.badge_snippet({}) == "" and A.badge_snippet({"GITHUB_REPOSITORY": "o/r"}) == ""


def test_event_comment_carries_a_working_verify_link_and_the_summary_a_badge(tmp_path, monkeypatch):
    import urllib.parse
    from contradish import proof as R
    gh = FakeGitHub(PRS)
    bodies = []
    monkeypatch.setattr(A, "_send", lambda g, m, p, b: bodies.append(b["body"]))
    evp = tmp_path / "event.json"
    evp.write_text(json.dumps({"pull_request": {"number": 9}, "repository": {"full_name": "o/r"}}))
    summ = tmp_path / "summary.md"
    for k, v in {"GITHUB_EVENT_PATH": str(evp), "GITHUB_STEP_SUMMARY": str(summ), "INPUT_FAIL_ON": "never",
                 "CONTRADISH_RECEIPT_DIR": str(tmp_path / "rc"), "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "5",
                 "GITHUB_WORKFLOW_REF": "o/r/.github/workflows/agent-check.yml@refs/pull/9/merge"}.items():
        monkeypatch.setenv(k, v)
    assert A.main(["event"], gh) == 0
    body = bodies[-1]
    link = body.split("**[check it in your browser](", 1)[1].split(")", 1)[0]
    rc = json.loads(urllib.parse.unquote(link.split("#", 1)[1]))
    assert R._checker().check(rc) == [] and rc["verdict"] == "not allowed"       # the linked receipt verifies as is
    assert rc == json.load(open(tmp_path / "rc" / "contradish-receipt-9.json"))
    assert "github.com/o/r/actions/runs/5" in body
    text = summ.read_text()
    assert "img.shields.io/github/actions/workflow/status/o/r/agent-check.yml" in text
    assert "img.shields.io" not in body                                           # the badge offer stays out of the PR


NONOWNER = dict(PRS)
NONOWNER[11] = dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py"],
                    reviews=[("carol", "head2")])
NONOWNER[12] = dict(author="Copilot", merged=True, merged_by="bob", files=["src/payments/refund.py"],
                    reviews=[("carol", "head2")])
ev_n = lambda n: A.evaluate(FakeGitHub(NONOWNER), "o/r", n)


def test_an_approval_by_someone_not_entitled_does_not_make_a_merge_ok():
    # It used to report "No problem found" while the receipt it linked to said "not allowed".
    assert (ev_n(11)["status"], ev_n(11)["category"]) == ("flagged", "approved, but not by a listed owner")
    assert (ev_n(12)["status"], ev_n(12)["category"]) == ("ok", "approved by someone else, merged by a listed owner")


CO_EMAIL = "* @acme/eng\n/src/payments/ dev@example.com\n/src/billing/ @bob\n/src/shared/ @bob dev@example.com\n"


class FakeEmailOwner(FakeGitHub):
    def get(self, path, **params):
        if "/contents/" in path:
            return {"encoding": "base64", "content": base64.b64encode(CO_EMAIL.encode()).decode()} \
                if path.endswith("/.github/CODEOWNERS") else None
        return super().get(path, **params)


EMAIL_PRS = {
    1: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py"]),
    2: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/shared/x.py"]),
    3: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/payments/refund.py", "src/billing/b.py"]),
    4: dict(author="Copilot", merged=False, files=["src/payments/refund.py"]),
    5: dict(author="Copilot", merged=True, merged_by="mallory", files=["src/shared/x.py"], reviews=[("bob", "head2")]),
}


def test_an_owner_named_by_email_is_unsettled_never_flagged(tmp_path):
    ev_ = lambda n: A.evaluate(FakeEmailOwner(EMAIL_PRS), "o/r", n)
    for n in (1, 2, 4):           # only an email-named owner could have permitted it: public data cannot say
        r = ev_(n)
        assert (r["status"], r["category"]) == ("unsettled", A.EMAIL_OWNER), n
        assert A.write_receipt(r, str(tmp_path), "o/r") is None       # receipt/1 cannot express it, so none
        assert "named by email address" in A.report(r)
    r = ev_(3)                    # billing is @bob's alone and he took no part: definitely not allowed
    assert r["status"] == "flagged"
    assert json.load(open(A.write_receipt(r, str(tmp_path), "o/r")))["verdict"] == "not allowed"
    assert ev_(5)["status"] == "ok"    # @bob, an owner beside the email, approved


def test_receipts_agree_with_agent_check_including_non_owner_approvals(tmp_path):
    from contradish import proof as R
    want = {"flagged": "not allowed", "unsettled": "unsettled", "needs-owner": "needs permission"}
    for n in (11, 12):
        r = ev_n(n)
        rc = json.load(open(A.write_receipt(r, str(tmp_path), "o/r")))
        assert R._checker().check(rc) == [] and rc["verdict"] == want.get(r["status"], "allowed"), n
