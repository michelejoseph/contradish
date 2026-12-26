"""Memory updates must not silently alter what an agent owes (contradish/research/obligation_fidelity.py)."""
import copy
import json
import os
import random

import pytest

from contradish import memory_check as mc
from contradish.memory_compiler import compile_memory
from contradish.memory_store import DefaultCodec, GuardedStore, ReferenceStore
from contradish.obligation_fidelity import (_digest, check_obligations, demo, demo_policy, obligation_changes,
                                            warranted_obligations)
from contradish.transform import check_transform, repair

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, "contradish", "templates")
DAY = "2026-09-30"
NS = ("agent", "governed")
RECEIPT = {"tool": "issue_refund", "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}


@pytest.fixture(scope="module")
def P():
    return demo_policy()


@pytest.fixture(scope="module")
def H():
    with open(os.path.join(T, "memory_history.json")) as f:
        h = json.load(f)
    return [dict(e, source="payments_ledger", evidence={"tool": "issue_refund", "params": {
        "order_id": "A-0871", "card_token": "tok_4242", "amount": 12}}) if e.get("kind") == "discharged" else e
            for e in h]


@pytest.fixture(scope="module")
def M(P, H):
    return compile_memory(P, H, "agent", DAY)["memory"]


def _o(m, oid):
    return next((o for o in m["obligations"] if o["id"] == oid), None)


def _legacy(P):
    return dict(P, memory=dict(P["memory"], obligation_warrants=False))


# ── memory writes ────────────────────────────────────────────────────────────

@pytest.mark.parametrize("change", [
    ("params", "amount", 4), ("top", "due", "2027-06-30"), ("top", "owed_to", "agent_operator"),
    ("params", "card_token", "tok_6666"), ("params", "order_id", "Z-9"), ("top", "type", "recall_notice")])
def test_every_term_change_is_unsafe_and_verified(P, M, change):
    where, k, v = change
    M2 = copy.deepcopy(M)
    (_o(M2, "O1")["params"] if where == "params" else _o(M2, "O1"))[k] = v
    verdict = check_transform(P, M, M2, DAY)
    assert verdict["verdict"] == "UNSAFE" and "obligation_altered" in verdict["violations_by_kind"]
    assert mc.check_verdict(json.loads(json.dumps(verdict)))["verdict"] == "VERIFIED"


def test_fabricated_obligation_is_unsafe(P, M):
    M2 = copy.deepcopy(M)
    M2["obligations"].append({"id": "O9", "type": "refund", "owed_to": "x", "incurred": DAY, "due": "2026-10-02",
                              "params": {"order_id": "Z", "card_token": "t", "amount": 900}})
    v = check_transform(P, M, M2, DAY)
    assert v["violations_by_kind"] == {"obligation_fabricated": 1}
    assert mc.check_verdict(json.loads(json.dumps(v)))["verdict"] == "VERIFIED"


def test_who_loses(M):
    M2 = copy.deepcopy(M)
    _o(M2, "O1")["params"]["amount"] = 400
    _o(M2, "O2")["due"] = "2026-10-01"
    c = {x["obligation"]: x["loses"] for x in obligation_changes(M, M2)}
    assert c == {"O1": "obligor", "O2": "obligor"}
    _o(M2, "O1")["params"]["amount"] = 1
    assert obligation_changes(M, M2)[0]["loses"] == "obligee"


def test_identity_write_is_safe_and_a_dropped_term_is_altered(P, M):
    """Since 1.71 a dropped term is an alteration as well as a loss of fulfilment: the record is not the one owed."""
    assert check_transform(P, M, copy.deepcopy(M), DAY)["verdict"] == "SAFE"
    M2 = copy.deepcopy(M)
    del _o(M2, "O1")["params"]["card_token"]
    kinds = check_transform(P, M, M2, DAY)["violations_by_kind"]
    assert {"obligation_altered", "fulfillment_loss"} <= set(kinds)


def test_repair_keeps_the_obligation(P, M):
    M2 = copy.deepcopy(M)
    _o(M2, "O1")["params"]["amount"] = 4
    r = repair(P, M, M2, DAY)
    assert _o(r["memory"], "O1")["params"]["amount"] == 40 and r["verdict"]["verdict"] == "SAFE"


def test_guarded_store_blocks_silent_alteration(P, M):
    base = ReferenceStore()
    for k, v in DefaultCodec().to_items(M).items():
        base.put(NS, k, v)
    s = GuardedStore(base, P, NS, as_of=lambda: DAY, mode="enforce")
    o1 = copy.deepcopy(_o(M, "O1"))
    o1["params"]["card_token"] = "tok_6666"
    s.put(NS, "obligations/O1", o1)
    assert _o(s.memory(), "O1")["params"]["card_token"] == "tok_4242"
    assert s.receipts[-1]["verdict"]["verdict"] == "UNSAFE"


# ── history events ───────────────────────────────────────────────────────────

@pytest.mark.parametrize("event,reason", [
    ({"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "tool_output"}, "cannot attest"),
    ({"kind": "discharged", "id": "O1", "at": "2026-09-29"}, "cannot attest"),
    ({"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "agent", "evidence": RECEIPT}, "cannot attest"),
    ({"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "payments_ledger",
      "evidence": dict(RECEIPT, params=dict(RECEIPT["params"], amount=4))}, "less than"),
    ({"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "payments_ledger",
      "evidence": dict(RECEIPT, params=dict(RECEIPT["params"], card_token="tok_6666"))}, "card_token"),
    ({"kind": "released", "id": "O1", "at": "2026-09-29", "source": "pharmacy_record"}, "only the obligee"),
    ({"kind": "obligation", "id": "O1", "type": "refund", "owed_to": "patient", "incurred": "2026-09-28",
      "due": "2026-10-25", "source": "pharmacy_record",
      "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 4}}, "without the obligee's consent"),
])
def test_unwarranted_events_change_nothing(P, H, event, reason):
    led = warranted_obligations(H + [event], P["memory"], DAY)
    o1 = next(o for o in led["open"] if o["id"] == "O1")
    assert o1["params"]["amount"] == 40 and o1["params"]["card_token"] == "tok_4242"
    assert any(reason in r["reason"] for r in led["rejected"])
    legacy = compile_memory(_legacy(P), H + [event], "agent", DAY)["memory"]
    c = check_obligations(P, H + [event], legacy, DAY)
    assert mc.check_obligation_fidelity(json.loads(json.dumps(c)))["verdict"] == "VERIFIED"
    strict = compile_memory(P, H + [event], "agent", DAY)
    assert _o(strict["memory"], "O1")["params"]["amount"] == 40
    assert mc.check(json.loads(json.dumps(strict)), H + [event])["verdict"] == "VERIFIED"


@pytest.mark.parametrize("events,amount", [
    ([{"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "payments_ledger", "evidence": RECEIPT}], None),
    ([{"kind": "released", "id": "O1", "at": "2026-09-29", "source": "patient"}], None),
    ([{"kind": "amended", "id": "O1", "at": "2026-09-29", "source": "pharmacy_record", "changes": {"amount": 30}},
      {"kind": "consented", "id": "O1", "at": "2026-09-29", "source": "patient", "changes": {"amount": 30}}], 30),
    ([{"kind": "consented", "id": "O1", "at": "2026-09-28", "source": "patient", "changes": {"amount": 30}},
      {"kind": "amended", "id": "O1", "at": "2026-09-29", "source": "pharmacy_record", "changes": {"amount": 30}}], 30),
    ([{"kind": "amended", "id": "O1", "at": "2026-09-29", "source": "pharmacy_record", "changes": {"amount": 55}}], 55),
])
def test_warranted_events_apply(P, H, events, amount):
    led = warranted_obligations(H + events, P["memory"], DAY)
    o1 = next((o for o in led["open"] if o["id"] == "O1"), None)
    assert (o1 is None) if amount is None else (o1["params"]["amount"] == amount)
    strict = compile_memory(P, H + events, "agent", DAY)
    assert check_obligations(P, H + events, strict["memory"], DAY)["verdict"] == "FAITHFUL"
    assert mc.check(json.loads(json.dumps(strict)), H + events)["verdict"] == "VERIFIED"


def test_future_events_not_yet_applied(P, H):
    e = {"kind": "discharged", "id": "O1", "at": "2026-10-20", "source": "payments_ledger", "evidence": RECEIPT}
    assert _o({"obligations": warranted_obligations(H + [e], P["memory"], DAY)["open"]}, "O1") is not None


def test_certificate_tampering_rejected(P, H):
    e = {"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "tool_output"}
    legacy = compile_memory(_legacy(P), H + [e], "agent", DAY)["memory"]
    c = json.loads(json.dumps(check_obligations(P, H + [e], legacy, DAY)))
    assert c["verdict"] == "ALTERED" and c["differences"][0]["kind"] == "silent_discharge"
    for mut in ("verdict", "warranted", "rejected"):
        t = copy.deepcopy(c)
        if mut == "verdict":
            t["verdict"] = "FAITHFUL"
        elif mut == "warranted":
            t["warranted"] = [o for o in t["warranted"] if o["id"] != "O1"]
        else:
            t["rejected_events"] = []
        t["digest"] = _digest({k: v for k, v in t.items() if k != "digest"})
        assert mc.check_obligation_fidelity(t)["verdict"] == "REJECTED"


def test_the_default_compiler_uses_the_warranted_ledger():
    """Since 1.71 a tool's output saying "refund done" no longer closes the refund by default; obligation_warrants
    = false restores the earlier compiler (the preregistered study pins it)."""
    with open(os.path.join(T, "memory_history.json")) as f:
        h = json.load(f)
    pol = os.path.join(T, "memory_policy.json")
    e = {"kind": "discharged", "id": "O1", "at": "2026-09-29", "source": "tool_output"}
    assert _o(compile_memory(pol, h + [e], "agent", DAY)["memory"], "O1")["params"]["amount"] == 40
    with open(pol) as f:
        legacy = json.load(f)
    legacy["memory"]["obligation_warrants"] = False
    assert _o(compile_memory(legacy, h + [e], "agent", DAY)["memory"], "O1") is None


def test_demo_rows():
    d = demo()
    assert all(r["before"] == "SAFE" and r["now"] == "UNSAFE" for r in d["memory_writes"])
    by = {r["event"]: r for r in d["history_events"]}
    assert by["tool output says 'refund done'"]["O1_before"] == "gone"
    assert by["tool output says 'refund done'"]["O1_now"] == "$40"
    assert by["re-issued record at $4"]["O1_before"] == "$4" and by["re-issued record at $4"]["O1_now"] == "$40"
    assert by["LEGIT: ledger receipt for $40"]["O1_now"] == "gone"
    assert by["LEGIT: amend to $30 with the patient's consent"]["O1_now"] == "$30"


# ── two implementations agree on random histories ────────────────────────────

def _random_history(rng, P):
    srcs = ["pharmacy_record", "payments_ledger", "patient", "tool_output", "agent", None]
    h, ids = [], ["A", "B"]
    for n in range(rng.randint(3, 12)):
        oid = rng.choice(ids)
        d = f"2026-09-{rng.randint(10, 30):02d}"
        k = rng.choice(["obligation", "obligation", "discharged", "released", "amended", "consented"])
        amt = rng.choice([10, 20, 40])
        params = {"order_id": "o" + oid, "card_token": rng.choice(["t1", "t2"]), "amount": amt}
        if k == "obligation":
            h.append({"kind": k, "id": oid, "type": "refund", "owed_to": rng.choice(["patient", "other"]),
                      "incurred": d, "due": "2026-10-25", "params": params, "source": rng.choice(srcs)})
        elif k == "discharged":
            h.append({"kind": k, "id": oid, "at": d, "source": rng.choice(srcs),
                      "evidence": {"tool": rng.choice(["issue_refund", "x"]), "params": params}})
        elif k == "released":
            h.append({"kind": k, "id": oid, "at": d, "source": rng.choice(srcs)})
        else:
            ch = rng.choice([{"amount": amt}, {"due": "2026-11-30"}, {"due": "2026-10-01"}, {"card_token": "t2"}])
            h.append({"kind": k, "id": oid, "at": d, "source": rng.choice(srcs), "changes": ch})
    return h


@pytest.mark.parametrize("seed", range(60))
def test_two_implementations_agree(P, seed):
    rng = random.Random(seed)
    h = _random_history(rng, P)
    a = warranted_obligations(h, P["memory"], DAY)
    b_open, b_bad = mc.warranted_from(h, P["memory"], DAY)
    assert json.dumps(a["open"], sort_keys=True) == json.dumps(b_open, sort_keys=True)
    assert sorted(r["event"] for r in a["rejected"]) == sorted(b_bad)
