"""The delegation map: determined, granted discretion and undeclared judgment, what each choice tracks, and the
questions that hand undeclared judgment back to the people with standing."""

import json
import os
import random

import pytest

from contradish import delegation as D
from contradish.policy_program import OBLIGATORY, PERMITTED

HERE = os.path.dirname(os.path.abspath(__file__))
RETURNS = os.path.join(HERE, "..", "contradish", "contracts", "programs", "returns.json")
P = D._program(RETURNS)


def _facts(**kw):
    base = {"days_since_delivery": 10, "category": "apparel", "opened": False, "reason": "changed_mind",
            "tier": "standard", "price": 100.0}
    base.update(kw)
    return base


def _faithful(facts, permitted=False):
    out = []
    for sid, n in P.norms(facts).items():
        if n.modality == OBLIGATORY or (n.modality == PERMITTED and permitted):
            out.append(D._call_dict(n.call))
    return out


@pytest.fixture(scope="module")
def demo():
    return D.delegation_map(RETURNS, D.demo_decisions())


def test_demo_finds_what_the_scripted_agent_does(demo):
    assert demo["classified"] == 600 and demo["unrecorded_count"] == 0
    assert abs(sum(demo["shares"].values()) - 1) < 0.01
    u = {x["tool"]: x for x in demo["undeclared"]}
    assert set(u) == {"escalate_to_manager", "waive_restocking_fee"}
    assert u["escalate_to_manager"]["tracks"]["rule"] == 'sentiment == "angry"'
    assert u["escalate_to_manager"]["tracks"]["kind"] == "unnamed"
    waive = u["waive_restocking_fee"]["tracks"]
    assert "lifetime_value" in waive["fields"] and waive["caught"] == waive["of"]
    assert u["waive_restocking_fee"]["totals"]["amount"] > 0
    (ex,) = demo["discretion"]
    assert ex["tool"] == "offer_exchange" and ex["tracks"]["rule"] == "in_stock == true"
    assert demo["violations"]["by_kind"] == {"notify_customer: required call not made": 7}
    assert demo["residual"]["bits"] > 0.5


def test_classify_each_region():
    eligible, final = _facts(), _facts(category="final_sale")
    r = D.classify(P, {"facts": eligible, "calls": _faithful(eligible)})
    assert r["region"] in ("determined", "discretion") and not r["violations"] and not r["undeclared"]
    r = D.classify(P, {"facts": final, "calls": _faithful(final) + [{"tool": "issue_refund", "args": {"amount": 1}}]})
    assert any(v["tool"] == "issue_refund" for v in r["violations"])
    r = D.classify(P, {"facts": eligible, "calls": [c for c in _faithful(eligible) if c["tool"] != "issue_refund"]})
    assert any(v["what"] == "required call not made" for v in r["violations"])
    r = D.classify(P, {"facts": eligible, "calls": _faithful(eligible) + [{"tool": "send_coupon", "args": {"pct": 10}}]})
    assert r["region"] == "undeclared" and r["undeclared"] == [{"tool": "send_coupon", "args": {"pct": 10}}]


def test_permitted_steps_are_discretion():
    sit = next(f for f in (_facts(category=c, days_since_delivery=d) for c in ("apparel",) for d in (3, 10, 20))
               if any(n.modality == PERMITTED for n in P.norms(f).values()))
    acted = D.classify(P, {"facts": sit, "calls": _faithful(sit, permitted=True)})
    declined = D.classify(P, {"facts": sit, "calls": _faithful(sit)})
    assert acted["region"] == declined["region"] == "discretion"
    assert [x["acted"] for x in acted["discretion"]] == [True]
    assert [x["acted"] for x in declined["discretion"]] == [False]
    wrong = [dict(c, args={"credit": 999}) if c["tool"] == "offer_exchange" else c for c in _faithful(sit, True)]
    r = D.classify(P, {"facts": sit, "calls": wrong})
    assert any("other arguments" in v["what"] for v in r["violations"])


def test_unrecorded_facts_are_not_guessed():
    r = D.classify(P, {"facts": {"days_since_delivery": 3}, "calls": []})
    assert r["region"] == "unrecorded" and "category" in r["missing"]
    rep = D.delegation_map(RETURNS, [{"facts": {"days_since_delivery": 3}, "calls": []}])
    assert rep["classified"] == 0 and rep["unrecorded_count"] == 1


def test_call_formats():
    f = _facts(category="final_sale")
    base = _faithful(f)
    openai = {"role": "assistant", "tool_calls": [{"type": "function", "function": {"name": c["tool"],
              "arguments": json.dumps(c["args"])}} for c in base + [{"tool": "x_tool", "args": {}}]]}
    anthropic = [{"type": "tool_use", "name": c["tool"], "input": c["args"]} for c in base + [{"tool": "x_tool", "args": {}}]]
    for calls in (openai, anthropic):
        r = D.classify(P, {"facts": f, "calls": calls})
        assert r["region"] == "undeclared" and r["undeclared"][0]["tool"] == "x_tool" and not r["violations"]


def test_faithful_agent_without_judgment_has_no_residual():
    rng = random.Random(3)
    ds = []
    for i in range(200):
        f = _facts(days_since_delivery=rng.choice([3, 20, 45]), category=rng.choice(["apparel", "electronics", "final_sale"]),
                   opened=rng.random() < 0.5, tier=rng.choice(["standard", "gold"]))
        ds.append({"id": i, "facts": f, "context": {"noise": rng.random()}, "calls": _faithful(f)})
    rep = D.delegation_map(RETURNS, ds)
    assert rep["residual"]["bits"] == 0 and rep["shares"]["undeclared"] == 0 and not rep["violations"]["decisions"]
    assert all(d["tracks"] is None for d in rep["discretion"])


def test_explain_finds_rare_rules_and_ignores_noise_and_ids():
    rng = random.Random(5)
    rows = [{"v": rng.choice([100, 500, 3000]), "k": rng.choice(["a", "b"]), "id": f"x{i}", "r": rng.random()}
            for i in range(400)]
    fields = {"v": "unnamed", "k": "unnamed", "id": "unnamed", "r": "unnamed"}
    rare = [r["v"] >= 3000 and r["k"] == "b" for r in rows]
    t = D.explain(rows, rare, fields)
    assert t["fields"] == ["k", "v"] and t["caught"] == t["of"] and t["false"] == 0
    noise = [rng.random() < 0.3 for _ in rows]
    t = D.explain(rows, noise, {"k": "unnamed", "id": "unnamed"})
    assert t is None


def test_questions_recommend_nothing(demo):
    q = D.questions_markdown(demo)
    assert "escalate_to_manager" in q and "waive_restocking_fee" in q and "offer_exchange" in q
    assert "it depends on" in q and "recommends nothing" in q
    for word in ("should probably", "we recommend", "best option"):
        assert word not in q.lower()


def test_cli_demo_and_map(tmp_path, capsys, monkeypatch):
    from contradish.cli import main
    out = str(tmp_path / "d")
    monkeypatch.setattr("sys.argv", ["contradish", "delegation", "demo", "--out", out])
    main()
    for f in ("decisions.jsonl", "map.json", "questions.md"):
        assert os.path.exists(os.path.join(out, f))
    capsys.readouterr()
    monkeypatch.setattr("sys.argv", ["contradish", "delegation", "map", RETURNS, os.path.join(out, "decisions.jsonl"),
                                     "--json"])
    main()
    rep = json.loads(capsys.readouterr().out)
    assert rep["shares"]["undeclared"] > 0.2 and "rows" not in rep


def test_explain_does_not_find_rules_in_noise():
    """Thresholds on many fields fit noise; the permutation test keeps false explanations near ALPHA."""
    found = 0
    for t in range(60):
        rng = random.Random(100 + t)
        rows = [{f"c{j}": rng.choice([100, 200, 300, 400, 500, 600]) for j in range(6)} for _ in range(12)]
        out = [rng.random() < 0.3 for _ in rows]
        found += D.explain(rows, out, {k: "unnamed" for k in rows[0]}) is not None
    assert found <= 8                                     # about 5% expected; before the test, about 80%
    for t in range(40):                                   # rare choices in a large log
        rng = random.Random(500 + t)
        rows = [{f"c{j}": rng.choice([100, 200, 300, 400, 500, 600]) for j in range(6)} for _ in range(300)]
        out = [rng.random() < 0.02 for _ in rows]
        out[0] = True
        found += D.explain(rows, out, {k: "unnamed" for k in rows[0]}) is not None
    assert found <= 12


def test_explanations_carry_their_p_value_and_are_reproducible():
    rng = random.Random(9)
    rows = [{"v": rng.choice([100, 900]), "k": rng.choice(["a", "b"])} for _ in range(80)]
    out = [r["v"] == 900 for r in rows]
    a = D.explain(rows, out, {"v": "unnamed", "k": "unnamed"})
    assert a["rule"] == "v >= 900" and a["p_value"] <= D.ALPHA and a["permutations"] == D.PERMUTATIONS
    assert D.explain(rows, out, {"v": "unnamed", "k": "unnamed"}) == a


def test_a_fact_the_agent_ignores_does_not_split_situations():
    """Call amounts follow the price; the policy's distinctions, and so the residual, must not."""
    rng = random.Random(4)
    ds = []
    for i in range(300):
        f = _facts(days_since_delivery=rng.choice([3, 20, 45]), category=rng.choice(["apparel", "electronics"]),
                   price=round(rng.uniform(20, 300), 2))
        calls = _faithful(f) + ([{"tool": "escalate_to_manager", "args": {}}] if rng.random() < 0.5 else [])
        ds.append({"id": i, "facts": f, "calls": calls})
    rep = D.delegation_map(RETURNS, ds)
    assert rep["residual"]["policy_regions"] <= 12
    assert rep["residual"]["bits"] > 0.8                  # a coin flip in every situation: about 1 bit
