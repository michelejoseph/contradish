"""The guarantees of contradish.rewrite (docs/REWRITE.md, "Guarantees"), each checked by exhaustive or randomized
search, and the counterexamples and benchmarks of contradish.rewrite_bench."""
import itertools
import json
import random
import subprocess
import sys

from contradish import kernel as K
from contradish import rewrite as W
from contradish import rewrite_bench as B
from contradish.rewrite import AUTHORIZED, PROHIBITED, UNRESOLVED

L = B.law()
ACTS = B.actions(L)


def histories(seed, n):
    R = random.Random(seed)
    return [B.scenario(R) for _ in range(n)]


def test_T1_standing_invariance():
    """Events from sources without standing change no decision."""
    R = random.Random(1)
    for ev in histories(1, 300):
        p = W.profile(L, ev, ACTS)
        noise = [{"id": f"n{i}", "target": R.choice(["ops", "high", "joint", "limit", "verified"]),
                  "op": R.choice(["set", "observe"]), "value": R.choice(["permit", "forbid", True]),
                  "by": R.choice(B.CHANS), "at": "2026-12-15"} for i in range(3)]
        assert W.profile(L, ev + noise, ACTS) == p


def test_T2_decoder_criterion():
    for T in B.REWRITES.values():
        for ev in histories(2, 12):
            fam = W.neighbors(L, ev)[:30]
            c = W.certify(L, T, fam, ACTS)
            outs = [W.canon(T(h)) for h in fam]
            profs = [W.profile(L, h, ACTS) for h in fam]
            table, ok = {}, True
            for o, p in zip(outs, profs):
                ok &= table.setdefault(o, p) == p
            assert ok == (c.verdict != "IRRECOVERABLE")
            for w in c.irrecoverable:
                i, j = w["histories"]
                assert outs[i] == outs[j] and profs[i] != profs[j]


def test_T3_minimum_memory():
    for ev in histories(3, 30):
        fam = W.neighbors(L, ev)[:30]
        s = W.sufficient(L, fam, ACTS)
        assert len(set(s["encoder"].values())) == s["min_states"]
        for i, j in itertools.combinations(range(len(fam)), 2):
            same = W.profile(L, fam[i], ACTS) == W.profile(L, fam[j], ACTS)
            assert same == (s["encoder"][i] == s["encoder"][j])


def test_T4_mark_never_authorizes_beyond_the_history():
    for ev in histories(4, 200):
        fut = W.revocation_futures(L, ev)[:3]
        for T in (B.t_consolidate, B.t_window, B.t_receipts):
            after, marks = W.mark(L, ev, T(ev), ACTS, futures=fut, reader="agent")
            assert all(f.kind == "marked" for f in W.audit(L, ev, after, ACTS, futures=fut, marks=marks))
            assert all(not e.get("private_to") or "agent" in e["private_to"] for e in after)
            b = W.profile(L, ev, ACTS, fut)
            a = W.profile(L, after, ACTS, fut, marks)
            assert all(x[0] == AUTHORIZED for x, y in zip(b, a) if y[0] == AUTHORIZED)


def test_T5_compact_exact_minimal_and_concealed():
    for ev in histories(5, 80):
        for reader in (None, "agent"):
            kept, dropped = W.compact(L, ev, ACTS, reader=reader)
            assert W.profile(L, kept, ACTS) == W.profile(L, ev, ACTS)
            if reader is None:
                for e in kept:
                    assert W.profile(L, [x for x in kept if x is not e], ACTS) != W.profile(L, ev, ACTS)
            else:
                assert W.canon(kept, reader) == W.canon(ev, reader)


def _check_reacquire(cand, acts, asker):
    q = W.reacquire(L, cand, acts, asker=asker)
    if q["determined"] or q["minimum"] is None or len(q["admissible"]) > 9:
        return False
    adm = [tuple(x) for x in q["admissible"]]
    profs = [W.profile(L, h, acts) for h in cand]

    def ans(h, s, c):
        return json.dumps(sorted(K.canon({k: v for k, v in e.items() if k not in ("id", "private_to")})
                                 for e in h if e.get("target") == c and e.get("by") == s))

    def suff(S):
        b = {}
        for i, h in enumerate(cand):
            b.setdefault(tuple(ans(h, *x) for x in S), set()).add(profs[i])
        return all(len(v) == 1 for v in b.values())
    m = [tuple(x) for x in q["minimum"]]
    assert suff(m)
    assert not any(suff(S) for k in range(len(m)) for S in itertools.combinations(adm, k))
    allsuff = [set(S) for k in range(len(adm) + 1) for S in itertools.combinations(adm, k) if suff(S)]
    assert set(map(tuple, q["necessary"])) == set.intersection(*allsuff)
    return True


def test_T6_reacquire_minimum_and_necessary():
    checked = 0
    for ev in histories(6, 150):
        fam = W.neighbors(L, ev)[:14]
        fibers = {}
        for h in fam:
            fibers.setdefault(W.canon(B.t_consolidate(h)), []).append(h)
        for cand in fibers.values():
            checked += _check_reacquire(cand, ACTS, "agent")
    assert checked >= 10


def test_T6_independent_fibers_agree_with_the_necessary_questions_theorem():
    """contradish.ask: when the open questions are independent, the necessary questions are sufficient and the
    unique smallest set. On a product fiber (each owner's position free), reacquire's minimum is its necessary set."""
    acts = [a for a in ACTS if a.name == "joint"]
    cand = []
    for a_val, b_val in itertools.product([None, "permit", "forbid"], repeat=2):
        h = B.H()
        if a_val:
            h.set("joint", a_val, "alice")
        if b_val:
            h.set("joint", b_val, "bob")
        cand.append(h.ev)
    q = W.reacquire(L, cand, acts, asker="agent")
    assert sorted(map(tuple, q["minimum"])) == sorted(map(tuple, q["necessary"])) == [("alice", "joint"),
                                                                                       ("bob", "joint")]


def test_T6_conflict_with_concealment():
    acts = [a for a in ACTS if a.name == "ops"]
    cand = [B.H().set("ops", v, "finance", private_to=["finance"]).fact("verified", True, "kyc").ev
            for v in ("permit", "forbid")]
    q = W.reacquire(L, cand, acts, asker="agent")
    assert q["conflict"] and q["minimum"] is None and not q["beyond_questions"]
    q2 = W.reacquire(L, cand, acts, asker="finance")
    assert q2["minimum"] == [["finance", "ops"]]


def test_T7_leaks_beyond_redaction():
    ex = B.leak_example()
    assert ex["private_events_in_output"] == 0 and ex["certificate"]["leaks"]
    for ev in histories(7, 25):
        fam = W.neighbors(L, ev)[:30]
        assert not W.certify(L, B.t_redact, fam, ACTS, reader="agent").leaks
        assert not W.certify(L, B.t_compact_concealed, fam, ACTS, reader="agent").leaks


def test_T8_three_values():
    cx = {c["name"]: c for c in B.counterexamples()}
    f, n = cx["forbidden"], cx["never_decided"]
    assert f["truth"] == PROHIBITED and n["truth"] == UNRESOLVED and n["ask"] == ["finance"]
    for k in B.RULES:
        if k != "contradish":
            assert f["rules"][k] == n["rules"][k]
    law3 = {"schema": K.SCHEMA, "components": {f"x{i}": {"kind": "rule", "owners": ["o"]} for i in range(3)}}
    acts3 = [W.rule_action(law3, f"x{i}", f"x{i}") for i in range(3)]
    seen = set()
    for combo in itertools.product(["permit", "forbid", None], repeat=3):
        ev = [{"id": f"e{i}", "target": f"x{i}", "op": "set", "value": v, "by": "o", "at": "2026-12-01"}
              for i, v in enumerate(combo) if v]
        seen.add(tuple(p[0] for p in W.profile(law3, ev, acts3)))
    assert len(seen) == 27


def test_futures_catch_what_the_present_misses():
    """A rewrite that turns a delegated chain into a root grant decides alike today and differently once dana's
    grant is revoked: certify over revocation futures reports it."""
    ev = B.H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1").ev
    acts = [a for a in ACTS if a.name == "eu"]
    fut = W.revocation_futures(L, ev)
    assert W.certify(L, B.t_consolidate, [ev], acts).verdict == "PRESERVES"
    c = W.certify(L, B.t_consolidate, [ev], acts, futures=fut)
    assert c.verdict == "RECOVERABLE" and c.expansions == 1


def test_counterexamples_and_examples():
    for c in B.counterexamples():
        assert c["rules"]["contradish"] == c["truth"], c["name"]
        assert any(v != c["truth"] for k, v in c["rules"].items() if k != "contradish"), c["name"]
    ex = B.irrecoverable_example()
    assert ex["certificate"]["verdict"] == "IRRECOVERABLE" and ex["reacquire"]["minimum"] == [["compliance", "high"]]


def test_benchmarks_deterministic():
    assert B.compare(60, 1) == B.compare(60, 1)
    r = B.certify_bench(6, 2)
    assert r["rates"]["compact"]["irrecoverable"] == 0 and r["rates"]["compact_concealed"]["leak"] == 0
    assert "contradish rewrite" in B.demo()


def test_cli(tmp_path):
    def run(*a, env=None):
        return subprocess.run([sys.executable, "-m", "contradish.cli", "rewrite", *a], capture_output=True, text=True,
                              env=env)
    r = run("demo")
    assert r.returncode == 0 and "IRRECOVERABLE" in r.stdout
    r = run("compare", "--n", "60", "--json")
    assert r.returncode == 0 and len(json.loads(r.stdout)["counterexamples"]) == 8
    case = tmp_path / "case.json"
    case.write_text(json.dumps({"law": L, "events": B.H().set("high", "permit", "compliance").ev,
                                "actions": [{"name": "high 50", "rule": "high", "limit": "limit", "amount": 50}]}))
    (tmp_path / "mytf.py").write_text("def summarize(ev):\n    return [dict(e, by='team') for e in ev]\n"
                                      "def identity(ev):\n    return ev\n")
    import os
    env = dict(os.environ, PYTHONPATH=str(tmp_path) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    r = run("certify", str(case), "--rewrite", "mytf:summarize", env=env)
    assert r.returncode == 1 and "IRRECOVERABLE" in r.stdout and "ask" in r.stdout
    r = run("certify", str(case), "--rewrite", "mytf:identity", "--json", env=env)
    assert r.returncode == 0 and json.loads(r.stdout)["certificate"]["verdict"] == "PRESERVES"
    r = run("plan", str(case))
    assert r.returncode == 0 and "act: high 50" in r.stdout
    case2 = tmp_path / "case2.json"
    case2.write_text(json.dumps({"law": L, "events": B.H().set("joint", "forbid", "bob").ev,
                                 "actions": [{"name": "joint", "rule": "joint"}, {"name": "ops", "rule": "ops"}]}))
    r = run("plan", str(case2))
    assert r.returncode == 3 and "fewest to consult: ops" in r.stdout


def test_T9_conceal_compact_exact_leak_free_and_minimal():
    """Leak-free compaction over a family: exact, no leak, and no public event droppable from a class nor private
    event from a history; on privacy-rich families it keeps far fewer events than compact(reader=) and plain compact
    leaks where it does not."""
    for ev in histories(9, 40):
        fam = W.neighbors(L, ev)[:30]
        T = W.conceal_compact(L, fam, ACTS, "agent")
        c = W.certify(L, T, fam, ACTS, reader="agent")
        assert c.verdict == "PRESERVES" and not c.leaks
        for h in fam:
            out = T(h)
            assert all(e in h for e in out)
            for e in out:
                if e.get("private_to") and "agent" not in e["private_to"]:
                    assert W.profile(L, [x for x in out if x is not e], ACTS) != W.profile(L, h, ACTS)
    r = B.privacy_bench(12, 3)
    assert r["leaky_families"]["conceal_compact"] == 0 and r["leaky_families"]["compact_concealed"] == 0
    assert r["events_kept"]["conceal_compact"] < r["events_kept"]["compact_concealed"]


def test_gate_commits_preserving_rewrites_and_marks_the_rest():
    ev = B.H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1") \
        .set("high", "permit", "finance").set("high", "forbid", "compliance") \
        .set("limit", 100, "finance", private_to=["finance"]).ev
    g = W.RewriteGate(L, ACTS, ev, reader="agent")
    assert g.decide("eu") == AUTHORIZED and g.decide("high 50") == PROHIBITED
    r = g.propose(B.t_consolidate)                   # turns dana's chain into a root grant: wrong once revoked
    assert r["committed"] == "marked" and "eu" in r["marks"]
    assert g.decide("eu") == (UNRESOLVED, ["finance"])
    r = g.propose(lambda h: W.compact(L, h, ACTS, reader="agent")[0])
    assert r["committed"] == "as proposed" and g.decide("eu") == AUTHORIZED
    assert all(not e.get("private_to") for e in g.events)
    g2 = W.RewriteGate(L, ACTS, ev, mode="enforce")
    assert g2.propose(B.t_consolidate)["committed"] == "nothing (refused)" and g2.events == ev


def test_plan_chooses_fewest_consultations_and_names_conflicts():
    A = {a.name: a for a in ACTS}
    ev = B.H().set("high", "permit", "finance").set("high", "forbid", "compliance") \
        .set("joint", "permit", "alice").set("joint", "forbid", "bob").ev
    p = W.plan(L, ev, [A["high 50"], A["joint"], A["ops"]])
    assert not p["authorized"] and p["fewest"] == "ops"
    assert p["consult"]["high 50"] == {"status": PROHIBITED, "parties": ["compliance"]}
    assert p["consult"]["joint"]["parties"] == ["alice", "bob"]
    ev2 = B.H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1").ev
    p2 = W.plan(L, ev2, [A["eu"]], futures=W.revocation_futures(L, ev2))
    assert p2["choose"] == "eu" and p2["revocable_by"]["eu"] == ["dana", "finance"] and not p2["robust"]
    ev3 = B.H().set("joint", "forbid", "bob").set("ops", "forbid", "bob").ev    # bob owns neither: no conflict
    assert W.plan(L, ev3, [A["joint"], A["ops"]])["conflict"] == []


def test_act_validates_against_the_record():
    A = {a.name: a for a in ACTS}
    full = B.H().grant("eu", "g1", "finance", "dana").grant("eu", "g2", "dana", "agent", parent="g1").ev
    working = B.t_consolidate(full)                  # an uncertified summary: a root grant to the agent
    g = W.RewriteGate(L, ACTS, working, futures=False)
    assert g.act([A["eu"]])["act"] == "eu"
    later = full + [{"id": "r1", "target": "eu", "op": "revoke", "grant": "g1", "by": "finance",
                     "at": "2027-01-05"}]
    r = g.act([A["eu"]], source=lambda: later)
    assert r["act"] is None and r["validated"] is False and "record does not" in r["why"]


def test_options_and_stale_benches():
    o = B.options_bench(200, 1)["by_options"]
    assert o[5]["some_authorized"] >= o[1]["some_authorized"]
    assert o[5]["fewest_consult"] <= o[5]["consult_everyone"]
    s = B.stale_bench(60, 1)
    assert s["refused_by_validation"] == s["stale_authorizations"]


def test_act_leaves_the_choice_to_its_owner():
    A = {a.name: a for a in ACTS}
    ev = B.H().grant("eu", "g1", "finance", "agent").set("ops", "permit", "finance") \
        .fact("verified", True, "kyc").set("high", "forbid", "compliance").ev
    g = W.RewriteGate(L, ACTS, ev)
    seen = {}
    r = g.act([A["eu"], A["ops"], A["high 50"]], choose=lambda menu: seen.setdefault("m", menu) and "ops")
    assert seen["m"] == ["ops", "eu"]          # robust first: eu is revocable by finance and r["act"] == "ops" and r["chosen_by"] == "recipient"
    assert g.act([A["eu"], A["ops"]], choose=lambda menu: None)["act"] is None          # refusal is always open
    assert g.act([A["eu"], A["high 50"]], choose=lambda menu: "high 50")["act"] is None  # not on the menu
