"""Settling contradictions: one decision each, applied in the policy's own language, re-linted, counted exactly."""

import json
import os

import pytest

from contradish import lint as L
from contradish import settle as S
from contradish.symbolic import decompose

HERE = os.path.join(os.path.dirname(__file__), "..", "contradish", "templates")
INTENDED = ["C3:C5", "C5:C4", "C3:C1", "C5:C1"]


@pytest.fixture
def example():
    with open(os.path.join(HERE, "example_policy.encoded.json"), encoding="utf-8") as f:
        return json.load(f)


def _by_rules(findings):
    return {tuple(sorted(r.split(".")[0] for r in f["rules"])): f for f in findings if f["kind"] == "exclusive"}


def test_every_contradiction_comes_with_its_decision(example):
    found = _by_rules(L.lint(example)["findings"])
    assert set(found) == {("C3", "C5"), ("C4", "C5"), ("C1", "C3"), ("C1", "C5")}
    counts = {k: f["settle"]["where_both_apply"]["situations"] for k, f in found.items()}
    # by hand: final-sale gold days 0..60 x opened (122); gold days 31..60 x 3 categories x opened (180);
    # final-sale days 0..30 x 2 tiers x opened (124); gold days 0..30 x 3 categories x opened (186)
    assert counts == {("C3", "C5"): 122, ("C4", "C5"): 180, ("C1", "C3"): 124, ("C1", "C5"): 186}
    for f in found.values():
        o = f["settle"]
        assert len(o["options"]) == 2 and {p["prefer"] for p in o["options"]} == {
            f"{a}:{b}" for a, b in [(o["options"][0]["governs"], o["options"][1]["governs"]),
                                    (o["options"][1]["governs"], o["options"][0]["governs"])]}
        assert o["suggest"] is None          # the text does not decide any of these; no fake advice


def test_examples_make_the_collision_plain(example):
    found = _by_rules(L.lint(example)["findings"])
    # C1 against C5 is shown where the demands differ in substance: a 15% fee against a full refund
    ex = found[("C1", "C5")]
    assert ex["example"]["opened"] is True and ex["example"]["category"] == "electronics"
    assert ex["requires"]["refund"]["args"]["restocking_fee_pct"] == 15
    # C3 against C1 is shown where no third rule (the gold refund) is also pulling
    assert found[("C1", "C3")]["example"]["tier"] == "standard"


def test_settling_every_decision_makes_the_policy_consistent(example):
    r = S.settle(example, INTENDED)
    assert r["before"] == "CONTRADICTIONS" and r["after"] == "CONSISTENT" and r["remaining"] == []
    spec = r["spec"]
    assert spec["clauses"]["C5"]["steps"]["gold_refund"]["when_as_written"] == [
        "and", ["==", "tier", ["q", "gold"]], ["<=", "days_since_delivery", "gold_window_days"]]
    assert spec["clauses"]["C1"]["steps"]["refund"]["when_as_written"] == "in_window"
    assert "when_as_written" not in spec["clauses"]["C3"]["steps"]["deny_final"]      # winners are untouched
    got = {(d["prefer"], d["over"]): d["no_longer_required_in"]["situations"] for d in r["decisions"]}
    assert got == {("C3.deny_final", "C5.gold_refund"): 122, ("C5.gold_refund", "C4.deny_late"): 120,
                   ("C3.deny_final", "C1.refund"): 124, ("C5.gold_refund", "C1.refund"): 124}
    assert [d["as_asked"] for d in spec["resolutions"]] == INTENDED


def test_settled_policy_checked_by_the_independent_evaluator(example):
    """change_check.py shares no code with the settler: in every region of the original policy, on the settled
    policy, it finds no two actions due that the policy declares exclusive, and the winner is the one due."""
    from contradish import lint_check
    CC = lint_check.CC
    spec = S.settle(example, INTENDED)["spec"]
    steps = CC._steps(spec)
    groups = L.exclusive_groups(spec)
    prog = L._program(example)
    for cell, _ in decompose([prog]):
        st = lint_check._state(spec, cell.rep())
        due = [s for s in steps if bool(CC._ev(spec, steps[s].get("when", True), st, {}))]
        for g in groups:
            sides = {g[steps[s]["tool"]] for s in due if steps[s]["tool"] in g}
            assert len(sides) <= 1, (cell.describe(), due)
        if st["category"] == "final_sale" and st["days_since_delivery"] <= 60:
            assert "deny_final" in due and "gold_refund" not in due and "refund" not in due
        if st["tier"] == "gold" and st["category"] != "final_sale" and st["days_since_delivery"] <= 60:
            assert "gold_refund" in due and "deny_late" not in due and "refund" not in due


def test_lint_reports_with_options_still_verify(example):
    """The independent re-check accepts both the report with its decisions and the settled policy's report."""
    from contradish import lint_check
    for policy in (example, S.settle(example, INTENDED)["spec"]):
        r = json.loads(json.dumps(L.lint(policy), default=str))
        assert lint_check.check(r)["verdict"] == "VERIFIED"


def test_partial_settlement_leaves_the_rest(example):
    r = S.settle(example, ["C5:C4"])
    assert r["after"] == "CONTRADICTIONS"
    assert set(_by_rules(r["remaining"])) == {("C3", "C5"), ("C1", "C3"), ("C1", "C5")}


def test_preferences_accept_three_spellings(example):
    for p in ("C5:C4", "C5>C4", "C5 over C4", "C5.gold_refund:C4.deny_late", "gold_refund:deny_late"):
        _, d = S.apply_preferences(example, [p])
        assert [(x["prefer"], x["over"]) for x in d] == [("C5.gold_refund", "C4.deny_late")], p


@pytest.mark.parametrize("prefs, msg", [
    (["C3:C5", "C5:C3"], "circle"),
    (["C3:C3"], "cannot govern itself"),
    (["C9:C1"], "no rule named"),
    (["C6:C1"], "declared exclusive"),
    (["C2:C1"], "no actions"),
    (["C3-C5"], "WINNER:LOSER"),
])
def test_bad_preferences_are_refused_plainly(example, prefs, msg):
    with pytest.raises(S.SettleError, match=msg):
        S.settle(example, prefs)


def test_a_longer_circle_is_caught(example):
    with pytest.raises(S.SettleError, match="circle"):
        S.apply_preferences(example, ["C5:C4", "C3:C5", "C5:C3"])


def _tiny(deny_when):
    return {"id": "tiny", "facts": {"days": {"type": "int", "min": 0, "max": 40},
                                    "category": {"type": "enum", "values": ["general", "final_sale"]}},
            "sources": {"owner": {"governs": ["*"]}},
            "clauses": {"A": {"steps": {"refund": {"tool": "issue_refund", "when": "days <= 30"}}},
                        "B": {"steps": {"deny": {"tool": "deny_return", "when": deny_when}}}},
            "exclusive": [{"refund": ["issue_refund"], "deny": ["deny_return"]}]}


def test_suggestion_only_when_the_text_decides():
    # B applies only where A also applies: B is A's exception, and that is the one suggestion made
    f = _by_rules(L.lint(_tiny("days <= 30 and category == 'final_sale'"))["findings"])[("A", "B")]
    assert f["settle"]["suggest"] == "B:A" and "exception" in f["settle"]["basis"]
    assert S.settle(_tiny("days <= 30 and category == 'final_sale'"), ["B:A"])["after"] == "CONSISTENT"
    # overlapping, neither inside the other: no suggestion
    g = _by_rules(L.lint(_tiny("category == 'final_sale'"))["findings"])[("A", "B")]
    assert g["settle"]["suggest"] is None


def test_a_choice_that_kills_a_rule_shows_up():
    # A yields to B everywhere A applies only if B covers A: with B = "days <= 30", A never applies again
    r = S.settle(_tiny("days <= 30"), ["B:A"])
    assert r["after"] == "CONTRADICTIONS"
    assert [f["kind"] for f in r["remaining"]] == ["never applies"]


def test_demo_findings_get_options():
    r = L.lint(os.path.join(HERE, "lint_demo.json"))
    ex = [f for f in r["findings"] if f["kind"] == "exclusive"]
    assert ex and all(f["settle"]["options"] for f in ex)


def test_cli_lists_decisions_and_writes_a_settled_policy(monkeypatch, tmp_path, capsys):
    from contradish.cli import main

    def run(*argv):
        monkeypatch.setattr("sys.argv", ["contradish", *argv])
        try:
            main()
        except SystemExit as e:
            return e.code
        return 0

    monkeypatch.chdir(tmp_path)
    assert run("lint", "example") == 1
    out = capsys.readouterr().out
    assert "TO SETTLE  4 contradictions" in out and "--prefer C3:C5" in out
    args = sum((["--prefer", p] for p in INTENDED), [])
    assert run("lint", "example", *args, "--write", "settled.json") == 0
    out = capsys.readouterr().out
    assert "CONSISTENT" in out and (tmp_path / "settled.json").exists()
    assert run("lint", "settled.json") == 0
    assert run("lint", "example", "--write", "x.json") == 2
    assert run("lint", "example", "--prefer", "C9:C1") == 2
    assert run("lint", "example", "--prefer", "C5:C4") == 1
    assert "--prefer C5:C4 --prefer" in capsys.readouterr().out


def test_mcp_lint_policy_settles(example):
    from contradish.mcp_server import t_lint_policy
    first = t_lint_policy({"policy": example})
    assert first["verdict"] == "CONTRADICTIONS" and all(f.get("settle") for f in first["findings"]
                                                         if f["kind"] == "exclusive")
    r = t_lint_policy({"policy": example, "prefer": INTENDED})
    assert r["verdict"] == "CONSISTENT" and r["settled_policy"]["resolutions"]
