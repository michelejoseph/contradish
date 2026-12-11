"""Standing intentions (docs/INTENT.md): the demo's verdicts, limits and reserved kinds, irreversibility, freshness
and reaffirmation, changed facts, revocation and replacement, agents and scope, forgery, the command-line workflow,
the certificate and its independent checker, and the properties on random worlds."""
import copy
import hashlib
import json
import os

from contradish import intent as I
from contradish import intent_check as IC

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM = I.seed_for("sam", "t")


def base(**kw):
    args = dict(id="i", owner="sam", seed=SAM, want="a designer", scope="hiring", pursued_by=["bot"],
                authorizes=[{"kind": "message"}, {"kind": "trial", "max_amount": 300},
                            {"kind": "post", "irreversible": True}],
                reserve=["sign"], basis={"budget": 4000}, reaffirm_days=14, at="2026-12-01")
    args.update(kw)
    return I.intent(**args)


def act(kind, at="2026-12-05", **kw):
    a = {"id": kind + at, "intent": "i", "agent": "bot", "kind": kind, "scope": "hiring", "at": at}
    a.update(kw)
    return a


def v(records, actions, facts=None):
    return [r["verdict"] for r in I.evaluate(records, actions, facts)["results"]]


def test_demo():
    w = I.demo_world()
    res = I.evaluate(w["records"], w["actions"], w["facts"])
    got = {r["action"]: r["verdict"] for r in res["results"]}
    assert got == {"quote-brightline": "GO", "trial-300": "GO", "trial-800": "BRING", "sign-brightline": "BRING",
                   "marketing-quote": "NO", "quote-in-january": "STALE", "view-loft": "STALE", "booth-quote": "NO"}
    by = {r["action"]: r for r in res["results"]}
    assert by["trial-300"]["responsible"] == "maya"
    assert "Brightline" in by["sign-brightline"]["prepared"]
    assert by["view-loft"]["changed"] == ["team_size"]
    assert "both stop and ask" in I.demo()


def test_limits_reserve_and_irreversibility():
    it = base()
    cases = {"m": (act("message"), "GO"), "t1": (act("trial", amount=200), "GO"),
             "t2": (act("trial", amount=900), "BRING"), "s": (act("sign"), "BRING"), "h": (act("hire"), "BRING"),
             "mi": (act("message", irreversible=True), "BRING"), "pi": (act("post", irreversible=True), "GO")}
    acts = [dict(a, id=k) for k, (a, _) in cases.items()]
    got = {r["action"]: r["verdict"] for r in I.evaluate([it], acts)["results"]}
    assert got == {k: want for k, (_, want) in cases.items()}


def test_freshness_reaffirmation_and_basis():
    it = base()
    late = act("message", at="2026-12-20")
    assert v([it], [late]) == ["STALE"]
    assert v([it, I.reaffirm(it, "2026-12-18", SAM)], [late]) == ["GO"]
    assert v([it, I.reaffirm(it, "2026-12-18", I.seed_for("eve"))], [late]) == ["STALE"]      # not the owner
    assert v([it], [act("message")], {"budget": 2500}) == ["STALE"]


def test_revoked_replaced_expired_agent_scope():
    it = base(expires="2026-12-10")
    assert v([it, I.revoke(it, "2026-12-03", SAM)], [act("message")]) == ["NO"]
    new = base(id="i2", replaces="i", at="2026-12-04")
    assert v([it, new], [act("message")]) == ["NO"]
    assert v([it], [act("message", at="2026-12-11")]) == ["NO"]
    assert v([it], [act("message", agent="other")]) == ["NO"]
    assert v([it], [act("message", scope="finance")]) == ["NO"]
    assert v([it], [act("message", scope="hiring/design")]) == ["GO"]


def test_duplicate_action_ids_are_refused():
    import pytest
    with pytest.raises(ValueError, match="unique id"):
        I.evaluate([base()], [act("message"), act("message")])


def test_forged_intention_counts_for_nothing():
    it = base()
    forged = dict(it, authorizes=[{"kind": "sign"}])
    assert v([forged], [act("message")]) == ["NO"]


def test_command_line_workflow(tmp_path, capsys):
    import argparse
    from contradish import cli_intent, cli_responsibility
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_intent.register(sub)
    cli_responsibility.register(sub)
    k = str(tmp_path / "sam.key")
    cli_responsibility.dispatch(p.parse_args(["responsibility", "keygen", "sam", "--out", k]))
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"id": "i", "owner": "sam", "scope": "hiring", "pursued_by": ["bot"],
                                "authorizes": [{"kind": "message"}], "reaffirm_days": 14, "at": "2026-12-01"}))
    cli_intent.dispatch(p.parse_args(["intent", "new", str(spec), "--key", k, "--out", str(tmp_path / "i.json")]))
    cli_intent.dispatch(p.parse_args(["intent", "reaffirm", str(tmp_path / "i.json"), "--key", k, "--at",
                                      "2026-12-12", "--out", str(tmp_path / "r.json")]))
    recs = [json.loads((tmp_path / f).read_text()) for f in ("i.json", "r.json")]
    assert v(recs, [act("message", at="2026-12-20")]) == ["GO"]
    assert "reaffirmed i" in capsys.readouterr().out


def test_certificate_and_independent_checker(tmp_path):
    w = json.load(open(os.path.join(HERE, "contradish", "templates", "intent_example.json")))
    cert = I.certify(w["records"], w["actions"], w["facts"])
    assert IC.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert IC.main([str(p)]) == 0
    ids = [r["action"] for r in cert["result"]["results"]]

    def forged(f):
        x = copy.deepcopy(cert)
        f(x)
        x["digest"] = hashlib.sha256(I.canon({k: v for k, v in x.items() if k != "digest"})).hexdigest()
        return IC.check(x)
    assert forged(lambda x: x["result"]["results"][ids.index("sign-brightline")].update(verdict="GO",
                                                                                          responsible="maya"))
    assert forged(lambda x: x["result"]["results"][ids.index("quote-in-january")].update(verdict="GO"))
    assert forged(lambda x: x["result"]["results"][ids.index("trial-300")].update(responsible="agent-procure"))


def test_random_certificates_agree():
    import random
    rng = random.Random(4)
    for _ in range(80):
        x = I.random_world(rng)
        assert IC.check(I.certify(x["records"], x["actions"], x["facts"])) == []


def test_properties():
    r = I.theory(n=120, seed=7)
    assert r["verdict"] == "HOLDS", r["failures"]
    assert all(r["verdicts"].get(k) for k in ("GO", "BRING", "STALE", "NO"))
