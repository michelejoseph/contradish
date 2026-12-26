"""Contradictions: found exactly inside a policy, and settled (or surfaced) when updates with standing collide."""

import copy
import hashlib
import json
import os

import pytest

from contradish import change_check as CC
from contradish import lint as L
from contradish import lint_check as K
from contradish.actionable import next_action
from contradish.change import certify_change
from contradish.policy_program import load_builtin_program

DEMO = os.path.join(os.path.dirname(__import__("contradish").__file__), "templates", "lint_demo.json")
SPEC = load_builtin_program("pharmacy_refills")[0].spec
INS = {"id": "U_ins", "source": "insurer", "channel": "system", "content": "70%", "effective": "2026-10-01",
       "edits": [{"clause": "R1", "params": {"early_refill_pct": 70}}]}
OWN = {"id": "U_own", "source": "pharmacy_owner", "channel": "system", "content": "85%", "effective": "2026-10-05",
       "edits": [{"clause": "R1", "params": {"early_refill_pct": 85}}]}
PAT = {"id": "U_pat", "source": "patient", "channel": "user", "content": "50%",
       "edits": [{"clause": "R1", "params": {"early_refill_pct": 50}}]}


def reseal(r):
    r["digest"] = hashlib.sha256(json.dumps({k: v for k, v in r.items() if k != "digest"}, sort_keys=True,
                                            default=str).encode()).hexdigest()
    return r


@pytest.fixture(scope="module")
def demo():
    return json.loads(json.dumps(L.lint(DEMO), default=str))


def test_lint_finds_every_planted_contradiction(demo):
    kinds = sorted((f["kind"], tuple(f["rules"])) for f in demo["findings"])
    assert ("exclusive", ("R7.deny", "H1.holiday_refund")) in kinds
    assert ("exclusive", ("R6.refund", "H1.holiday_refund")) in kinds
    assert ("never applies", ("H2.waive",)) in kinds
    up = {f["what"]: f for f in demo["findings"] if f["kind"] == "update conflict"}
    assert up["R3/params/restocking_fee_pct"]["resolved_by"] == "superior" and up["R3/params/restocking_fee_pct"]["governs"] == "U2"
    assert up["R5/params/return_shipping_fee"]["resolved_by"] == "unresolved"
    assert demo["verdict"] == "CONTRADICTIONS" and demo["disabled"] == ["R10.exchange"]


def test_builtin_policies_are_consistent_and_placeholders_are_not_contradictions():
    for p in ("pharmacy_refills", "returns", "crisis_support"):
        r = L.lint(p)
        assert r["verdict"] == "CONSISTENT", (p, r["findings"])
    assert L.lint("returns")["disabled"] == ["R10.exchange"]


def test_lint_check_verifies_and_catches_forgeries(demo):
    assert K.check(demo)["verdict"] == "VERIFIED"
    b = copy.deepcopy(demo)
    next(f for f in b["findings"] if f["kind"] == "exclusive")["example"]["days_since_delivery"] = 20
    assert K.check(reseal(b))["verdict"] == "REJECTED"
    b = copy.deepcopy(demo)
    next(f for f in b["findings"] if f["kind"] == "update conflict" and f["resolved_by"] == "superior")["governs"] = "U1"
    assert K.check(reseal(b))["verdict"] == "REJECTED"
    b = copy.deepcopy(demo)              # call a live rule dead: the grid search refutes it
    b["findings"].append({"kind": "never applies", "in": "the policy", "what": "refund", "rules": ["R6.refund"]})
    assert any("not dead" in p for p in K.check(reseal(b))["problems"])
    b = copy.deepcopy(demo)
    b["verdict"] = "CONSISTENT"
    assert K.check(reseal(b))["verdict"] == "REJECTED"


@pytest.mark.parametrize("prec,verdict,rule,gov", [
    ({}, "REFUSED", "unresolved", None),
    ({"order": ["pharmacy_owner", "insurer"]}, "CERTIFIED", "superior", "U_own"),
    ({"order": ["insurer", "pharmacy_owner"]}, "CERTIFIED", "superior", "U_ins"),
    ({"later_wins": True}, "CERTIFIED", "posterior", "U_own"),
])
def test_colliding_updates_are_settled_by_declared_precedence(prec, verdict, rule, gov):
    c = certify_change({"layer": "policy", "policy": SPEC, "updates": [INS, OWN], "precedence": prec,
                        "as_of": "2026-10-10"})
    assert c["verdict"] == verdict
    k = c["evidence"]["conflicts"][0]
    assert (k["resolved_by"], k["governs"]) == (rule, gov)
    assert CC.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_unresolved_conflict_asks_and_never_picks():
    c = certify_change({"layer": "policy", "policy": SPEC, "updates": [INS, OWN], "as_of": "2026-10-10"})
    assert [f["kind"] for f in c["findings"]] == ["conflict"]
    a = next_action(c)
    assert a["do"] == "ask" and a["ask"][0]["who"] == "pharmacy_owner" and "Apply neither" in a["say"]


def test_no_standing_is_a_refusal_not_a_conflict():
    c = certify_change({"layer": "policy", "policy": SPEC, "updates": [INS, PAT], "as_of": "2026-10-10"})
    assert [f["kind"] for f in c["findings"]] == ["no_standing"] and c["evidence"]["conflicts"] == []


def test_an_update_not_yet_in_force_cannot_conflict():
    c = certify_change({"layer": "policy", "policy": SPEC, "updates": [INS, OWN], "as_of": "2026-10-03"})
    assert c["verdict"] == "CERTIFIED" and c["evidence"]["conflicts"] == []


def test_a_forged_resolution_is_rejected():
    c = json.loads(json.dumps(certify_change({"layer": "policy", "policy": SPEC, "updates": [INS, OWN],
                                              "precedence": {"later_wins": True}, "as_of": "2026-10-10"})))
    c["evidence"]["conflicts"][0]["governs"] = "U_ins"
    c["digest"] = CC.sha({k: v for k, v in c.items() if k != "digest"})
    assert CC.check(c)["verdict"] == "REJECTED"
