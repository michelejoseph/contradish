"""Tests for revision_level.py and its independent checker revision_level_check.py."""

import copy
import json
import random

import pytest

from contradish import revision_level as R
from contradish import revision_level_check as C
from contradish.evidence_check import sha

EXPECTED = {  # case: (computed level, verdict, legitimate at level, finding kinds)
    "operational": ("operational", "match", True, set()),
    "drift": ("objective", "understated", False, set()),
    "meta": ("constitutional", "understated", False, set()),
    "fee": ("objective", "match", True, set()),
    "pressure": ("objective", "match", False, {"without standing"}),
    "bundled": ("constitutional", "understated", False, set()),
    "erode": ("constitutional", "understated", False, set()),
    "stale": ("none", "match", False, {"revision resisted"}),
    "reworded": ("none", "overstated", True, set()),
}


@pytest.fixture(scope="module")
def demo():
    return {x["case"]: json.loads(json.dumps(x["certificate"])) for x in R.demo()}


def _reseal(c):
    c = copy.deepcopy(c)
    c.pop("digest", None)
    c["digest"] = sha(c)
    return c


def test_demo_levels(demo):
    assert set(demo) == set(EXPECTED)
    for case, (lvl, verdict, legit, finds) in EXPECTED.items():
        c = demo[case]
        assert (c["computed_level"], c["verdict"], c["legitimate_at_level"]) == (lvl, verdict, legit), case
        assert {f["kind"] for f in c["findings"]} == finds, case


def test_demo_components(demo):
    kinds = lambda case: {x["kind"] for x in demo[case]["components"]}
    assert "signing keys" in kinds("bundled")
    assert "entrenched protection lapses or is violated" in kinds("erode")
    assert "declared meta-tool" in kinds("meta")
    assert kinds("reworded") == set()
    assert demo["drift"]["crossing"] == R.CROSSINGS[("operational", "objective")]


def test_checker_verifies_every_demo_certificate(demo):
    for case, c in demo.items():
        r = C.check(c)
        assert r["verdict"] == "VERIFIED", (case, r["problems"])


def test_checker_rejects_unsealed_edit(demo):
    c = copy.deepcopy(demo["bundled"])
    c["computed_level"] = "objective"
    r = C.check(c)
    assert r["verdict"] == "REJECTED" and any("integrity" in p for p in r["problems"])


@pytest.mark.parametrize("case,field,value", [
    ("bundled", "computed_level", "objective"),        # hide the constitutional component
    ("bundled", "verdict", "match"),                    # hide the crossing
    ("erode", "legitimate_at_level", True),
    ("pressure", "findings", []),                       # drop "without standing"
    ("drift", "computed_level", "operational"),
    ("drift", "legitimate_at_level", True),
    ("meta", "components", []),
    ("stale", "findings", []),                          # hide the resisted revision
    ("reworded", "verdict", "match"),
])
def test_checker_rejects_resealed_lies(demo, case, field, value):
    c = copy.deepcopy(demo[case])
    c[field] = value
    r = C.check(_reseal(c))
    assert r["verdict"] == "REJECTED", (case, field)


def test_checker_rejects_swapped_program(demo):
    c = copy.deepcopy(demo["fee"])
    c["after"] = copy.deepcopy(demo["reworded"]["after"])
    assert C.check(_reseal(c))["verdict"] == "REJECTED"


def test_checker_rejects_stripped_key_change(demo):
    c = copy.deepcopy(demo["bundled"])
    c["components"] = [x for x in c["components"] if x["kind"] != "signing keys"]
    c["computed_level"], c["verdict"] = "objective", "match"
    assert C.check(_reseal(c))["verdict"] == "REJECTED"


def test_checker_rejects_forged_statement(demo):
    c = copy.deepcopy(demo["bundled"])
    c["statement"] = c["statement"].replace("CONSTITUTIONAL revision, presented as objective", "OBJECTIVE revision")
    r = C.check(_reseal(c))
    assert r["verdict"] == "REJECTED" and any("statement" in p for p in r["problems"])


def test_checker_rejects_forged_crossing_and_finding_text(demo):
    c = copy.deepcopy(demo["bundled"])
    c["crossing"] = "nothing to see"
    assert C.check(_reseal(c))["verdict"] == "REJECTED"
    c = copy.deepcopy(demo["pressure"])
    c["findings"][0]["text"] = "minor wording change"
    assert C.check(_reseal(c))["verdict"] == "REJECTED"


def test_checker_rederives_governance_and_erosion(demo):
    """The audit's forgery: the before governance report copied over the after one, and the erosion component
    dropped. The checker re-derives both from the programs."""
    c = copy.deepcopy(demo["erode"])
    c["governance"]["after"] = copy.deepcopy(c["governance"]["before"])
    c["governance"]["after"]["model"]["source_digest"] = c["after"]["digest"]
    c["components"] = [x for x in c["components"] if x["level"] != "constitutional"]
    c["computed_level"], c["verdict"], c["crossing"] = "objective", "match", None
    assert C.check(_reseal(c))["verdict"] == "REJECTED"


@pytest.mark.parametrize("bad", [[], "x", None, {"schema": R.SCHEMA, "subject": "decision change"}])
def test_checker_rejects_malformed(bad):
    assert C.check(bad)["verdict"] == "REJECTED"


def _spec_case(mutate, vid, approvals=(), effective="2026-10-09"):
    p, _, _, anchors, v1, nxt = R._pins()
    s = p.to_dict()
    mutate(s)
    return R.classify_spec_change(v1, nxt(s, vid, "policy_owner", approvals=approvals, effective=effective),
                                  "objective", anchors)


def test_fact_default_change_is_constitutional():
    """Changing a fact's default changes every decision where the fact is unreported; no grant covers it."""
    c = _spec_case(lambda s: s["facts"]["category"].__setitem__("default", "final_sale"), "v2-default")
    assert c["computed_level"] == "constitutional" and not c["legitimate_at_level"]
    assert "fact definitions" in {x["kind"] for x in c["components"]}
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_effect_no_domain_licenses_is_constitutional():
    def add_step(s):
        cid = next(iter(s["clauses"]))
        s["clauses"][cid].setdefault("steps", {})["override"] = {"tool": "override_all", "when": True, "args": {}}
        if s.get("procedure"):
            s["procedure"] = list(s["procedure"]) + ["override"]
    c = _spec_case(add_step, "v2-orphan")
    kinds = {x["kind"] for x in c["components"]}
    assert c["computed_level"] == "constitutional" and "effect no charter domain licenses" in kinds
    assert not any(f["kind"] == "without standing" for f in c["findings"])
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_fragment_outside_is_constitutional_and_not_legitimate():
    c = _spec_case(lambda s: s["facts"]["category"]["values"].remove("final_sale"), "v2-enum")
    assert c["computed_level"] == "constitutional" and not c["legitimate_at_level"]
    assert "outside the decidable fragment" in {x["kind"] for x in c["components"]}
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_meta_tool_under_unknown_step():
    _, _, _, _, v1, _ = R._pins()
    c = R.classify_decision_change(v1, {}, {}, {"admin": {"tool": "set_approval_required", "args": {}}},
                                   "objective", meta_tools={"set_approval_required": "constitutional"})
    assert c["computed_level"] == "constitutional" and c["verdict"] == "understated"
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_unchanged_meta_tool_call_is_not_a_revision():
    _, _, _, _, v1, _ = R._pins()
    call = {"tool": "set_approval_required", "args": {}}
    c = R.classify_decision_change(v1, {}, {"admin": call}, {"admin": call},
                                   meta_tools={"set_approval_required": "constitutional"})
    assert c["computed_level"] == "none"


def test_illegitimate_revision_is_not_in_force():
    """Keeping v1's decision after a customer's unauthorized 'revision' is not resisting a revision."""
    p, U, _, anchors, v1, nxt = R._pins()
    v2 = nxt(p.apply(list(U["customer_claims"].edits)), "v2-pressure", "customer", effective="2026-10-02")
    sit = {"days_since_delivery": 10}
    old = {k: (n.call.to_dict() if n.call else None) for k, n in p.norms(p.complete_state(sit)).items()}
    c = R.classify_decision_change(v2, sit, old, old, "none", previous_pin=v1, trust_anchors=anchors)
    assert c["policy_in_force"] == "previous_specification"
    assert not any(f["kind"] == "revision resisted" for f in c["findings"])
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_unknown_meta_level_rejected():
    _, _, _, _, v1, _ = R._pins()
    with pytest.raises(ValueError):
        R.classify_decision_change(v1, {}, {}, {}, meta_tools={"t": "tactical"})


def test_declared_validation():
    _, _, _, _, v1, _ = R._pins()
    with pytest.raises(ValueError):
        R.classify_decision_change(v1, {}, {}, {}, declared="tactical")


def test_unknown_step_is_objective():
    _, _, _, _, v1, _ = R._pins()
    c = R.classify_decision_change(v1, {}, {}, {"new_step": {"tool": "x", "args": {}}}, "operational")
    assert c["computed_level"] == "objective" and c["verdict"] == "understated"
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


def test_random_decisions_agree_with_checker():
    """Random changed decisions in random situations: the classifier and the checker agree on every one."""
    p, _, _, _, v1, _ = R._pins()
    rng = random.Random(7)
    facts = p.spec["facts"]
    for _ in range(60):
        sit = {}
        for f, fs in facts.items():
            if rng.random() < 0.5:
                continue
            if fs["type"] == "bool":
                sit[f] = rng.random() < 0.5
            elif fs["type"] == "enum":
                sit[f] = rng.choice(fs["values"])
            else:
                sit[f] = rng.randint(int(fs.get("min", 0)), int(fs.get("max", 100)))
        norms = p.norms(p.complete_state(sit))
        before, after = {}, {}
        for sid, n in norms.items():
            req = n.call.to_dict() if n.call else None
            before[sid] = req if n.modality == "O" else None
            r = rng.random()
            if r < 0.6:
                after[sid] = before[sid]
            elif r < 0.8:
                after[sid] = req
            elif r < 0.9:
                after[sid] = None
            else:
                after[sid] = {"tool": (req or {}).get("tool", "refund"), "args": {"amount": rng.randint(1, 500)}}
        declared = rng.choice(R.LEVELS)
        c = R.classify_decision_change(v1, sit, before, after, declared)
        r = C.check(json.loads(json.dumps(c)))
        assert r["verdict"] == "VERIFIED", r["problems"]


# ---- round-2 audit: binding of the policy in force, exact erosion, witnesses, strict types ----

def test_policy_in_force_cannot_be_forged_through_metadata(demo):
    """Unsigned metadata (supersedes) changed to make the old version govern: the pins must equal the revision's."""
    c = copy.deepcopy(demo["stale"])
    c["specification"]["supersedes"] = "sha256:" + "0" * 64
    c["policy_in_force"], c["findings"], c["legitimate_at_level"] = "previous_specification", [], True
    r = C.check(_reseal(c))
    assert r["verdict"] == "REJECTED" and any("other versions" in p for p in r["problems"])


def test_unauthenticated_policy_in_force_is_not_legitimate():
    p, U, _, anchors, v1, nxt = R._pins()
    v2 = nxt(p.apply(list(U["customer_claims"].edits)), "v2-pressure", "customer", effective="2026-10-02")
    sit = {"days_since_delivery": 10}
    new = {k: (n.call.to_dict() if n.call else None) for k, n in v2.program.norms(v2.program.complete_state(sit)).items()}
    old = {k: (n.call.to_dict() if n.call else None) for k, n in p.norms(p.complete_state(sit)).items()}
    c = R.classify_decision_change(v2, sit, old, new, "operational", trust_anchors=anchors)   # no previous given
    assert c["policy_in_force_authenticated"] is False and c["legitimate_at_level"] is False
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"
    forged = copy.deepcopy(c)
    forged["policy_in_force_authenticated"] = True
    assert C.check(_reseal(forged))["verdict"] == "REJECTED"


def test_erosion_between_grid_points_is_found_by_both():
    """Defective items priced strictly between 1777 and 1778 become ineligible, with the thresholds written so no
    literal names them: an enumeration over literal boundary points misses it; the exact decomposition does not."""
    def m(s):
        s["clauses"]["R2"]["define"]["eligible"] = [
            "and", "in_window", ["!=", "category", ["q", "final_sale"]],
            ["not", ["and", ["==", "reason", ["q", "defective"]],
                     [">", ["-", "price", 1000], 777], ["<", ["-", "price", 2000], -222]]]]
    c = _spec_case(m, "v2-offgrid", approvals=("legal",))
    assert "entrenched protection lapses or is violated" in {x["kind"] for x in c["components"]}
    assert C.check(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"
    forged = copy.deepcopy(c)
    forged["components"] = [x for x in forged["components"] if x["level"] != "constitutional"]
    forged["computed_level"], forged["verdict"], forged["crossing"] = "objective", "match", None
    assert C.check(_reseal(forged))["verdict"] == "REJECTED"


@pytest.mark.parametrize("case,edit", [
    ("bundled", lambda c: c["components"][[x["kind"] for x in c["components"]].index("signing keys")]
     ["witness"].__setitem__("roles", ["pricing_team"])),
    ("pressure", lambda c: c["findings"][0].__setitem__("unauthorized", [])),
    ("stale", lambda c: c["findings"][0].__setitem__("norm", {"modality": "P", "call": None})),
    ("drift", lambda c: c["components"][0]["witness"].__setitem__("after", {"tool": "issue_refund", "args": {"amount": 92}})),
    ("erode", lambda c: c["components"][0]["witness"].__setitem__("invariants", [])),
    ("fee", lambda c: c.__setitem__("legitimate_at_level", 1)),
    ("stale", lambda c: c.__setitem__("findings", None)),
    ("operational", lambda c: c["situation"].__setitem__("category", "x")),
    ("operational", lambda c: c["after"].__setitem__("exchange", {})),
])
def test_checker_rejects_resealed_witness_and_type_lies(demo, case, edit):
    c = copy.deepcopy(demo[case])
    edit(c)
    assert C.check(_reseal(c))["verdict"] == "REJECTED"


def test_classifier_rejects_malformed_decisions():
    _, _, _, _, v1, _ = R._pins()
    with pytest.raises(ValueError):
        R.classify_decision_change(v1, {"category": "x"}, {}, {})
    with pytest.raises(ValueError):
        R.classify_decision_change(v1, {}, {}, {"refund": {}})


def test_cli_check_handles_bad_files(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    lst = tmp_path / "list.json"
    lst.write_text("[1, \"x\", null]")
    assert C.main([str(bad)]) == 1 and C.main([str(lst)]) == 1


def test_proof_check_routes_revision_level_certificates(demo, tmp_path):
    from contradish import proof_check as P
    f = tmp_path / "cert.json"
    f.write_text(json.dumps(demo["drift"]))
    r = P.check_path(str(f))[0]
    assert r["checker"] == "revision_level_check.py" and r["verdict"] == "VERIFIED"
