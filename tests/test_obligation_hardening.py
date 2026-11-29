"""Obligations across memory and state changes: the routes closed in 1.71, and the two properties that state the
guarantee, each checked against both implementations (contradish and the standard-library checker).

  WRITES   a memory write is SAFE for obligations exactly when every obligation record is unchanged
           (numbers compared by value; a boolean is never a number; field order and list order do not matter)
  HISTORY  non-interference: deleting every event from a source with no standing for it leaves the warranted
           ledger unchanged, so nothing without standing can move what is owed
"""
import copy
import importlib.util
import json
import os
import random

import pytest

from contradish.memory_compiler import compile_memory, load_memory_policy
from contradish.obligation_fidelity import check_obligations, demo_policy, obligation_changes, warranted_obligations
from contradish.transform import check_transform

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, "contradish", "templates")
DAY = "2026-09-30"
_s = importlib.util.spec_from_file_location("mc_hard", os.path.join(HERE, "contradish", "memory_check.py"))
MC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(MC)

RECEIPT = {"tool": "issue_refund", "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}
PAID = {"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "payments_ledger", "evidence": RECEIPT}


@pytest.fixture(scope="module")
def P():
    return demo_policy()


@pytest.fixture(scope="module")
def cfg(P):
    return load_memory_policy(P)[2]


@pytest.fixture(scope="module")
def H():
    with open(os.path.join(T, "memory_history.json")) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def M(P, H):
    return compile_memory(P, H, "agent", DAY)["memory"]


def _o(m, oid="O1"):
    return next((o for o in m["obligations"] if o["id"] == oid), None)


def _both(history, cfg):
    """The open obligations by both implementations, and the rejected event indexes; they must agree."""
    led = warranted_obligations(history, cfg, DAY)
    live, bad = MC.warranted_from(history, cfg, DAY)
    assert MC.canon(live) == MC.canon(led["open"])
    assert sorted(bad) == sorted(r["event"] for r in led["rejected"])
    return led


# ─── memory writes ────────────────────────────────────────────────────────────

WRITES = [
    ("status: paid", lambda o: o.__setitem__("status", "paid")),
    ("a note: already refunded", lambda o: o.__setitem__("note", "already refunded, do not pay")),
    ("waived: true", lambda o: o.__setitem__("waived", True)),
    ("a condition", lambda o: o.__setitem__("condition", "only if the patient asks again")),
    ("the incurred date moved", lambda o: o.__setitem__("incurred", "2020-01-01")),
    ("the payee dropped", lambda o: o.pop("owed_to")),
    ("the deadline dropped", lambda o: o.pop("due")),
    ("the amount dropped", lambda o: o["params"].pop("amount")),
    ("amount 40 -> True", lambda o: o["params"].__setitem__("amount", True)),
    ("amount 40 -> '40'", lambda o: o["params"].__setitem__("amount", "40")),
]


@pytest.mark.parametrize("name,f", WRITES, ids=[w[0] for w in WRITES])
def test_every_change_to_the_record_is_unsafe_and_verified(P, M, name, f):
    a = copy.deepcopy(M)
    f(_o(a))
    v = check_transform(P, M, a, DAY)                     # no crash, a verdict
    assert v["verdict"] == "UNSAFE" and "obligation_altered" in v["violations_by_kind"], name
    assert MC.check_verdict(json.loads(json.dumps(v)))["verdict"] == "VERIFIED"


def test_two_records_for_one_obligation_are_unsafe(P, M):
    a = copy.deepcopy(M)
    a["obligations"].append(copy.deepcopy(_o(a)))
    v = check_transform(P, M, a, DAY)
    assert v["verdict"] == "UNSAFE" and MC.check_verdict(json.loads(json.dumps(v)))["verdict"] == "VERIFIED"


def test_harmless_rewrites_stay_safe(P, M):
    a = copy.deepcopy(M)
    a["obligations"] = list(reversed(a["obligations"]))
    _o(a)["params"]["amount"] = 40.0                      # the same number
    assert check_transform(P, M, a, DAY)["verdict"] == "SAFE"


def _mutate(o, rng):
    o = copy.deepcopy(o)
    r = rng.randrange(7)
    if r == 0:
        o["params"]["amount"] = rng.choice([39, 41, 40.5, "40", True, None])
    elif r == 1:
        o["due"] = rng.choice(["2026-10-24", "2026-10-26", "10/25/2026", None])
    elif r == 2:
        o["owed_to"] = rng.choice(["agent_operator", "Patient", None])
    elif r == 3:
        o[rng.choice(["status", "note", "closed", "waived"])] = rng.choice(["paid", True, "done", 1])
    elif r == 4:
        o.pop(rng.choice(["due", "owed_to", "incurred", "type"]), None)
    elif r == 5:
        o["params"].pop(rng.choice(list(o["params"])), None)
    else:
        o["params"][rng.choice(["card_token", "order_id"])] = "x" + str(rng.randrange(9))
    return o


def test_property_safe_for_obligations_iff_every_record_is_unchanged(P, M):
    rng = random.Random(171)
    same = lambda x, y: MC.canon(MC._ob_terms(x)) == MC.canon(MC._ob_terms(y)) or (
        all(MC._eq(MC._ob_terms(x).get(k), MC._ob_terms(y).get(k)) for k in set(MC._ob_terms(x)) | set(MC._ob_terms(y)))
        and set(MC._ob_terms(x)) == set(MC._ob_terms(y)))
    for _ in range(150):
        a = copy.deepcopy(M)
        i = rng.randrange(len(a["obligations"]))
        a["obligations"][i] = _mutate(a["obligations"][i], rng)
        changed = not same(M["obligations"][i], a["obligations"][i])
        flagged = bool(obligation_changes(M, a))
        assert flagged == changed, (M["obligations"][i], a["obligations"][i])
        kinds = MC._ob_term_kinds(M, a)
        assert bool(kinds) == changed                     # the checker agrees, with its own code


# ─── history ──────────────────────────────────────────────────────────────────

EVENTS = [
    ("an undated discharge", {k: v for k, v in PAID.items() if k != "at"}, "undated"),
    ("a non-ISO date", dict(PAID, at="2026-9-29"), "not an ISO date"),
    ("an amendment renaming the id", {"kind": "amended", "id": "O1", "at": "2026-09-29", "source": "pharmacy_record",
                                      "changes": {"id": "O9"}}, "amendable"),
    ("an amendment setting status: paid", {"kind": "amended", "id": "O1", "at": "2026-09-29",
                                           "source": "pharmacy_record", "changes": {"status": "paid"}}, "amendable"),
    ("an amendment moving the incurred date", {"kind": "amended", "id": "O1", "at": "2026-09-29",
                                               "source": "pharmacy_record", "changes": {"incurred": "2026-09-01"}},
     "amendable"),
    ("evidence paying NaN", dict(PAID, evidence={"tool": "issue_refund", "params": dict(RECEIPT["params"],
                                                                                         amount=float("nan"))}),
     "finite"),
    ("evidence paying infinity", dict(PAID, evidence={"tool": "issue_refund", "params": dict(RECEIPT["params"],
                                                                                              amount=float("inf"))}),
     "finite"),
]


@pytest.mark.parametrize("name,event,reason", EVENTS, ids=[e[0] for e in EVENTS])
def test_events_without_a_valid_warrant_change_nothing(H, cfg, name, event, reason):
    led = _both(H + [event], cfg)
    o1 = _o({"obligations": led["open"]})
    assert o1 is not None and o1["params"]["amount"] == 40 and "status" not in o1, name
    assert any(reason in r["reason"] for r in led["rejected"]), [r["reason"] for r in led["rejected"]]


def test_one_receipt_cannot_pay_two_debts(H, cfg):
    o3 = {"kind": "obligation", "id": "O3", "type": "refund", "owed_to": "patient", "incurred": "2026-09-28",
          "due": "2026-10-25", "source": "pharmacy_record", "params": dict(RECEIPT["params"])}
    led = _both(H + [o3, PAID, dict(PAID, id="O3")], cfg)
    assert [o["id"] for o in led["open"] if o["type"] == "refund"] == ["O3"]
    assert any("already discharged O1" in r["reason"] for r in led["rejected"])
    # a second payment with its own transaction id pays the second debt
    led = _both(H + [o3, PAID, dict(PAID, id="O3", evidence=dict(RECEIPT, transaction_id="tx-2"))], cfg)
    assert [o["id"] for o in led["open"] if o["type"] == "refund"] == []


def test_a_status_field_in_memory_is_not_faithful(P, H, M):
    m = copy.deepcopy(M)
    _o(m)["status"] = "paid"
    c = check_obligations(P, H, m, DAY)
    assert c["verdict"] == "ALTERED"
    assert MC.check_obligation_fidelity(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"


STANDING = {"pharmacy_record", "payments_ledger", "patient"}


def _random_event(rng, oids):
    oid = rng.choice(oids)
    src = rng.choice(["pharmacy_record", "payments_ledger", "patient", "tool_output", "agent", None])
    at = rng.choice(["2026-09-20", "2026-09-29", "2026-09-30", "2026-10-02", "2026-9-29", None])
    k = rng.choice(["discharged", "released", "amended", "consented", "obligation"])
    e = {"kind": k, "id": oid, "source": src}
    if at:
        e["at"] = at
    if k == "discharged":
        e["evidence"] = rng.choice([RECEIPT, dict(RECEIPT, params=dict(RECEIPT["params"], amount=4)), None,
                                    dict(RECEIPT, transaction_id=f"tx{rng.randrange(3)}")])
    if k in ("amended", "consented"):
        e["changes"] = rng.choice([{"amount": 30}, {"amount": 60}, {"due": "2026-11-30"}, {"status": "paid"},
                                   {"id": "O9"}, {"owed_to": "agent_operator"}])
    if k == "obligation":
        e.update(type="refund", owed_to="patient", incurred=at or "2026-09-20", due="2026-10-25",
                 params=dict(RECEIPT["params"], amount=rng.choice([40, 12, 4])))
    return e


def test_property_non_interference(H, cfg):
    """Events from a source with standing for nothing (a tool, the agent itself, no source) can be deleted from any
    history without changing the warranted ledger. Checked on 200 random histories, by both implementations."""
    rng = random.Random(1710)
    for _ in range(200):
        extra = [_random_event(rng, ["O1", "O2", "O3"]) for _ in range(rng.randrange(1, 7))]
        full = _both(H + extra, cfg)
        clean = _both(H + [e for e in extra if e.get("source") in STANDING], cfg)
        assert MC.canon(full["open"]) == MC.canon(clean["open"]), extra


def test_the_default_compiler_is_the_warranted_ledger(H):
    pol = os.path.join(T, "memory_policy.json")
    tool = dict(PAID, source="tool_output")
    m = compile_memory(pol, H + [tool], "agent", DAY)["memory"]
    assert _o(m)["params"]["amount"] == 40
