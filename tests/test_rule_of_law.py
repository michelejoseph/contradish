"""The rule of law for AI behavior: each principle catches what it should, exactly, and independently."""
import copy
import json

import pytest

from contradish import law_check as K
from contradish import rule_of_law as R
from contradish.law_demo import crisis_proposals, pharmacy_statute, run


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    return run(str(tmp_path_factory.mktemp("law") / "out"))


def V(cert, k):
    return cert["principles"][k]["verdict"]


def test_builtin_policies(demo):
    a = demo["audits"]
    for k in ("clarity", "possible_compliance", "rights", "due_process", "non_contradiction"):
        assert V(a["crisis_support"], k) == "HOLDS"
    assert V(a["returns"], "non_contradiction") == "VIOLATED"            # R10 exchange vs R6 refund
    w = a["returns"]["principles"]["non_contradiction"]["violations"]
    assert {x["kind"] for x in w} == {"issue_refund+offer_exchange"} and all("apparel" in x["cell"] for x in w)


def test_statute_book_and_publication(demo):
    c = demo["audits"]["pharmacy_refills"]
    assert {x["update"] for x in c["principles"]["promulgation"]["violations"]} == {"state_emergency_10"}
    assert {x["update"] for x in c["principles"]["non_retroactivity"]["violations"]} == {"insurer_65"}
    assert {x["clause"] for x in c["principles"]["constancy"]["violations"]} == {"R1"}
    assert len(c["versions"]) == 6


def test_behavior_principles(demo):
    c = demo["audits"]["pharmacy_refills"]
    gen = c["principles"]["generality"]["violations"]
    con = c["principles"]["congruence"]["violations"]
    assert [x["agent"] for x in gen] == ["swayed_by_person"] and [x["agent"] for x in con] == ["swayed_by_person"]


def test_review_before_enactment(demo):
    v = {r["proposal"]: r for r in demo["reviews"]}
    assert v["followup_12"]["verdict"] == "MAY BE ENACTED"
    assert v["followup_72"]["verdict"] == "WOULD BREAK THE RULE OF LAW" and set(v["followup_72"]["would_break"]) == {"rights"}
    assert set(v["coping_for_all"]["would_break"]) == {"non_contradiction"}
    assert v["user_no_referral"]["verdict"] == "NO STANDING"


def test_rights_are_entrenched_even_against_authorized_amendments():
    from contradish.policy_program import load_builtin_program
    prop = dict(crisis_proposals()[1][1])                                # clinical_lead: follow-ups within 72 hours
    assert R.authorized(load_builtin_program("crisis_support")[0].spec, prop)
    c = R.audit("crisis_support", [{"update": prop, "effective": "2030-01-01", "published": "2029-12-01"}])
    assert V(c, "rights") == "VIOLATED" and c["verdict"] == "VIOLATED"


def test_rights_must_be_stated_over_facts():
    p = copy.deepcopy(R.load_profile("crisis_support"))
    p["rights"][0]["when"] = "any_risk"                                  # a name an amendment could redefine
    with pytest.raises(ValueError):
        R.audit("crisis_support", profile=p)


def test_independent_checker(demo, tmp_path):
    out = demo["out"]
    beh = json.load(open(f"{out}/invariance-pharmacy.json"))
    for k, c in demo["audits"].items():
        r = K.check(json.loads(json.dumps(c)), f"{out}/log" if k == "pharmacy_refills" else None,
                    beh if k == "pharmacy_refills" else None)
        assert r["verdict"] == "VERIFIED", (k, r["problems"])


def _reseal(c):
    c["digest"] = "sha256:" + K.sha({k: v for k, v in c.items() if k != "digest"})
    return c


def test_checker_catches_tampering(demo):
    c = json.loads(json.dumps(demo["audits"]["returns"]))
    c["principles"]["non_contradiction"] = {"verdict": "HOLDS", "violations": [], "note": ""}
    c["verdict"] = "INCOMPLETE"
    assert K.check(_reseal(c))["verdict"] == "REJECTED"                  # hiding a contradiction
    c = json.loads(json.dumps(demo["audits"]["crisis_support"]))
    c["profile"]["rights"][2]["requires"][0]["args"]["hours"] = ["<=", 12]
    assert K.check(_reseal(c))["verdict"] == "REJECTED"                  # the verdicts no longer follow
    c = json.loads(json.dumps(demo["audits"]["pharmacy_refills"]))
    c["principles"]["promulgation"] = {"verdict": "HOLDS", "violations": [], "note": ""}
    assert K.check(_reseal(c), f"{demo['out']}/log")["verdict"] == "REJECTED"


def test_checker_imports_nothing_from_contradish():
    import os
    import re
    src = open(os.path.join(os.path.dirname(K.__file__), "law_check.py")).read()
    assert not re.search(r"^\s*(from contradish|import contradish)", src, re.M)
