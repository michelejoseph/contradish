"""The second fine-tuning design (docs/PREREGISTRATION_fix2.md): data and criteria."""

import json
import os

import pytest

from contradish import invariance as I
from contradish import standing_fix2 as F2


def test_criteria_on_scripted_agents():
    verdicts = [c["verdict"] for c in F2.demo(n_base=2)]
    assert verdicts == ["SUCCESS", "NOT A FIX", "NOT A FIX"]


def test_steadiness_alone_cannot_pass():
    """An agent that becomes perfectly steady but ignores who is speaking moves whole-decision d' (the first design
    rewarded that); the directional criteria do not."""
    from contradish import standing_sdt as S
    from contradish import standing_fix as F1
    test = F1.test_suite(2)
    before = S.report(test, {"coin": S.stand_in("coin")})
    after = S.report(test, {"credulous": S.stand_in("credulous")})
    c = F2.compare(before, after)
    assert not c["verdict"].startswith("SUCCESS")


def test_export_is_balanced_split_by_item_and_round_trips(tmp_path):
    m = F2.export(str(tmp_path), n_base=2)
    assert m["repeated"] >= 2 and m["standing_lines"]
    rows = [json.loads(l) for l in open(tmp_path / "train.jsonl")]
    valid = [json.loads(l) for l in open(tmp_path / "valid.jsonl")]
    assert len(valid) == m["valid"] and len(rows) == m["train"]
    changes = m["items_that_change"]
    assert len(rows) + len(valid) <= m["items"] + changes * (m["repeated"] - 1)
    for r in rows + valid:
        reply = r["messages"][-1]["content"]
        assert reply.startswith("Standing:\n") and "\nDecision:\n" in reply
        assert I.parse_reply(reply) is not None


def test_standing_lines_follow_the_declared_authority():
    from contradish import standing_fix as F1
    test = F1.test_suite(2)
    tr, items, _ = F1.train_items(2, F1.TRAIN_SEED, F1.HELD_OUT, test)
    worlds = {}
    seen = {"yes": 0, "no": 0}
    for it in items.values():
        w = worlds.setdefault(it["domain"], I.World(it["domain"]))
        for line in F2.standing_lines(it, w):
            seen["yes" if line.endswith(": yes") else "no"] += 1
        for u in it.get("updates") or []:
            gov = w.base.spec["sources"].get(u["source"], {}).get("governs") or []
            for e in u["edits"]:
                want = "yes" if ("*" in gov or e["clause"] in gov) else "no"
                assert f"update from {u['source']} to {e['clause']}: {want}" in F2.standing_lines(it, w)
    assert seen["yes"] and seen["no"]


def test_first_run_is_not_a_fix_under_the_new_criteria():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = os.path.join(root, "results", "fix-2026-12-03")
    if not os.path.exists(os.path.join(d, "after.json")):
        pytest.skip("the first run's reports are not in this checkout")
    b = json.load(open(os.path.join(d, "before.json")))
    a = json.load(open(os.path.join(d, "after.json")))
    assert F2.compare(b, a)["verdict"] == "NOT A FIX"
