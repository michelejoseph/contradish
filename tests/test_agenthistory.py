import json

from contradish import agenthistory as H


def _row(repo, n, merged_by, owners, approvers=(), owned=2, verdict="BLOCK"):
    return {"repo": repo, "number": n, "agent": "copilot", "author": "Copilot", "merged_at": "2026-05-01T00:00:00Z",
            "merged_by": merged_by, "owned_files": owned, "owners": list(owners), "team_owned": False,
            "approvals": len(approvers), "approvers": list(approvers), "verdict_any_commit": verdict,
            "codeowners": True}


ROWS = [_row("a/x", 1, "someone", ["@alice"]),                    # nobody entitled took part
        _row("a/x", 2, "alice", ["@alice"]),                      # merged by a listed owner: not flagged
        _row("b/y", 3, "alice", ["@alice"], ["alice"], verdict="ALLOW"),
        {"repo": "c/z", "number": 4, "agent": "copilot", "merged_at": None, "codeowners": False}]


def test_only_repos_where_nobody_entitled_took_part():
    assert H.flagged_repos(ROWS) == [("a/x", 1)]


def test_report_states_facts_and_links_each_pull_request():
    text = H.report("a/x", ROWS)
    assert "https://github.com/a/x/pull/1" in text and "https://github.com/a/x/pull/2" in text
    assert "In 1 of them, no listed owner approved" in text
    assert "They do not say anything went wrong" in text and "entry 26" in text


def test_nothing_to_report():
    assert "Nothing to report." in H.report("c/z", ROWS)


def test_all_writes_one_report_per_repo(tmp_path):
    rows = tmp_path / "rows.jsonl"
    rows.write_text("".join(json.dumps(r) + "\n" for r in ROWS))
    out = tmp_path / "out"
    assert H.main(["--all", "--out", str(out), "--rows", str(rows)]) == 0
    assert sorted(p.name for p in out.iterdir()) == ["INDEX.md", "a__x.md"]
