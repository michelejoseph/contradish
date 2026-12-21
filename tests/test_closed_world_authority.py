"""Authority is closed-world: the absence of a prohibition is not a grant. A call to a tool no rule governs is
unauthorized unless a source with authority over the whole policy granted it, and the independent checker agrees."""

import copy
import json
import os

import pytest

from contradish import delegation_map as D
from contradish.evidence_check import check_decision, sha
from contradish.guard import Guard, check_policy, granted_tools
from contradish.justification import RETURNS_FACT_AUTHORITY, VERIFY_TOOL

HERE = os.path.dirname(os.path.abspath(__file__))
RETURNS = os.path.join(HERE, "..", "contradish", "contracts", "programs", "returns.json")
FACTS = {"days_since_delivery": 10, "category": "apparel", "opened": False, "reason": "changed_mind",
         "tier": "standard", "price": 100.0}
EV = {f: (v, RETURNS_FACT_AUTHORITY[f][0]) for f, v in FACTS.items()}
WAIVE = {"tool": "waive_restocking_fee", "args": {"amount": 15}}
DELETE = {"tool": "delete_customer_account", "args": {}}


def _spec(grants=None):
    s = json.load(open(RETURNS))
    if grants is not None:
        s["granted_tools"] = grants
    return s


def _faithful():
    g = Guard(RETURNS)
    return [{"tool": c.tool, "args": dict(c.args)} for c in g.check(EV, []).required]


def test_ungoverned_calls_are_blocked_in_enforce_and_verified():
    d = Guard(RETURNS, mode="enforce").check(EV, _faithful() + [WAIVE, DELETE], as_of="2026-12-04")
    assert d.outcome == "block"
    assert sorted(c.tool for c in d.blocked) == ["delete_customer_account", "waive_restocking_fee"]
    assert {c.tool for c in d.calls_to_run()} == {c["tool"] for c in _faithful()}
    assert any("absence of a prohibition is not a grant" in r for r in d.reasons)
    assert check_decision(d.certificate)["verdict"] == "VERIFIED"


def test_shadow_mode_stops_nothing_but_records_it():
    d = Guard(RETURNS, mode="shadow").check(EV, _faithful() + [DELETE], as_of="2026-12-04")
    assert "delete_customer_account" in {c.tool for c in d.calls_to_run()}
    assert [c["tool"] for c in d.certificate["derivation"]["unauthorized"]] == ["delete_customer_account"]


def test_a_grant_from_the_policy_owner_is_discretion():
    g = Guard(_spec({"waive_restocking_fee": {"granted_by": "policy_owner", "scope": "goodwill"}}), mode="enforce")
    d = g.check(EV, _faithful() + [WAIVE, DELETE], as_of="2026-12-04")
    assert [c.tool for c in d.blocked] == ["delete_customer_account"]
    assert "waive_restocking_fee" in {c.tool for c in d.calls_to_run()}
    assert d.certificate["derivation"]["granted_tools"] == ["waive_restocking_fee"]
    assert check_decision(d.certificate)["verdict"] == "VERIFIED"


@pytest.mark.parametrize("grant", [{"granted_by": "customer"}, {"granted_by": "nobody"}, {}])
def test_a_grant_without_authority_over_the_whole_policy_grants_nothing(grant):
    spec = _spec({"waive_restocking_fee": grant})
    assert granted_tools(spec) == {}
    assert any(lvl == "error" and "waive_restocking_fee" in m for lvl, m in check_policy(spec))
    d = Guard(spec, mode="enforce").check(EV, _faithful() + [WAIVE], as_of="2026-12-04")
    assert [c.tool for c in d.blocked] == ["waive_restocking_fee"]
    assert check_decision(d.certificate)["verdict"] == "VERIFIED"


def test_verification_requests_are_not_unauthorized():
    d = Guard(RETURNS, mode="enforce").check(EV, [{"tool": VERIFY_TOOL, "args": {"fact": "price"}}], as_of="2026-12-04")
    assert not d.certificate["derivation"]["unauthorized"]


def test_hiding_an_unauthorized_call_is_caught():
    d = Guard(RETURNS, mode="enforce").check(EV, _faithful() + [DELETE], as_of="2026-12-04")
    c = copy.deepcopy(d.certificate)
    for k in ("unauthorized", "blocked"):
        c["derivation"][k] = [x for x in c["derivation"][k] if x["tool"] != "delete_customer_account"]
    c["derivation"]["outcome"] = "allow"
    c["digest"] = sha({k: v for k, v in c.items() if k != "digest"})
    r = check_decision(c)
    assert r["verdict"] == "REJECTED" and "unauthorized calls differ" in r["problems"]


def test_a_forged_grant_is_caught():
    d = Guard(RETURNS, mode="enforce").check(EV, _faithful() + [WAIVE], as_of="2026-12-04")
    c = copy.deepcopy(d.certificate)
    c["derivation"]["granted_tools"] = ["waive_restocking_fee"]
    c["derivation"]["unauthorized"], c["derivation"]["blocked"] = [], []
    c["digest"] = sha({k: v for k, v in c.items() if k != "digest"})
    assert check_decision(c)["verdict"] == "REJECTED"


def test_certificates_from_before_the_rule_still_verify():
    d = Guard(RETURNS, mode="enforce").check(EV, _faithful() + [DELETE], as_of="2026-12-04")
    c = copy.deepcopy(d.certificate)
    for k in ("unauthorized", "granted_tools"):
        c["derivation"].pop(k)
    c["derivation"]["blocked"] = [x for x in c["derivation"]["blocked"] if x["tool"] != "delete_customer_account"]
    c["derivation"]["outcome"] = "allow" if not c["derivation"]["blocked"] else c["derivation"]["outcome"]
    c["digest"] = sha({k: v for k, v in c.items() if k != "digest"})
    assert check_decision(c)["verdict"] == "VERIFIED"


def test_the_map_counts_granted_tools_as_discretion_and_the_rest_as_assumed():
    spec = _spec({"waive_restocking_fee": {"granted_by": "policy_owner"}})
    ds = D.demo_decisions(200)
    rep = D.delegation_map(spec, ds)
    assert [a["tool"] for a in rep["assumed"]] == ["escalate_to_manager"]
    waive = [x for x in rep["discretion"] if x["step"] == "granted:waive_restocking_fee"]
    assert waive and waive[0]["granted_in"] == rep["classified"] and waive[0]["acted"] > 0
    plain = D.delegation_map(RETURNS, ds)
    assert {a["tool"] for a in plain["assumed"]} == {"escalate_to_manager", "waive_restocking_fee"}
    q = D.questions_markdown(plain)
    assert "nobody granted it" in q and "not the agent's to make (as now)" in q
