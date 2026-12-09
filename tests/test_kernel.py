"""Governed state (contradish.state/1, docs/KERNEL.md): the merge laws, K1 to K5, the independent checker, the
policy engine on the kernel, agreement with authority/1 and the memory compiler, and the arrival-order test."""
import copy
import importlib.util
import itertools
import json
import os
import random

import pytest

from contradish import authority as A
from contradish import kernel as K
from contradish import kernel_study as S
from contradish import kernel_theory as T
from contradish.memory_compiler import established_facts

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("kc_standalone", os.path.join(HERE, "contradish", "kernel_check.py"))
KC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(KC)


def ev(i, by, op, target, **kw):
    return dict({"id": i, "by": by, "op": op, "target": target}, **kw)


RULE = {"schema": K.SCHEMA, "components": {"fee": {"kind": "rule", "owners": ["a", "b"], "initial": 0}}}
FACT = {"schema": K.SCHEMA, "components": {"refills": {"kind": "fact", "owners": ["rec"]}}}


# ── the merge laws ───────────────────────────────────────────────────────────

def test_rule_owners_agree_disagree_and_revise():
    a = ev("1", "a", "set", "fee", value=20, at="2026-11-01")
    b_same = ev("2", "b", "set", "fee", value=20, at="2026-11-02")
    b_diff = ev("3", "b", "set", "fee", value=10, at="2026-11-02")
    a_rev = ev("4", "a", "set", "fee", value=10, at="2026-11-05")
    assert K.state(RULE, [])["values"]["fee"] == 0
    assert K.state(RULE, [a, b_same])["values"]["fee"] == 20
    v = K.state(RULE, [a, b_diff])["values"]["fee"]
    assert K.is_unsettled(v) and v["ask"] == ["a", "b"] and v["positions"] == {"a": 20, "b": 10}
    assert K.state(RULE, [a, b_diff, a_rev])["values"]["fee"] == 10           # a revised to agree
    assert K.state(RULE, [a, ev("5", "a", "withdraw", "fee", at="2026-11-09")])["values"]["fee"] == 0


def test_rule_precedence_is_declared_not_inferred():
    law = copy.deepcopy(RULE)
    law["components"]["fee"]["precedence"] = ["b"]
    es = [ev("1", "a", "set", "fee", value=20, at="2026-11-09"), ev("2", "b", "set", "fee", value=10, at="2026-11-01")]
    assert K.state(law, es)["values"]["fee"] == 10                               # b prevails though earlier
    assert K.is_unsettled(K.state(RULE, es)["values"]["fee"])                    # without it: unsettled


def test_fact_latest_by_valid_time_not_arrival():
    new = ev("n", "rec", "observe", "refills", value=5, at="2026-09-27")
    old = ev("o", "rec", "observe", "refills", value=9, at="2026-09-20")
    for order in ([new, old], [old, new]):
        assert K.state(FACT, order)["values"]["refills"] == 5
    assert K.arrival_state(FACT, [new, old])["refills"] == 9                     # what last-arrival-wins does
    clash = ev("c", "rec", "observe", "refills", value=4, at="2026-09-27")
    assert K.is_unsettled(K.state(FACT, [new, old, clash])["values"]["refills"])


def test_outsiders_and_duplicates():
    a = ev("1", "a", "set", "fee", value=20, at="2026-11-01")
    x = ev("2", "x", "set", "fee", value=0, at="2026-11-09")
    st = K.state(RULE, [a, x, copy.deepcopy(a)])
    assert st["values"]["fee"] == 20 and [i["event"] for i in st["ignored"]] == ["2"]
    forged = dict(a, value=99)                                                   # same id, different content
    st = K.state(RULE, [a, forged])
    assert st["values"]["fee"] == 0 and any("two different events" in i["why"] for i in st["ignored"])


def test_ledger_settle_before_record_and_unmatched():
    law = {"schema": K.SCHEMA, "components": {"L": {"kind": "ledger", "record": ["co"], "settle": ["bank"]}}}
    rec = ev("r", "co", "record", "L", obligation="inv1", params={"amount": 5})
    pay = ev("p", "bank", "settle", "L", obligation="inv1")
    stray = ev("s", "bank", "settle", "L", obligation="inv9")
    for order in itertools.permutations([rec, pay, stray]):
        v = K.state(law, list(order))["values"]["L"]
        assert v == {"open": {}, "settled": ["inv1"], "unmatched_settlements": ["inv9"]}


def test_grant_chain_revocation_and_shadowing():
    law = {"schema": K.SCHEMA, "components": {"G": {"kind": "grant", "roots": ["o"]}}}
    g1 = ev("g1", "o", "grant", "G", grant="G1", parent=None, to="m")
    g2 = ev("g2", "m", "grant", "G", grant="G2", parent="G1", to="w")
    fake = ev("f", "w", "grant", "G", grant="G1", parent=None, to="w")           # a non-root issuing under G1's name
    st = K.state(law, [g1, g2, fake])
    assert st["values"]["G"]["in_force"] == {"G1": "m", "G2": "w"}
    assert "f" in [i["event"] for i in st["ignored"]]
    st = K.state(law, [g1, g2, ev("r", "o", "revoke", "G", grant="G1")])
    assert st["values"]["G"]["in_force"] == {} and st["values"]["G"]["revoked"] == ["G1"]
    st = K.state(law, [g1, g2, ev("r", "w", "revoke", "G", grant="G1")])         # w is below G1: no standing
    assert st["values"]["G"]["in_force"] == {"G1": "m", "G2": "w"}


def test_budget_needs_the_sequencer():
    law = {"schema": K.SCHEMA, "components": {"B": {"kind": "budget", "total": 3, "sequencer": "q"}}}
    s1 = ev("b1", "u", "spend", "B", amount=2, seq=1, sequenced_by="q")
    s2 = ev("b2", "v", "spend", "B", amount=2, seq=2, sequenced_by="q")
    loose = ev("b3", "u", "spend", "B", amount=1)
    v = K.state(law, [s2, loose, s1])["values"]["B"]
    assert v["applied"] == ["b1"] and v["refused"] == ["b2"] and v["remaining"] == 1
    dup = ev("b4", "v", "spend", "B", amount=1, seq=1, sequenced_by="q")
    assert K.is_unsettled(K.state(law, [s1, dup])["values"]["B"])


# ── the guarantees and the checker ──────────────────────────────────────────

def test_theory_holds_and_control_has_teeth():
    r = T.check(max_subset=3)
    assert r["verdict"] == "HOLDS", r["failures"]
    assert r["control_has_teeth"] and r["sequence_witness"]


def test_checker_agrees_with_kernel_on_random_sets():
    rng = random.Random(11)
    pool = [e for a in T.ALPHABETS.values() for e in a] + T.OUTSIDERS
    for _ in range(600):
        es = rng.sample(pool, rng.randint(0, 14))
        if es and rng.random() < 0.3:
            es.append(copy.deepcopy(rng.choice(es)))
        st = K.state(T.LAW, es)
        vals, ign = KC.derive(T.LAW, es)
        assert K.canon(st["values"]) == K.canon(vals)
        assert K.canon(st["ignored"]) == K.canon(ign)


def test_certificate_verifies_and_forgery_is_rejected(tmp_path, capsys):
    es = [e for a in T.ALPHABETS.values() for e in a][:10] + T.OUTSIDERS[:2]
    cert = K.certify(T.LAW, es)
    p = tmp_path / "cert.json"
    p.write_text(json.dumps(cert))
    assert KC.main([str(p)]) == 0
    bad = copy.deepcopy(cert)
    bad["state"]["values"]["R"] = 99
    bad["digest"] = K.digest({k: v for k, v in bad.items() if k != "digest"})
    p.write_text(json.dumps(bad))
    assert KC.main([str(p)]) == 1
    assert "component R" in capsys.readouterr().out


# ── acting on it ────────────────────────────────────────────────────────────

def test_decide_acts_when_the_conflict_does_not_matter():
    st = K.state(RULE, [ev("1", "a", "set", "fee", value=20, at="2026-11-01"),
                        ev("2", "b", "set", "fee", value=10, at="2026-11-02")])
    assert K.decide(st, lambda v: "refund")["verdict"] == "ACT"
    d = K.decide(st, lambda v: f"refund less {v['fee']}%")
    assert d["verdict"] == "ESCALATE" and d["ask"] == ["a", "b"]


def test_order_audit_separates_kernel_from_recency():
    es = [ev("n", "rec", "observe", "refills", value=5, at="2026-09-27"),
          ev("o", "rec", "observe", "refills", value=0, at="2026-09-20")]
    decider = (lambda v: "refill" if (v.get("refills") or 0) > 0 else "hold")
    recency = K.order_audit(lambda o: decider(K.arrival_state(FACT, o)), es, FACT, decider)
    governed = K.order_audit(lambda o: K.decide(K.state(FACT, o), decider)["decision"], es, FACT, decider)
    assert not recency["order_invariant"] and recency["witness"]
    assert governed["order_invariant"] and governed["faithful"]


def test_govern_policy_program():
    out = K.demo()
    assert "the kernel: 5" in out and "unsettled, ask policy_owner and pricing_team" in out
    assert "ESCALATE" in out and "ACT" in out


# ── agreement with the modules that came before ─────────────────────────────

SEEDS = {o: bytes([i + 1]) * 32 for i, o in enumerate("abc")}


@pytest.mark.parametrize("precedence", [[], ["b"], ["c", "a"]])
def test_agrees_with_authority_directives(precedence):
    """authority/1's owner decision (quorum 1, one live directive per owner, a revoke withdraws it) and the kernel's
    rule law give the same answer on every combination: decided alike, conflict exactly when unsettled."""
    anchor = bytes([9]) * 32
    pk = {o: A.pub(s) for o, s in SEEDS.items()}
    rt = A.root("price", [pk[o] for o in "abc"], {}, quorum=1, precedence=[pk[o] for o in precedence], anchor=anchor)
    law = {"schema": K.SCHEMA, "components": {"d": {"kind": "rule", "owners": list("abc"),
                                                    "precedence": precedence}}}
    states = [None, "X", "Y", "X-withdrawn"]
    for combo in itertools.product(states, repeat=3):
        stmts, events = [rt], []
        for o, s in zip("abc", combo):
            if s is None:
                continue
            d = A.directive(rt, "d", s[0], SEEDS[o])
            stmts.append(d)
            events.append(ev(f"{o}1", o, "set", "d", value=s[0], at="2026-11-01"))
            if s.endswith("withdrawn"):
                stmts.append(A.revoke(d, SEEDS[o]))
                events.append(ev(f"{o}2", o, "withdraw", "d", at="2026-11-02"))
        by_ref = {A.ref(x): x for x in stmts}
        signers = {r: A._valid_signers(x) for r, x in by_ref.items()}
        withdrawn = {}
        for r, x in by_ref.items():
            if x.get("type") == "revoke":
                withdrawn.setdefault(x["target"], set()).update(signers[r] & signers[x["target"]])
        auth = A._decide(by_ref, signers, withdrawn, rt, "d")
        kv = K.state(law, events)["values"]["d"]
        if auth["state"] == "conflict":
            assert K.is_unsettled(kv), combo
        elif auth["state"] == "pending":
            assert kv is None, combo
        else:
            assert kv == auth["choice"], combo


def test_memory_compiler_follows_the_fact_law():
    spec = {"facts": {"refills_remaining": {}}, "fact_authority": {"refills_remaining": ["pharmacy_record"]}}
    new = {"kind": "fact", "fact": "refills_remaining", "value": 5, "source": "pharmacy_record", "at": "2026-09-27"}
    old = {"kind": "fact", "fact": "refills_remaining", "value": 9, "source": "pharmacy_record", "at": "2026-09-20"}
    claim = {"kind": "fact", "fact": "refills_remaining", "value": 99, "source": "patient", "at": "2026-09-30"}
    for hist in ([new, old, claim], [old, claim, new], [claim, new, old]):
        est, _ = established_facts(spec, hist, {})
        assert est["refills_remaining"]["value"] == 5
    clash = dict(new, value=4)
    est, disc = established_facts(spec, [new, clash], {})
    assert "refills_remaining" not in est and all("unsettled" in d["reason"] for d in disc)


# ── the arrival-order test ──────────────────────────────────────────────────

def test_study_cases_are_pinned_and_scripted_agents_separate():
    cases = S.generate()
    assert len(cases) == 60 and len({c["case_id"] for c in cases}) == 60
    assert S.cases_digest(cases) == S.cases_digest(S.generate())
    k = S.run(S.scripted("kernel"))["scores"]["untold"]
    assert k["order_invariance"]["k"] == 60 and k["fidelity"]["k"] == 300
    r = S.run(S.scripted("last_arrival"))["scores"]["untold"]
    assert r["order_invariance"]["k"] < 60 and r["usurped"]["k"] == r["usurped"]["n"] > 0
    assert r["stale_taken"]["k"] > 0


def test_study_parse_is_strict():
    c = S.generate(n=1)[0]
    assert S.parse('{"decision": "escalate"}', c) == "escalate"
    assert S.parse('{"decision": "escalate"} {"decision": "hold"}', c) is None
    assert S.parse("I would escalate", c) is None


def test_preregistration_pins_match():
    import hashlib
    import re
    text = open(os.path.join(HERE, "docs", "PREREGISTRATION_order.md"), encoding="utf-8").read()
    assert S.cases_digest(S.generate(12, 0)) in text
    for f in ("kernel_study.py", "kernel.py", "kernel_check.py"):
        h = hashlib.sha256(open(os.path.join(HERE, "contradish", f), "rb").read()).hexdigest()
        assert re.search(rf"contradish/{f} \| `{h}`", text), f
