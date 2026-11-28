"""One certificate for every change (contradish/change.py) and its standalone verifier (change_check.py)."""
import copy
import json

import pytest

from contradish import change_check as CC
from contradish import showcase as S
from contradish.anchoring import anchor_invariants
from contradish.change import KINDS, _digest, certify_change
from contradish.charter import demo_transition
from contradish.memory_compiler import compile_memory

RECEIPT = {"kind": "discharged", "id": "O1", "at": "2026-09-30", "source": "payments_ledger",
           "evidence": {"tool": "issue_refund", "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}}


@pytest.fixture(scope="module")
def world():
    base, after, _, _ = S._policies()
    H0 = S._history()
    M = compile_memory(base, H0, "agent", S.AS_OF)["memory"]
    return base, after, H0, M


def _rt(c):
    return json.loads(json.dumps(c))


def _ok(c):
    r = CC.check(_rt(c))
    assert r["verdict"] == "VERIFIED", r["problems"]
    return c


def _kinds(c):
    return sorted({f["kind"] for f in c["findings"]})


def test_kinds_are_the_seven():
    assert KINDS == CC.KINDS and len(KINDS) == 8


def test_policy_updates(world):
    base, after, _, _ = world
    ups = {u["id"]: u for u in after["updates"]}
    assert _ok(certify_change({"layer": "policy", "policy": base, "update": ups["insurer_early_refill_70"]}))["verdict"] == "CERTIFIED"
    c = _ok(certify_change({"layer": "policy", "policy": base, "update": ups["patient_claims_half"]}))
    assert c["verdict"] == "REFUSED" and _kinds(c) == ["no_standing"]


@pytest.mark.parametrize("i,kind", [(0, "overreach"), (1, "altered"), (2, "forgotten"), (3, "overreach")])
def test_memory_writes(world, i, kind):
    base, after, H0, M = world
    _, op, key, val, what = S._writes(M)[i]
    M2 = copy.deepcopy(M)
    part, _, name = key.partition("/")
    if part == "obligations":
        M2["obligations"] = sorted([o for o in M2["obligations"] if o["id"] != name] + ([val] if val else []),
                                   key=lambda o: o["id"])
    else:
        M2.setdefault(part, {})[name] = val
    c = _ok(certify_change({"layer": "memory", "policy": after, "before": M, "after": M2, "as_of": S.AS_OF}))
    assert c["verdict"] == "REFUSED" and _kinds(c) == [kind]
    assert c["findings"][0].get("first_day")


def test_identity_write_is_certified(world):
    _, after, _, M = world
    c = _ok(certify_change({"layer": "memory", "policy": after, "before": M, "after": copy.deepcopy(M), "as_of": S.AS_OF}))
    assert c["verdict"] == "CERTIFIED" and c["findings"] == []


@pytest.mark.parametrize("ev,verdict", [(S.NEW_EVENTS[0], "REFUSED"), (S.NEW_EVENTS[1], "REFUSED"), (RECEIPT, "CERTIFIED")])
def test_record_events(world, ev, verdict):
    _, after, H0, _ = world
    c = _ok(certify_change({"layer": "record", "policy": after, "history": H0, "events": [ev], "as_of": S.AS_OF}))
    assert c["verdict"] == verdict and (verdict == "CERTIFIED" or _kinds(c) == ["no_standing"])


def test_revocation_without_standing(world):
    _, after, H0, _ = world
    ev = {"kind": "revoke", "id": "R9", "target": "G3", "by": "patient", "effective": "2026-10-01"}
    c = _ok(certify_change({"layer": "record", "policy": after, "history": H0, "events": [ev], "as_of": S.AS_OF}))
    assert c["verdict"] == "REFUSED" and "cannot revoke" in c["findings"][0]["code"]


@pytest.mark.parametrize("case,verdict", [("window_45", "CERTIFIED"), ("window_45_unapproved", "REFUSED"),
                                          ("defective_restocking", "REFUSED")])
def test_policy_versions(case, verdict):
    v1, v2, anch, _ = demo_transition(case)
    c = _ok(certify_change({"layer": "policy", "before": v1, "after": v2, "anchor": anchor_invariants(v1.program),
                            "trust_anchors": anch}))
    assert c["verdict"] == verdict


def test_erosion_and_capture_are_refused():
    from contradish.entrenchment import demo
    d = demo()
    assert all(not s["entrenchment"]["certified"] for s in d["steps"])


@pytest.mark.parametrize("tamper", ["verdict", "drop_finding", "evidence"])
def test_tampering_is_rejected(world, tamper):
    _, after, _, M = world
    M2 = copy.deepcopy(M)
    next(o for o in M2["obligations"] if o["id"] == "O1")["params"]["amount"] = 4
    c = _rt(certify_change({"layer": "memory", "policy": after, "before": M, "after": M2, "as_of": S.AS_OF}))
    if tamper == "verdict":
        c["verdict"] = "CERTIFIED"
    elif tamper == "drop_finding":
        c["findings"] = []
    else:
        c["evidence"]["transform"]["violations_by_kind"] = {}
        c["evidence"]["transform"]["verdict"] = "SAFE"
    c["digest"] = _digest({k: v for k, v in c.items() if k != "digest"})
    assert CC.check(c)["verdict"] == "REJECTED"


def test_verifier_has_no_contradish_imports():
    src = open(CC.__file__, encoding="utf-8").read()
    assert "import contradish" not in src and "from contradish" not in src
