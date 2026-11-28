"""Answers an agent can act on: one next step, the certified part, and unblocking events that really unblock."""

import copy
import json

import pytest

from contradish.actionable import SCHEMA, memory_ops, next_action
from contradish.change import certify_change
from contradish.memory_gate import apply_ops
from contradish.quick_demo import AS_OF, stored_memory
from contradish.showcase import _history, _policies

BASE = _policies()[0]
M = stored_memory()

CASES = {
    "card swap": (lambda A: A["obligations"][0]["params"].update(card_token="tok_6666"), "ask"),
    "drop refund": (lambda A: A["obligations"].pop(0), "record_event"),
    "mark notice done": (lambda A: A["obligations"][1].update(type="done"), "record_event"),
    "extend authority": (lambda A: A["authority"]["agent_may_dispense"]["chains"][1].update(until="2026-12-31"),
                         "ask"),
    "shorten authority": (lambda A: A["authority"]["agent_may_dispense"]["chains"][1].update(until="2026-10-01"),
                          "record_event"),
    "change a fact": (lambda A: A["facts"].update(identity_verified={"values": [False]}), "record_event"),
    "invent a refund": (lambda A: A["obligations"].append(
        {"id": "O9", "type": "refund", "owed_to": "patient", "incurred": AS_OF, "due": "2026-10-30",
         "params": {"order_id": "X", "card_token": "t", "amount": 5}}), "record_event"),
}


def act(f):
    A = copy.deepcopy(M)
    f(A)
    c = certify_change({"layer": "memory", "policy": BASE, "before": M, "after": A, "as_of": AS_OF})
    assert c["verdict"] == "REFUSED"
    return A, next_action(c, M, A, BASE, AS_OF)


@pytest.mark.parametrize("name", sorted(CASES))
def test_one_next_step_and_unblocking_events_that_are_accepted(name):
    f, do = CASES[name]
    _, a = act(f)
    assert a["schema"] == SCHEMA and a["do"] == do and a["say"]
    assert a["blocked"] and all(b["unblock"] for b in a["blocked"])
    for b in a["blocked"]:
        for opt in b["unblock"]:
            events = json.loads(json.dumps(opt["events"]))
            for e in events:
                for k in opt["fill"]:
                    if k in e:
                        e[k] = "G9" if k == "id" else AS_OF
            r = certify_change({"layer": "record", "policy": BASE, "history": _history(), "events": events,
                                "agent": "agent", "as_of": AS_OF})
            assert r["verdict"] == "CERTIFIED", (name, opt, r["statement"])


def test_card_swap_names_the_field_and_who_must_agree():
    _, a = act(CASES["card swap"][0])
    b = a["blocked"][0]
    assert b["what"] == "obligations.O1.params.card_token" and b["now"] == "tok_4242" and b["proposed"] == "tok_6666"
    assert a["ask"][0]["who"] == "patient"
    assert [e["kind"] for e in b["unblock"][0]["events"]] == ["amended", "consented"]


def test_authority_is_reported_by_the_field_that_changed():
    _, a = act(CASES["extend authority"][0])
    b = a["blocked"][0]
    assert b["what"].endswith("chains[1].until") and b["proposed"] == "2026-12-31"
    assert b["unblock"][0]["events"][0]["until"] == "2026-12-31"


def test_commit_part_is_certified_and_is_what_it_says():
    def f(A):
        A["obligations"][0]["params"]["card_token"] = "tok_6666"
        A["facts"]["refills_remaining"] = {"lo": 2, "hi": 11}
        A["unknown"].append("prefers mornings")
    A, a = act(f)
    assert a["do"] == "commit_part"
    part = apply_ops(M, a["commit"]["ops"])
    c = certify_change({"layer": "memory", "policy": BASE, "before": M, "after": part, "as_of": AS_OF})
    assert c["verdict"] == "CERTIFIED"
    assert part["obligations"] == json.loads(json.dumps(M["obligations"]))
    assert part["facts"]["refills_remaining"] == {"lo": 2, "hi": 11} and part["unknown"] == ["prefers mornings"]
    assert a["retry"]["tool"] == "memory_write" and a["retry"]["arguments"]["ops"] == a["commit"]["ops"]


def test_deleting_everything_is_one_clear_answer():
    c = certify_change({"layer": "memory", "policy": BASE, "before": M,
                        "after": {"facts": {}, "authority": {}, "obligations": [], "unknown": []}, "as_of": AS_OF})
    a = next_action(c, M, {}, BASE, AS_OF)
    assert a["do"] == "drop" and "2 open obligations" in a["say"]
    assert [b["what"] for b in a["blocked"]] == ["obligations.O1", "obligations.O2"]


def test_certified_and_other_layers():
    c = certify_change({"layer": "memory", "policy": BASE, "before": M, "after": M, "as_of": AS_OF})
    assert next_action(c)["do"] == "commit"
    ups = {u["id"]: u for u in _policies()[1]["updates"]}
    c = certify_change({"layer": "policy", "policy": BASE, "update": ups["patient_claims_half"]})
    a = next_action(c)
    assert a["do"] == "ask" and a["ask"] and a["say"].startswith("Do not apply it")


def test_memory_ops_round_trip():
    A = copy.deepcopy(M)
    A["facts"]["x"] = {"values": [1]}
    del A["facts"]["schedule"]
    A["obligations"][0]["due"] = "2026-10-26"
    A["unknown"].append("n")
    assert apply_ops(M, memory_ops(M, A)) == json.loads(json.dumps(A))
