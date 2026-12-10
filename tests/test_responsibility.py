"""Responsibility, conserved (docs/RESPONSIBILITY.md): the demo's verdicts, acceptance, agents never holding
responsibility, no laundering through agents, deployment, orphans, forgery, the certificate and its independent
checker, keys, and the properties on random organizations."""
import copy
import hashlib
import json
import os

from contradish import responsibility as R
from contradish import responsibility_check as RC

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def by(res):
    return {r["decision"]: (r["verdict"], r["accountable"]) for r in res["results"]}


def org():
    S = {n: R.seed_for(n, "t") for n in ("root", "ana", "ben", "bot", "bot2")}
    K = {n: R.pub(s) for n, s in S.items()}
    recs = [R.member("ana", K["ana"], "person", S["root"]), R.member("ben", K["ben"], "person", S["root"]),
            R.member("bot", K["bot"], "agent", S["root"], "ben", S["ben"]),
            R.member("bot2", K["bot2"], "agent", S["root"], "ben", S["ben"]),
            R.assign("refunds", ["ana"], "2026-11-01", S["root"])]
    return S, K, recs


def test_demo():
    w = R.demo_world()
    res = R.trace(w["root"], w["records"])
    assert by(res) == {"c-101": ("ACCOUNTABLE", ["lee"]), "c-102": ("OUTSIDE", ["lee"]),
                       "c-103": ("ACCOUNTABLE", ["lee"]), "c-104": ("ORPHANED", [])}
    assert [(p["from"], p["to"]) for p in res["pending"]] == [("dana", "sam"), ("lee", "agent-claims")]
    assert any("cannot accept responsibility" in s["why"] for s in res["set_aside"])
    assert "c-104 has nobody" in R.demo()


def test_responsibility_moves_only_when_accepted():
    S, K, recs = org()
    t = R.transfer("refunds", "ana", "ben", "2026-11-02", S["ana"])
    d = R.decision("r1", "refunds", "ana", "refund 50", "2026-11-05", S["ana"])
    assert by(R.trace(K["root"], recs + [t, d]))["r1"] == ("ACCOUNTABLE", ["ana"])          # offered, not accepted
    a = R.accept(t, "2026-11-03", S["ben"])
    d2 = R.decision("r2", "refunds", "ben", "refund 50", "2026-11-05", S["ben"])
    out = by(R.trace(K["root"], recs + [t, a, d, d2]))
    assert out["r2"] == ("ACCOUNTABLE", ["ben"]) and out["r1"] == ("OUTSIDE", ["ana"])       # ana no longer holds it
    forged = R.accept(t, "2026-11-03", S["ana"])                                             # signed by the wrong person
    assert by(R.trace(K["root"], recs + [t, forged, d]))["r1"] == ("ACCOUNTABLE", ["ana"])


def test_an_agent_cannot_take_responsibility_and_chains_do_not_launder():
    S, K, recs = org()
    t = R.transfer("refunds", "ana", "bot", "2026-11-02", S["ana"])
    a = R.accept(t, "2026-11-03", S["bot"])
    recs2 = recs + [t, a, R.delegate("refunds", "ana", "bot", "2026-11-02", S["ana"]),
                    R.delegate("refunds/eu", "bot", "bot2", "2026-11-04", S["bot"]),
                    R.decision("r1", "refunds/eu", "bot2", "refund 80", "2026-11-06", S["bot2"])]
    res = R.trace(K["root"], recs2)
    assert by(res)["r1"] == ("ACCOUNTABLE", ["ana"])                                          # two agents later: still ana
    assert [s["to"] for s in res["results"][0]["chain"]] == ["bot", "bot2"]


def test_outside_falls_to_the_operator_and_unknown_actors_are_orphans():
    S, K, recs = org()
    out = by(R.trace(K["root"], recs + [R.decision("r1", "refunds", "bot", "refund", "2026-11-05", S["bot"]),
                                       R.decision("r2", "refunds", "ghost", "refund", "2026-11-05", R.seed_for("g"))]))
    assert out["r1"] == ("OUTSIDE", ["ben"]) and out["r2"] == ("ORPHANED", [])
    unsigned_agent = R.member("bot3", R.pub(R.seed_for("b3")), "agent", S["root"], "ben", S["ana"])  # ben never signed
    res = R.trace(K["root"], recs + [unsigned_agent,
                                    R.decision("r3", "refunds", "bot3", "refund", "2026-11-05", R.seed_for("b3"))])
    assert by(res)["r3"] == ("ORPHANED", [])


def test_forged_decision_is_misrecorded():
    S, K, recs = org()
    d = R.decision("r1", "refunds", "ana", "refund 50", "2026-11-05", S["ana"])
    d["action"] = "refund 5000"
    assert by(R.trace(K["root"], recs + [d]))["r1"] == ("MISRECORDED", [])


def test_certificate_and_independent_checker(tmp_path):
    w = json.load(open(os.path.join(HERE, "contradish", "templates", "responsibility_example.json")))
    cert = R.certify(w["root"], w["records"])
    assert RC.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert RC.main([str(p)]) == 0
    ids = [r["decision"] for r in cert["result"]["results"]]

    def forged(f):
        x = copy.deepcopy(cert)
        f(x)
        x["digest"] = hashlib.sha256(R.canon({k: v for k, v in x.items() if k != "digest"})).hexdigest()
        return RC.check(x)
    assert forged(lambda x: x["result"]["results"][ids.index("c-102")].update(accountable=["dana"]))
    assert forged(lambda x: x["result"]["results"][ids.index("c-104")].update(verdict="ACCOUNTABLE", accountable=["lee"]))
    assert forged(lambda x: x["result"].update(pending=[]))
    assert forged(lambda x: x["result"]["results"][ids.index("c-103")]["chain"][0].update({"from": "dana"}))
    tampered = copy.deepcopy(cert)
    tampered["records"].pop()
    assert any("digest" in m for m in RC.check(tampered))


def test_random_certificates_agree():
    import random
    rng = random.Random(8)
    for _ in range(40):
        x = R.random_world(rng)
        assert RC.check(R.certify(x["root"], x["records"])) == []


def test_properties():
    r = R.theory(n=40, seed=6)
    assert r["verdict"] == "HOLDS", r["failures"]


def test_keygen_and_load_key(tmp_path, capsys):
    import argparse
    from contradish import cli_responsibility
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_responsibility.register(sub)
    out = tmp_path / "ana.key"
    assert cli_responsibility.dispatch(p.parse_args(["responsibility", "keygen", "ana", "--out", str(out)]))
    assert oct(out.stat().st_mode & 0o777) == "0o600"
    seed = R.load_key(str(out))
    assert R.pub(seed) in capsys.readouterr().out
