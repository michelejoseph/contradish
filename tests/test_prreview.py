import hashlib
import os

from contradish import prreview as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROZEN = "9c948d31be562e7cc66e4a4e59e219360bfc71c59feefb7f8084db18dcecbd11"   # docs/PREREGISTRATION_prreview.md


def _row(repo, agent, merged_by, author, approvals=0, verdict="BLOCK", n=1):
    return {"repo": repo, "number": n, "month": "2026-05", "agent": agent, "author": author, "merged": True,
            "merged_by": merged_by, "codeowners": True, "owned_files": 1, "owners": ["@alice"], "team_owned": False,
            "approvals": approvals, "approvers": ["@alice"] if approvals else [], "verdict_any_commit": verdict}


def test_accepted_without_review_is_an_owner_merging_with_no_approval():
    assert V.accepted_without_review(_row("o/a", "copilot", "alice", "Copilot"))
    assert not V.accepted_without_review(_row("o/a", "copilot", "alice", "Copilot", approvals=1, verdict="ALLOW"))
    assert not V.accepted_without_review(_row("o/a", "copilot", "zed", "Copilot"))


def test_comparison_and_verdict():
    agents = [_row("o/a", "copilot", "alice", "Copilot", n=i) for i in range(3)] + \
             [_row("o/a", "copilot", "alice", "Copilot", approvals=1, verdict="ALLOW", n=9)]
    people = [_row("o/a", None, "alice", "dana", approvals=1, verdict="ALLOW", n=10 + i) for i in range(4)]
    rep = V.report(agents, people)
    assert rep["primary"]["difference"] == 0.75 and rep["primary"]["repositories"] == 1
    assert V.verdict({"ci95": [0.1, 0.4]}).startswith("H1 supported")
    assert V.verdict({"ci95": [-0.4, -0.1]}).startswith("H1 contradicted")
    assert V.verdict({"ci95": [-0.1, 0.2]}) == "inconclusive"


def test_fresh_sample_skips_repositories_the_index_read():
    class G:
        calls = 0
        def get(self, path, **q):
            items = [{"number": i, "created_at": "2026-05-01", "pull_request": {"merged_at": None},
                      "repository_url": f"https://api.github.com/repos/o/r{i % 4}"} for i in range(20)]
            return {"total_count": 20, "items": items}
        def sleep(self, s):
            pass
    got = V.sample_fresh(G(), "copilot", ("2026-05", "2026-05-01", "2026-05-31"), 10, exclude={"o/r0", "o/r1"})
    assert got and all(r["repo"] in ("o/r2", "o/r3") for r in got)
    assert got == V.sample_fresh(G(), "copilot", ("2026-05", "2026-05-01", "2026-05-31"), 10, exclude={"o/r0", "o/r1"})


def test_instrument_is_frozen():
    if FROZEN:
        with open(os.path.join(ROOT, "contradish", "prreview.py"), "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == FROZEN
