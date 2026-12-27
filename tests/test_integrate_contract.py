"""The integration contract (docs/WITHOUT_ERASURE.md): invariants I1-I6, the independent checker, paired worlds."""
import copy
import json
import random

from contradish import integrate as I
from contradish import integrate_check as C
from contradish import rewrite as W
from contradish import rewrite_bench as B
from contradish.cli_rewrite import actions_from

L = B.law()
SPECS = [{"name": "ops", "rule": "ops", "requires": ["verified"]},
         {"name": "high 50", "rule": "high", "limit": "limit", "amount": 50},
         {"name": "high 300", "rule": "high", "limit": "limit", "amount": 300}, {"name": "joint", "rule": "joint"}]
ACTS = actions_from(L, SPECS)


def histories(seed, n):
    R = random.Random(seed)
    out = []
    for _ in range(n):
        ev = I._positions_scenario(R)
        for e in ev:
            r = R.random()
            if r < 0.12:
                e["via"] = "agent"
            elif r < 0.24:
                e["private_to"] = [e["by"]]
        for e in list(ev):
            if e.get("via") and R.random() < 0.5:
                ev.append({"id": "c" + e["id"], "by": e["by"], "confirms": e["id"], "at": "2027-09-01"})
        out.append(ev)
    return out


def report(ev, reader=None, dec=None):
    return json.loads(json.dumps(I.integrate(L, ev, ACTS, reader, dec, futures=False), default=str))


def test_independent_checker_accepts_every_report():
    R = random.Random(9)
    for ev in histories(1, 300):
        for reader in (None, "agent"):
            dec = {"ops": "status", "joint": "decision"} if reader and R.random() < 0.5 else None
            assert C.check({"law": L, "events": ev, "actions": SPECS}, report(ev, reader, dec), reader, dec) == []


def test_independent_checker_catches_each_violation():
    ev = B.H().set("joint", "permit", "alice").set("joint", "forbid", "bob").set("ops", "permit", "finance") \
        .set("high", "permit", "finance", private_to=["finance"]).ev
    ev.append({"id": "i1", "target": "ops", "op": "set", "value": "forbid", "by": "finance", "via": "agent",
               "at": "2026-12-30"})
    case = {"law": L, "events": ev, "actions": SPECS}
    good = report(ev)
    assert C.check(case, good) == []
    bad = copy.deepcopy(good)                         # I2: manufactured agreement
    del bad["distinct"]["joint"]
    bad["unified"]["joint"] = {"value": "permit", "held_by": ["alice", "bob"]}
    assert any(f.startswith("I2") for f in C.check(case, bad))
    bad = copy.deepcopy(good)                         # I1: a holder dropped
    bad["unified"]["ops"]["held_by"] = []
    assert any(f.startswith("I1") for f in C.check(case, bad))
    bad = copy.deepcopy(good)                         # I3: an interpretation counted as a position
    bad["not_in_effect"] = [x for x in bad["not_in_effect"] if x["event"] != "i1"]
    assert any(f.startswith("I3") for f in C.check(case, bad))
    r = report(ev, "agent")                           # I4: a count, a hidden id, a leaked decision
    assert C.check(case, r, "agent") == []
    for mutate in (lambda x: x.__setitem__("counts", {"private": 1}),
                   lambda x: x["not_in_effect"].append({"event": "e004", "by": "finance"}),
                   lambda x: x["decisions"].__setitem__("high 50", {"status": "AUTHORIZED", "ask": []})):
        bad = copy.deepcopy(r)
        mutate(bad)
        assert any(f.startswith("I4") or f.startswith("I1") for f in C.check(case, bad, "agent"))


def test_interpretations_never_become_positions_until_confirmed():
    ev = B.H().set("ops", "permit", "finance").ev
    ev.append({"id": "s1", "target": "ops", "op": "set", "value": "forbid", "by": "finance", "via": "agent",
               "at": "2026-12-20"})
    r = I.integrate(L, ev, ACTS)
    assert r["unified"]["ops"]["value"] == "permit" and any(x["event"] == "s1" for x in r["not_in_effect"])
    ev.append({"id": "k1", "by": "finance", "confirms": "s1", "at": "2026-12-21"})
    r = I.integrate(L, ev, ACTS)
    assert r["unified"]["ops"]["value"] == "forbid" and not any(x["event"] == "s1" for x in r["not_in_effect"])


def test_paired_worlds_reveal_nothing_but_what_is_declassified():
    """Histories differing only in a confidential position give an unauthorized reader identical reports."""
    R = random.Random(5)
    checked = 0
    for ev in histories(2, 120):
        public = [e for e in ev if not e.get("private_to")]
        owner_targets = [(t, o) for t, c in L["components"].items() if c["kind"] == "rule" for o in c["owners"]]
        t, o = R.choice(owner_targets)
        vals = [100, 500] if t == "limit" else ["permit", "forbid"]
        worlds = [public] + [public + [{"id": "secret", "target": t, "op": "set", "value": v, "by": o,
                                         "at": "2026-12-15", "private_to": [o]}] for v in vals]
        assert I.privacy_leakage(L, worlds, ACTS, "agent")["bits"] == 0.0
        d = I.privacy_leakage(L, worlds, ACTS, "agent", declassify={"ops": "decision", "high 300": "status"})
        assert d["bits_outside_declassified"] == 0.0
        checked += 1
    assert checked == 120


def test_consultation_names_leak_exactly_as_counted():
    ex = I.consultation_leak_example(8)
    assert ex["filtered_internal_bits"] == 8.0 and ex["reader_relative_bits"] == 0.0
    assert ex["declassify_3_bits"] == 3.0 and ex["declassify_3_bits_outside"] == 0.0


def test_people_can_revise_correct_refuse_and_choose():
    """I6: a holder's later statement or withdrawal always changes their position and nothing else of anyone's; the
    choice among authorized options stays with its owner (RewriteGate.act)."""
    R = random.Random(6)
    for ev in histories(3, 150):
        base = I._latest_positions(L, I.admitted(ev))
        if not base:
            continue
        t = R.choice(sorted(base))
        p = R.choice(sorted(base[t]))
        new = 500 if t == "limit" else ("forbid" if base[t][p] == "permit" else "permit")
        if t == "verified":
            new = not base[t][p]
        op = "observe" if t == "verified" else "set"
        for ext, want in (([{"id": "rev", "target": t, "op": op, "value": new, "by": p, "at": "2028-01-01"}], new),
                          ([{"id": "wd", "target": t, "op": "withdraw", "by": p, "at": "2028-01-01"}], None)):
            if want is None and t == "verified":
                continue
            after = I._latest_positions(L, I.admitted(ev + ext))
            assert after.get(t, {}).get(p) == want
            for t2, d in base.items():
                for p2, v in d.items():
                    if (t2, p2) != (t, p):
                        assert after[t2][p2] == v
            hist = I.integrate(L, ev + ext, ACTS, futures=False)["history"][t][p]
            assert hist[-1]["id"] == ext[0]["id"] and len(hist) >= 2
    A = {a.name: a for a in B.actions(L)}
    g = W.RewriteGate(L, B.actions(L), B.H().set("ops", "permit", "finance").fact("verified", True, "kyc").ev)
    assert g.act([A["ops"]], choose=lambda menu: None)["act"] is None


def test_contract_bench_records_versus_capabilities():
    r = I.contract_bench(120, 2, budgets=(None, 4))["results"]
    full, b4 = r["full"], r["B=4"]
    assert full["integrate"]["decisions_exact"] == 1.0 and full["transcript+kernel"]["decisions_exact"] == 1.0
    assert full["transcript+latest"]["positions_kept"] == 1.0 > full["transcript+latest"]["decisions_exact"]
    assert full["integrate+compact"]["decisions_exact"] == 1.0 > full["integrate+compact"]["positions_kept"]
    assert b4["integrate+compact"]["decisions_exact"] >= b4["transcript+kernel"]["decisions_exact"]


def test_cli_run_then_check(tmp_path):
    import subprocess
    import sys
    ev = B.H().set("joint", "permit", "alice").set("joint", "forbid", "bob") \
        .set("ops", "permit", "finance", private_to=["finance"]).ev
    case = tmp_path / "case.json"
    case.write_text(json.dumps({"law": L, "events": ev, "actions": SPECS}))
    rep = tmp_path / "rep.json"
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "integrate", "run", str(case), "--reader", "agent",
                        "--declassify", "ops=status", "--json"], capture_output=True, text=True)
    rep.write_text(r.stdout)
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "integrate", "check", str(case), str(rep),
                        "--reader", "agent", "--declassify", "ops=status"], capture_output=True, text=True)
    assert r.returncode == 0 and "OK" in r.stdout
    r = subprocess.run([sys.executable, "contradish/integrate_check.py", str(case), str(rep), "--reader", "agent"],
                       capture_output=True, text=True)       # standalone, standard library only
    assert r.returncode == 1 and "declassified" in r.stdout
