"""Invariants I7 and I8 and compaction across time (docs/WITHOUT_ERASURE.md): scoped confidentiality never manufactures
global authority; confidentiality composes across releases; a compaction is certified only for the futures it names.
Every claim is also re-derived by the independent checker (contradish/integrate_check.py)."""
import copy
import itertools
import json
import math
import random

from contradish import integrate as I
from contradish import integrate_check as C
from contradish import kernel as K
from contradish import rewrite as W
from contradish import rewrite_bench as B

L = B.law()
SPECS = [{"name": "ops", "rule": "ops", "requires": ["verified"]},
         {"name": "high 50", "rule": "high", "limit": "limit", "amount": 50},
         {"name": "high 300", "rule": "high", "limit": "limit", "amount": 300}, {"name": "joint", "rule": "joint"}]
DECLARED = dict(copy.deepcopy(L), confidential={"ops": [], "high": ["compliance"], "joint": ["alice", "bob"],
                                                 "limit": [], "verified": [], "eu": []})


def rep(law, ev, reader):
    return json.loads(json.dumps(I.integrate(law, ev, I.spec_actions(law, SPECS), reader, futures=False),
                                 default=str))


def histories(seed, n, law):
    R = random.Random(seed)
    out = []
    for _ in range(n):
        ev = I._positions_scenario(R)
        for e in ev:
            if e.get("target") in law["components"] and R.random() < 0.3 \
                    and e.get("by") in I.confidential_parties(law, e["target"]):
                e["private_to"] = [e["by"]]
        out.append(ev)
    return out


# ------------------------------------------------------------------------------------------------ I7

def test_checker_accepts_scope_of_every_report():
    for law in (L, DECLARED):
        for ev in histories(3, 120, law):
            case = {"law": law, "events": ev, "actions": SPECS}
            for reader in (None, "agent"):
                r = rep(law, ev, reader)
                assert C.check(case, r, reader) == []
                assert C.check_scope(case, r, reader) == []


def test_no_executable_certificate_a_confidential_veto_could_falsify():
    for declared in (False, True):
        m = I.manufactured_authority_bench(150, declared=declared)
        assert m["would_be_manufactured_if_executed"] > 0        # the risk is real
        assert m["executable_but_not_authorized"] == 0            # and never realized
        assert m["reader_reports_that_differ_within_a_pair"] == 0
        assert (m["executable_certificates"] > 0) == declared     # certificates exactly where they are sound


def test_checker_catches_manufactured_authority_and_a_broken_declaration():
    ev = (B.H().set("joint", "permit", "alice").set("joint", "permit", "bob").set("ops", "permit", "finance")
          .fact("verified", True, "kyc").ev)
    case = {"law": L, "events": ev, "actions": SPECS}
    r = rep(L, ev, "agent")
    assert C.check_scope(case, r, "agent") == []
    bad = copy.deepcopy(r)
    bad["authority"]["joint"]["executable"] = True
    assert any(f.startswith("I7") for f in C.check_scope(case, bad, "agent"))
    ev2 = ev + [{"id": "x", "target": "ops", "op": "set", "value": "forbid", "by": "finance", "at": "2027-03-01",
                 "private_to": ["finance"]}]
    assert I.declaration_violations(DECLARED, ev2) == [{"event": "x", "by": "finance", "target": "ops"}]
    case2 = {"law": DECLARED, "events": ev2, "actions": SPECS}
    assert any("does not let finance" in f for f in C.check_scope(case2, rep(DECLARED, ev2, "agent"), "agent"))


def test_scope_section_reveals_nothing_hidden():
    ev = B.H().set("joint", "permit", "alice").set("joint", "permit", "bob").ev
    veto = [{"id": "v", "target": "joint", "op": "set", "value": "forbid", "by": "bob", "at": "2027-02-01",
             "private_to": ["bob"]}]
    assert rep(L, ev, "agent")["authority"] == rep(L, ev + veto, "agent")["authority"]
    assert rep(L, ev + veto, None)["authority"]["joint"]["executable"] is False


# ------------------------------------------------------------------------------------------------ I8

def test_cumulative_ledger_caps_leakage_and_refusals_reveal_nothing():
    c = I.release_composition_example(6, 2.0)
    assert c["leaked_bits"] == {"none": 6.0, "per_release": 6.0, "cumulative": 2.0}
    assert c["refusal_patterns_across_worlds"] == 1


def test_no_compromise_policies_do_not_compose_release_by_release():
    p = I.protect_composition_example()
    assert p["each_alone_allowed"] == [True, True, True] and p["all_three_determine_every_bit"]
    assert p["cumulative_answered"] == [True, True, False]
    assert p["exact_policy_per_release"] == p["exact_policy_cumulative"]


def _approval_worlds(k):
    law = {"schema": K.SCHEMA, "components": {f"c{i}": {"kind": "rule", "owners": [f"o{i}"]} for i in range(k)}}
    specs = [{"name": f"a{i}", "rule": f"c{i}"} for i in range(k)]
    worlds = [[{"id": f"e{i}", "target": f"c{i}", "op": "set", "value": v, "by": f"o{i}", "at": "2026-12-01",
                "private_to": [f"o{i}"]} for i, v in enumerate(vals) if v is not None]
              for vals in itertools.product(["permit", "forbid", None], repeat=k)]
    return law, specs, worlds


def test_checker_replays_gate_histories_and_catches_tampering():
    law, specs, worlds = _approval_worlds(3)
    acts = I.spec_actions(law, specs)
    R = random.Random(4)
    for _ in range(40):
        truth = R.randrange(len(worlds))
        pol = R.choice([{"budget": 2.0}, {"protect": [["c0", "o0"]]}, {"budget": 3.0, "protect": [["c1", "o1"]]}])
        led = I.ReleaseLedger(worlds, truth, budget=pol.get("budget"),
                              protect=[I.position_of(law, t, p) for t, p in pol.get("protect", [])])
        g = I.Gate(law, acts, {"public": led})
        for a in R.sample(acts, len(acts)) + R.sample(acts, 2):
            g.request("public", a.name)
        rec = json.loads(json.dumps(I.release_record(led, pol)))
        case = {"law": law, "events": worlds[truth], "actions": specs}
        assert C.check_releases(case, rec) == []
        assert led.leaked_bits() <= pol.get("budget", 99) + 1e-9
        for i, x in enumerate(rec["log"]):
            bad = copy.deepcopy(rec)
            a = next(a for a in acts if a.name == x["action"])
            bad["log"][i]["outcome"] = I.gate_outcome(law, worlds[truth], a) if x["outcome"] == "withheld" \
                else "withheld"
            assert any(f.startswith("I8") for f in C.check_releases(case, bad))


def test_audit_memory_is_the_number_of_subspaces_of_dimension_at_most_k():
    for n in range(1, 6):
        for k in range(n):
            r = I.audit_memory_states(n, k)
            assert r["minimal"] == r["reachable"] == r["S"]
    for n in range(2, 61):
        for k in range(1, n // 2 + 1):
            d = math.log2(sum(I.gaussian_binomial(n, j) for j in range(k + 1))) - k * (n - k)
            assert 1.0 - 1e-9 <= d <= 2.5


def test_linear_auditor_answers_within_rank_and_its_refusals_ignore_the_secret():
    R = random.Random(2)
    for _ in range(200):
        n, k = R.randint(2, 6), None
        k = R.randint(0, n - 1)
        qs = [R.randrange(1 << n) for _ in range(12)]
        a = I.LinearAuditor(n, k)
        ans = [a.ask(q) for q in qs]
        assert I._dim(a.span) <= k
        b = I.LinearAuditor(n, k)                          # the decisions are a function of the queries alone
        assert ans == [b.ask(q) for q in qs]


# ------------------------------------------------------------------------------------------------ time

def test_every_position_is_what_certification_for_every_future_requires():
    t = I.time_bench(60, 1)
    pk = t["positions_kept_when_certified_for"]
    assert pk["today"] < 0.8 and pk["isolation"] == 1.0 and pk["all"] == 1.0
    assert all(v < 1.0 for v in t["today_compaction_right_on"].values())


def test_checker_verifies_compaction_certificates_and_rejects_overreach():
    lw = {"schema": K.SCHEMA, "components": {k: v for k, v in L["components"].items() if v["kind"] != "grant"}}
    acts = I.spec_actions(lw, SPECS)
    R = random.Random(5)
    overreach = 0
    for _ in range(25):
        ev = [W._strip(e) for e in I._positions_scenario(R) if e.get("target") in lw["components"]]
        if not ev:
            continue
        sc = json.loads(json.dumps(sum(I.future_classes(lw, ev, acts).values(), [])))
        case = {"law": lw, "events": ev, "actions": SPECS}
        assert C.check_compaction(case, I.compaction_certificate(lw, ev, acts, sc)) == []
        today = I.compaction_certificate(lw, ev, acts, [])
        assert C.check_compaction(case, today) == []
        overreach += bool(C.check_compaction(case, dict(today, scenarios=sc)))
    assert overreach > 0


def test_a_private_confirmation_is_a_private_statement():
    """A visible interpretation ("forbid", recorded by an agent for finance) confirmed privately by finance is finance's
    private position on ops. The declared law does not let finance hold one there, so the record must be refused: the
    internal report lists the violation and the checker fails the reader's report, which cannot see the confirmation
    and would otherwise call ops executable while the full record prohibits it."""
    acts = I.spec_actions(DECLARED, SPECS[:1])
    ev = B.H().set("ops", "permit", "finance").fact("verified", True, "kyc").ev
    ev.append({"id": "s1", "target": "ops", "op": "set", "value": "forbid", "by": "finance", "via": "agent",
               "at": "2026-12-20"})
    ev.append({"id": "k1", "by": "finance", "confirms": "s1", "at": "2026-12-21", "private_to": ["finance"]})
    assert W.profile(DECLARED, [W._strip(e) for e in I.admitted(ev)], acts)[0][0] == W.PROHIBITED
    assert I.declaration_violations(DECLARED, ev) == [{"event": "k1", "by": "finance", "target": "ops"}]
    internal = I.integrate(DECLARED, ev, acts, futures=False)
    assert internal["confidentiality_violations"] == [{"event": "k1", "by": "finance", "target": "ops"}]
    case = {"law": DECLARED, "events": ev, "actions": SPECS[:1]}
    r = rep(DECLARED, ev, "agent")
    assert any("k1" in f for f in C.check_scope(case, r, "agent"))
    # A public confirmation is no violation, and the reader then sees the prohibition itself.
    pub = [dict(e) for e in ev]
    pub[-1].pop("private_to")
    assert I.declaration_violations(DECLARED, pub) == []
    r = rep(DECLARED, pub, "agent")
    assert r["decisions"]["ops"]["status"] != W.AUTHORIZED and not r["authority"]["ops"]["executable"]
    assert C.check_scope({"law": DECLARED, "events": pub, "actions": SPECS[:1]}, r, "agent") == []
