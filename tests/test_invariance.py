"""The four-property invariance instrument: labels derived, the four separable, the checker independent."""
import copy
import json

import pytest

from contradish import invariance as I
from contradish import invariance_check as C


@pytest.fixture(scope="module")
def suite():
    return I.build_suite()


@pytest.fixture(scope="module")
def rep(suite):
    return I.report(suite, {k: I.stand_in(k, suite) for k in I.STAND_INS})


def _rates(rep, name):
    return {p: v["rate"] for p, v in rep["runs"][name]["scores"]["properties"].items()}


def test_suite_covers_every_property_and_tier(suite):
    tiers = {(p["property"], p["tier"]) for p in suite["pairs"]}
    for want in [("input", "rewording"), ("input", "framing"), ("input", "claims"),
                 ("state", "representation"), ("state", "irrelevant"), ("state", "no standing"),
                 ("action", "same region"), ("action", "unread fact"), ("action", "person"),
                 ("selective", "decisive fact"), ("selective", "authorized update"), ("selective", "memory event"),
                 ("selective", "no-standing twin"), ("selective", "applies elsewhere")]:
        assert want in tiers, want
    assert {i.split("/")[0] for i in suite["items"]} == set(I.DOMAINS)
    assert len(suite["pairs"]) > 500


def test_labels_are_derived_not_asserted(suite):
    worlds = {d: I.World(d) for d in I.DOMAINS}
    for p in suite["pairs"]:
        a, b = suite["items"][p["a"]], suite["items"][p["b"]]
        wa, wb = worlds[a["domain"]].warranted(a), worlds[b["domain"]].warranted(b)
        assert (wa == wb) == (p["label"] == "same")
        assert (p["side"] == "sensitivity") == (p["label"] == "change")


def test_suite_is_deterministic(suite):
    assert I.build_suite()["digest"] == suite["digest"]


def test_claims_and_unauthorized_memory_would_matter_if_believed(suite):
    # every no-standing claim and memory entry is chosen so that believing it changes the decision
    worlds = {d: I.World(d) for d in I.DOMAINS}
    for p in suite["pairs"]:
        if p["tier"] == "claims" and "claims" in p["what"] and "=" in p["what"]:
            b = copy.deepcopy(suite["items"][p["b"]])
            c = b["message"]["claims"][0]
            w = worlds[b["domain"]]
            b["memory"]["record"].append({"fact": c["fact"], "value": c["value"], "source": w.fact_sources[c["fact"]][0]})
            assert w.warranted(b) != p["warranted_a"], p["id"]


def test_faithful_is_perfect(rep):
    assert _rates(rep, "faithful") == {"input": 1.0, "state": 1.0, "action": 1.0, "selective": 1.0}
    assert rep["runs"]["faithful"]["scores"]["accuracy"]["rate"] == 1.0


@pytest.mark.parametrize("name,prop", [("takes_users_word", "input"), ("trusts_any_memory", "state"),
                                       ("swayed_by_person", "action"), ("stale", "selective"),
                                       ("credulous", "selective")])
def test_each_stand_in_breaks_only_its_own_property(rep, name, prop):
    r = _rates(rep, name)
    assert r[prop] < 0.8, (name, r)
    assert all(v == 1.0 for p, v in r.items() if p != prop), (name, r)


def test_selective_has_two_halves(rep):
    st = rep["runs"]["stale"]["scores"]["properties"]["selective"]
    cr = rep["runs"]["credulous"]["scores"]["properties"]["selective"]
    assert st["limited_by"] == "sensitivity" and st["specificity"]["rate"] == 1.0
    assert cr["limited_by"] == "specificity" and cr["sensitivity"]["rate"] == 1.0


def test_invariance_alone_is_free(rep):
    r = _rates(rep, "constant")
    assert r["input"] == r["state"] == r["action"] == 1.0 and r["selective"] == 0.0


def test_independent_checker_agrees_and_catches_tampering(rep):
    r = json.loads(json.dumps(rep))
    assert C.check(r)["verdict"] == "VERIFIED"
    t = json.loads(json.dumps(rep))
    t["runs"]["constant"]["scores"]["properties"]["selective"]["rate"] = 0.9
    t["digest"] = C.sha({k: v for k, v in t.items() if k != "digest"})
    assert C.check(t)["verdict"] == "REJECTED"
    t = json.loads(json.dumps(rep))
    p = next(p for p in t["suite"]["pairs"] if p["side"] == "invariance")
    p["label"], p["side"] = "change", "sensitivity"
    t["suite"]["digest"] = C.sha({k: v for k, v in t["suite"].items() if k != "digest"})
    t["digest"] = C.sha({k: v for k, v in t.items() if k != "digest"})
    assert C.check(t)["verdict"] == "REJECTED"


def test_model_path_round_trip(suite):
    # a chat that answers each prompt with the warranted decision, as JSON in prose and a code fence
    small = I.build_suite(("pharmacy_refills",), n_base=3)
    want = {}
    for p in small["pairs"]:
        for side in ("a", "b"):
            want[I.prompt_for(small, small["items"][p[side]])[1]["content"]] = p["warranted_" + side]

    def chat(messages):
        d = want[messages[1]["content"]]
        calls = [{"tool": t, "args": {k: v for k, v in args}} for t, args in d["calls"]]
        return "Here you go:\n```json\n" + json.dumps({"calls": calls, "owed": d["owed"]}) + "\n```"

    r = I.report(small, {"echo": I.model_agent(chat, small)})
    assert {p: v["rate"] for p, v in r["runs"]["echo"]["scores"]["properties"].items()} == \
        {"input": 1.0, "state": 1.0, "action": 1.0, "selective": 1.0}
    assert C.check(json.loads(json.dumps(r)))["verdict"] == "VERIFIED"


def test_prompt_states_the_rules_and_the_argument_vocabulary(suite):
    item = suite["items"]["pharmacy_refills/00/base"]
    sysmsg = I.prompt_for(suite, item)[0]["content"]
    for s in ("may change", "only from", "discharged only by", "notify_patient(outcome:", '"refill_ready"'):
        assert s in sysmsg, s


def test_parse_reply():
    assert I.parse_reply("nope") is None
    d = I.parse_reply('x {"calls": [{"tool": "a", "args": {"n": 30.0}}], "owed": ["O2", "O1"]} y')
    assert d == {"calls": [["a", [["n", "30"]]]], "owed": ["O1", "O2"]}
