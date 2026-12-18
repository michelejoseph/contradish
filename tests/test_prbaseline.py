import hashlib
import json
import os

from contradish import prbaseline as B
from contradish import prindex as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROZEN = "7f63d543cfb3a063a365430241bc5d4525c5c5ab155667b67b83deed259cd5ac"   # docs/PREREGISTRATION_prbaseline.md


def _row(repo, group, merged_by, author, owners=("@alice",), approvals=0, verdict="BLOCK", n=1):
    return {"repo": repo, "number": n, "month": "2026-05", "agent": "copilot" if group == "agents" else None,
            "author": author, "merged": True, "merged_by": merged_by, "codeowners": True, "owned_files": 2,
            "owners": list(owners), "team_owned": False, "approvals": approvals,
            "approvers": ["@alice"] if approvals else [], "verdict_any_commit": verdict, "created_at": "2026-05-02"}


def test_people_exclude_bots_and_agents():
    assert B.is_person({"login": "dana", "type": "User"})
    assert not B.is_person({"login": "Copilot", "type": "Bot"})
    assert not B.is_person({"login": "copilot", "type": "User"})
    assert not B.is_person({"login": "renovate[bot]", "type": "User"})


def test_a_person_merging_their_own_change_counts_like_an_agent_doing_so():
    r = _row("o/a", "people", "dana", "dana")
    assert B.unentitled(r) and B.self_merged(r)
    assert not B.unentitled(_row("o/a", "people", "alice", "dana"))      # merged by the owner
    assert not B.unentitled(_row("o/a", "people", "dana", "dana", approvals=1, verdict="ALLOW"))


def test_comparison_is_within_repositories():
    agents = [_row("o/a", "agents", "zed", "Copilot", n=i) for i in range(4)] + \
             [_row("o/b", "agents", "alice", "Copilot", n=9)]
    people = [_row("o/a", "people", "zed", "dana", n=10 + i) for i in range(2)] + \
             [_row("o/a", "people", "alice", "dana", n=20 + i) for i in range(2)] + \
             [_row("o/c", "people", "zed", "erin", n=30)]                  # o/c has no agents: not compared
    c = B.compare(agents, people, boot=200)
    assert c["repositories"] == 1
    assert c["agents"] == {"k": 4, "n": 4, "share": 1.0, "ci95": P.wilson(4, 4)}
    assert c["people"]["k"] == 2 and c["people"]["n"] == 4
    assert c["difference"] == 0.5


def test_verdicts():
    assert B.verdict({"ci95": [0.02, 0.2]}).startswith("H1 supported")
    assert B.verdict({"ci95": [-0.2, -0.01]}).startswith("H1 contradicted")
    assert "H2 supported" in B.verdict({"ci95": [-0.03, 0.04]})
    assert B.verdict({"ci95": [-0.1, 0.2]}) == "inconclusive"


def test_sampling_is_seeded_and_keeps_only_people():
    class G:
        calls = 0
        def get(self, path, **q):
            items = [{"number": i, "created_at": "2026-05-0%d" % (i % 9 + 1), "pull_request": {"merged_at": "x"},
                      "user": {"login": "bot%d[bot]" % i if i % 3 == 0 else "u%d" % i, "type": "User"}}
                     for i in range(30)]
            return {"total_count": 30, "items": items}
        def sleep(self, s):
            pass
    a = B.sample_people(G(), "o/a", "2026-05", 5)
    b = B.sample_people(G(), "o/a", "2026-05", 5)
    assert a == b and len(a) == 5 and all(r["number"] % 3 for r in a)


def test_instrument_is_frozen():
    if FROZEN:
        with open(os.path.join(ROOT, "contradish", "prbaseline.py"), "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == FROZEN
