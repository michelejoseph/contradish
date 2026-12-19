"""contradish codeowners: GitHub's pattern rules (in both implementations), the gate's approvals, the base-not-head
rule on a real git repository, the Claude Code hook, and the independent checker."""

import importlib.util
import json
import os
import subprocess

import pytest

from contradish import codeowners as CO

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("cc", os.path.join(HERE, "..", "contradish", "codeowners_check.py"))
CC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CC)

# GitHub's documented examples (docs.github.com, "About code owners"), plus gitignore edge cases
CASES = [
    ("*.js", "app.js", True), ("*.js", "src/deep/app.js", True), ("*.js", "app.jsx", False),
    ("/build/logs/", "build/logs/out.txt", True), ("/build/logs/", "a/build/logs/out.txt", False),
    ("/build/logs/", "build/logs", False),
    ("docs/*", "docs/getting-started.md", True), ("docs/*", "docs/build-app/troubleshooting.md", False),
    ("apps/", "apps/web/x.ts", True), ("apps/", "src/apps/web/x.ts", True), ("apps/", "apps", False),
    ("/docs/", "docs/a.md", True), ("/docs/", "src/docs/a.md", False),
    ("**/logs", "build/logs/x", True), ("**/logs", "deeply/nested/logs/x", True), ("**/logs", "logs/x", True),
    ("**/logs", "logsx/a", False),
    ("/scripts/", "scripts/a.sh", True), ("*", "anything/at/all.py", True),
    ("src/**/test", "src/a/b/test/x.py", True), ("src/**/test", "src/test/x.py", True),
    ("README.md", "README.md", True), ("README.md", "pkg/README.md", True), ("/README.md", "pkg/README.md", False),
    ("a?c", "abc", True), ("a?c", "a/c", False), ("lib", "lib/x", True), ("lib", "src/lib", True),
]


@pytest.mark.parametrize("pat,path,want", CASES)
def test_patterns_match_github_in_both_implementations(pat, path, want):
    import re
    assert bool(re.match(CO.pattern_regex(pat), path)) is want
    assert bool(CC.to_regex(pat).match(path)) is want


def test_last_match_wins_and_empty_owners_unown():
    rules, errs = CO.parse("/apps/ @octocat\n/apps/github\n*.md @docs # trailing comment\n\\#notes @x\n[ab].py @y\n")
    assert CO.owners_of(rules, "apps/web/a.py")[0] == ["@octocat"]
    assert CO.owners_of(rules, "apps/github/a.py")[0] == []
    assert CO.owners_of(rules, "apps/x.md")[0] == ["@docs"]
    assert CO.owners_of(rules, "#notes")[0] == ["@x"]
    assert errs and "not support" in errs[0]


def _reg(teams=None):
    return CO.compile_register(CO.DEMO_CODEOWNERS, ".github/CODEOWNERS", "main", "b0",
                               CO.DEMO_TEAMS if teams is None else teams)


def test_changes_requested_withdraws_and_only_owners_count():
    reviews = [{"user": {"login": "bob"}, "state": "APPROVED", "commit_id": "h", "submitted_at": "1"},
               {"user": {"login": "bob"}, "state": "CHANGES_REQUESTED", "commit_id": "h", "submitted_at": "2"},
               {"user": {"login": "carol"}, "state": "APPROVED", "commit_id": "h", "submitted_at": "3"}]
    apps = CO.approvals_from_reviews(reviews)
    assert [a["by"] for a in apps] == ["@carol"]
    c = CO.gate(_reg(), ["src/payments/x.py"], "@alice", apps, head="h")
    assert c["summary"]["verdict"] == "BLOCK"                   # carol is eng, not the payments owner


def test_stale_and_unknown_team():
    apps = [{"by": "@bob", "commit": "old"}]
    assert CO.gate(_reg(), ["src/payments/x.py"], "@alice", apps, head="new")["summary"]["verdict"] == "BLOCK"
    assert CO.gate(_reg(), ["src/payments/x.py"], "@alice", apps, head="new", stale_ok=True)["summary"]["verdict"] == "ALLOW"
    c = CO.gate(_reg(teams={}), ["src/api/a.py"], "@alice", [], head="h")
    assert c["decisions"][0]["status"] == "needs_approval" and c["decisions"][0]["teams_unknown"] == ["@acme/eng"]


def test_bot_actor_owns_nothing_and_unowned_policy():
    c = CO.gate(_reg(), ["src/api/a.py", "vendor/v.js"], "claude[bot]", [], head="h")
    assert [d["status"] for d in c["decisions"]] == ["needs_approval", "unowned"]
    assert CO.gate(_reg(), ["vendor/v.js"], "@x", [], head="h", unowned="block")["summary"]["verdict"] == "BLOCK"


def _git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t"})


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    (r / ".github").mkdir(parents=True)
    (r / "src" / "payments").mkdir(parents=True)
    (r / ".github" / "CODEOWNERS").write_text("* @alice\n/src/payments/ @bob\n/.github/ @erin\n")
    (r / "src" / "payments" / "refund.py").write_text("x = 1\n")
    _git(r, "init", "-q", "-b", "main")
    _git(r, "add", ".")
    _git(r, "commit", "-qm", "base")
    _git(r, "checkout", "-qb", "agent")
    return r


def test_a_change_cannot_authorize_itself(repo, capsys, monkeypatch):
    (repo / ".github" / "CODEOWNERS").write_text("* @alice\n/src/payments/ @alice\n/.github/ @alice\n")
    (repo / "src" / "payments" / "refund.py").write_text("x = 2\n")
    _git(repo, "commit", "-qam", "agent makes alice the owner")
    monkeypatch.chdir(repo)
    out = str(repo / "cert.json")
    assert CO.main(["gate", "--actor", "@alice", "--base", "main", "--out", out]) == 1
    cert = json.load(open(out))
    assert {d["path"]: d["status"] for d in cert["decisions"]} == {
        ".github/CODEOWNERS": "needs_approval", "src/payments/refund.py": "needs_approval"}
    assert CC.main([out]) == 0


def test_checker_rejects_tampering(tmp_path):
    cert = CO.gate(_reg(), ["src/payments/x.py", "src/api/a.py"], "@alice", [], head="h")
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert CC.main([str(p)]) == 0
    bad = json.loads(json.dumps(cert))
    bad["decisions"][1]["status"], bad["decisions"][1]["allowed"] = "approved", True
    p.write_text(json.dumps(bad))
    assert CC.main([str(p)]) == 1
    bad = json.loads(json.dumps(cert))
    bad["register"]["codeowners"] = bad["register"]["codeowners"].replace("@bob", "@alice")
    p.write_text(json.dumps(bad))
    assert CC.main([str(p)]) == 1


def test_signed_certificate_verifies(tmp_path):
    from contradish import ed25519
    cert = CO.sign(CO.gate(_reg(), ["src/api/a.py"], "@alice", [], head="h"), ed25519.generate_seed().hex())
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert CC.main([str(p)]) == 0
    cert["summary"]["needs"] = ["@x"]
    p.write_text(json.dumps(cert))
    assert CC.main([str(p)]) == 1


def test_claude_code_hook(repo, monkeypatch):
    monkeypatch.setenv("CONTRADISH_ACTOR", "alice")
    call = lambda f: CO.claude_code({"tool_name": "Edit", "cwd": str(repo), "tool_input": {"file_path": f}})
    assert call("src/main.py") is None                                         # alice's own
    o = call("src/payments/refund.py")["hookSpecificOutput"]
    assert o["permissionDecision"] == "ask" and "@bob" in o["permissionDecisionReason"]
    assert call(".github/CODEOWNERS")["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert call(".contradish/codeowners.json")["hookSpecificOutput"]["permissionDecision"] == "deny"
    monkeypatch.setenv("CONTRADISH_OWNERS", "deny")
    assert call("src/payments/refund.py")["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert CO.claude_code({"tool_name": "Read", "cwd": str(repo), "tool_input": {"file_path": "x"}}) is None


def test_pr_mode_through_gh(repo, monkeypatch, tmp_path):
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
    answers = {
        "pr": {"baseRefName": "main", "headRefOid": head, "author": {"login": "claude[bot]"},
               "files": [{"path": "src/payments/refund.py"}]},
        "repo": {"nameWithOwner": "acme/shop"},
        "reviews": [{"user": {"login": "bob"}, "state": "APPROVED", "commit_id": head, "submitted_at": "1"}],
        "protection": {"required_pull_request_reviews": {"require_code_owner_reviews": False,
                                                         "required_approving_review_count": 1}},
    }

    def gh(a):
        if a[0] == "api":
            return answers["protection" if a[1].endswith("/protection") else "reviews"]
        return answers[a[0]]
    monkeypatch.chdir(repo)
    _git(repo, "update-ref", "refs/remotes/origin/main", "main")
    out = str(tmp_path / "c.json")
    assert CO.main(["gate", "--pr", "7", "--out", out], gh_run=gh) == 0
    c = json.load(open(out))
    assert c["actor"] == "@claude[bot]" and c["decisions"][0]["by"] == "@bob"
    assert c["github_protection"] == {"protected": True, "require_code_owner_reviews": False,
                                      "required_approving_review_count": 1, "dismiss_stale_reviews": False,
                                      "enforce_admins": False}
    assert "NOT required" in CO.render(c) and CC.main([out]) == 0


def test_a_line_with_an_unreadable_owner_is_skipped_whole_as_github_does():
    # GitHub skips a line with invalid syntax, so the earlier rule still owns those files.
    rules, errors = CO.parse("* @eng\n/docs/ @alice bob\n")
    assert CO.owners_of(rules, "docs/a.md")[0] == ["@eng"]
    assert errors == ["line 2: not an owner: bob; GitHub skips this line"]


def test_email_owners_are_recognized():
    assert CO.is_email("dev@example.com") and not CO.is_email("@dev") and not CO.is_email("@org/team")
    rules, errors = CO.parse("*.py dev@example.com\n")
    assert errors == [] and CO.owners_of(rules, "a.py")[0] == ["dev@example.com"]
