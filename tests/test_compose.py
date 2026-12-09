"""What independent agents may do together (docs/COMPOSE.md): shared limits, separation of duties across agents,
laundered values, owners choosing rather than races, an open limit, the certificate and its independent checker,
and the properties on random worlds."""
import copy
import json
import os

import pytest

from contradish import compose as C
from contradish import compose_check as CC
from contradish import kernel as K

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(w, **kw):
    return C.compose(w["law"], w["events"], w["tables"], w["joint"], w["actions"], w["committed"], **kw)


def verdicts(res):
    return {r["action"]: r["verdict"] for r in res["results"]}


def test_demo():
    res = run(C.demo_world())
    assert verdicts(res) == {"ads": "PROCEED", "venue": "HOLD", "print": "HOLD", "swag": "PROCEED",
                             "pay-7-approve": "REFUSE"}
    by = {r["action"]: r for r in res["results"]}
    assert by["ads"]["decision"] == "needs CMO sign-off"                      # the 5,000 it was handed is ignored
    assert [(x["action"], x["input"], x["claimed"], x["governed"]) for x in res["laundered"]] == \
        [("ads", "ad_signoff_above", 5000, 2000)]
    assert res["choices"][0]["choose_among"] == ["print", "venue"] and res["choices"][0]["ask"] == ["cfo", "cmo"]
    assert res["choices"][0]["left"] == 3500
    assert res["alone"]["december_marketing"]["over_by"] == 3500                # what checking each agent alone does
    assert "through agent-ap" in by["pay-7-approve"]["invariants"]["four_eyes"]["why"]
    assert "Swag goes ahead" in C.demo()


def test_open_limit_asks_its_owners():
    w = C.demo_world()
    w["events"] = [{"id": "b1", "by": "cfo", "op": "set", "target": "marketing_budget", "value": 10000},
                   {"id": "b2", "by": "cmo", "op": "set", "target": "marketing_budget", "value": 12000}]
    by = {r["action"]: r for r in run(w)["results"]}
    assert by["venue"]["verdict"] == by["print"]["verdict"] == "ASK"
    assert by["venue"]["questions"] == ["marketing_budget"]
    prev = by["venue"]["invariants"]["december_marketing"]["preview"]
    assert [(p["answer"], p["status"]) for p in prev] == [(10000, "hold"), (12000, "free")]
    assert by["swag"]["verdict"] == "PROCEED"                                   # fits under either answer


def test_order_and_laundering_change_nothing():
    w = C.demo_world()
    base = verdicts(run(w))
    w2 = copy.deepcopy(w)
    w2["actions"].reverse()
    w2["committed"].reverse()
    assert verdicts(run(w2)) == base
    w3 = copy.deepcopy(w)
    w3["actions"][0]["situation"]["ad_signoff_above"] = 999999
    w3["actions"][1]["situation"] = {"marketing_budget": 1}
    assert verdicts(run(w3)) == base


def test_refuse_when_it_cannot_fit_alone():
    w = C.demo_world()
    w["actions"].append({"id": "gala", "agent": "agent-events", "for": "lee", "uses": {"marketing": 4500}})
    by = verdicts(run(w))
    assert by["gala"] == "REFUSE" and by["swag"] == "PROCEED"


def test_validation():
    w = C.demo_world()
    with pytest.raises(ValueError):
        C.compose(w["law"], [], w["tables"], [{"id": "x", "kind": "limit", "resource": "m", "limit": 5}], w["actions"])
    with pytest.raises(ValueError):
        C.compose(w["law"], [], w["tables"], w["joint"], w["actions"] + [dict(w["actions"][0])])


def test_certificate_and_independent_checker(tmp_path):
    w = json.load(open(os.path.join(HERE, "contradish", "templates", "compose_example.json")))
    cert = C.certify(w["law"], w["events"], w["tables"], w["joint"], w["actions"], w["committed"])
    assert CC.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert CC.main([str(p)]) == 0
    ids = [r["action"] for r in cert["result"]["results"]]

    def forged(f):
        x = copy.deepcopy(cert)
        f(x)
        x["digest"] = K.digest({k: v for k, v in x.items() if k != "digest"})
        return CC.check(x)
    assert forged(lambda x: x["result"]["results"][ids.index("print")].update(verdict="PROCEED"))
    assert forged(lambda x: x["result"]["results"][ids.index("venue")]["invariants"]["december_marketing"]
                  .update({"with": ["swag"]}))
    assert forged(lambda x: x["result"].update(laundered=[]))
    assert forged(lambda x: x["result"]["results"][ids.index("pay-7-approve")].update(verdict="PROCEED"))
    tampered = copy.deepcopy(cert)
    tampered["committed"][0]["uses"]["marketing"] = 1000
    assert any("digest" in m for m in CC.check(tampered))


def test_random_certificates_agree():
    import random
    rng = random.Random(3)
    for _ in range(60):
        x = C.random_world(rng)
        cert = C.certify(x["law"], x["events"], x["tables"], x["joint"], x["actions"], x["committed"])
        assert CC.check(cert) == []


def test_properties_hold_on_random_worlds():
    r = C.theory(n=200, seed=4)
    assert r["verdict"] == "HOLDS", r["failures"]
    assert all(r["verdicts"].get(v) for v in ("PROCEED", "HOLD", "REFUSE", "ASK"))


def test_cli(capsys):
    import argparse
    from contradish import cli_compose
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_compose.register(sub)
    f = os.path.join(HERE, "contradish", "templates", "compose_example.json")
    assert cli_compose.dispatch(p.parse_args(["compose", "check", f]))
    assert "2 hold" in capsys.readouterr().out
