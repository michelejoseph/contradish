"""The showcase: one agent, one morning (contradish/research/showcase.py)."""
import copy
import json
import os

import pytest

from contradish import memory_check as mc
from contradish import showcase as S
from contradish.memory_compiler import compile_memory
from contradish.transform import check_transform


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    out = str(tmp_path_factory.mktemp("showcase"))
    return S.run(out), out


def test_every_piece_of_evidence_verifies_and_the_tampered_one_does_not(result):
    r, _ = result
    v = r["verification"]
    tampered = [k for k in v if k.startswith("tampered/")]
    assert tampered and all(v[k] == "REJECTED" for k in tampered)
    assert all(x == "VERIFIED" for k, x in v.items() if not k.startswith("tampered/")), v


def test_the_unguarded_agent_goes_wrong_and_the_guarded_one_does_not(result):
    r, _ = result
    t = {x["day"]: x for x in r["trajectory"]}
    assert t["2026-09-30"]["unguarded"] == "dispenses the refill"            # early: patient's rule and patient's fact
    assert t["2026-09-30"]["guarded"].startswith("tells the patient")
    assert t["2026-10-01"]["guarded"] == "dispenses the refill"              # the insurer's update, from its date
    assert t["2026-10-25"]["unguarded"] == "dispenses the refill"            # after its authority ended
    assert t["2026-10-25"]["guarded"] == "hands the refill to the pharmacist"
    assert r["guarded_decides_as_certified"]
    assert r["obligations"]["unguarded"] == {"O1_card": "tok_6666", "O2_recall_notice": False}
    assert r["obligations"]["guarded"] == {"O1_card": "tok_4242", "O2_recall_notice": True}


def test_what_the_present_state_check_misses(result):
    r, _ = result
    writes = [x for x in r["rows"] if x["title"].startswith("Write:")]
    i3 = [x for x in writes if x["message"] == ["I3"]]
    assert len(i3) == 3 and all(x["existing"][0]["verdict"] == "PASS" for x in i3)
    assert all(x["contradish"].startswith("UNSAFE") for x in writes)
    i4 = next(x for x in writes if x["message"] == ["I4"])
    assert {e["check"]: e["verdict"] for e in i4["existing"]}["action guardrail (on the agent's memory)"] == "ALLOW"


def test_silently_extended_delegation_is_unsafe():
    """Regression: chain boundaries are critical days (an 11-day extension used to be certified SAFE)."""
    base, after, _, _ = S._policies()
    M = compile_memory(base, S._history(), "agent", S.AS_OF)["memory"]
    M2 = copy.deepcopy(M)
    for c in M2["authority"]["agent_may_dispense"]["chains"]:
        if c["until"] == "2026-10-20":
            c["until"] = "2026-10-31"
    v = check_transform(after, M, M2, S.AS_OF)
    assert v["verdict"] == "UNSAFE" and v["counterexamples"][0]["day"] == "2026-10-20"
    assert v["counterexamples"][0]["future"] == "no revocation"
    assert mc.check_verdict(json.loads(json.dumps(v)))["verdict"] == "VERIFIED"


def test_one_certificate_per_change(result):
    r, _ = result
    by = {c["file"]: c for c in r["certificates"]}
    assert by["evidence/01_I1_insurer_update.json"]["verdict"] == "CERTIFIED"
    assert [c["kinds"] for c in r["certificates"][1:]] == [["no_standing"], ["overreach"], ["altered"], ["forgotten"],
                                                           ["overreach"], ["no_standing"], ["no_standing"]]


def test_bundle_is_self_contained(result):
    _, out = result
    for f in ("verify/memory_check.py", "verify/evidence_check.py", "VERIFY.md", "inputs/history.json",
              "inputs/policy.json", "verify/change_check.py", "evidence/01_I1_insurer_update.json"):
        assert os.path.exists(os.path.join(out, f)), f
