"""Decisions that outlive their present (docs/STALE.md): four times, stamps, the five verdicts, the events named,
sweeps across agents, the Gate, certificates and the independent checker, and the properties on random histories."""
import copy
import json
import os

import pytest

from contradish import kernel as K
from contradish import stale as T
from contradish import stale_check as TC

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_times_and_as_of():
    assert T.t("2026-11-20") == "2026-11-20T00:00:00Z"
    assert T.t("2026-11-20T10:00:00-07:00") == "2026-11-20T17:00:00Z"
    with pytest.raises(ValueError):
        T.t("yesterday")
    e = {"id": "x", "at": "2026-11-25", "effective_from": "2026-12-01", "known_at": "2026-11-25"}
    assert T.as_of([e], "2026-11-30") == [] and T.as_of([e], "2026-12-01") == [e]
    late = {"id": "y", "at": "2026-11-18", "known_at": "2026-11-22"}
    assert T.as_of([late], "2026-11-20", "2026-11-20") == [] and T.as_of([late], "2026-11-20") == [late]


def test_demo_verdicts_and_grouping():
    w = T.demo_world()
    sw = T.sweep(w["stamps"], w["law"], w["events"], w["tables"], now="2026-12-03")
    v = {r["action"]: r for r in sw["results"]}
    assert v["rx-101"]["verdict"] == v["rx-102"]["verdict"] == "STALE"
    assert v["rx-101"]["should_have_been"] == "hold: no refills left"
    assert [e["id"] for e in v["rx-101"]["late_events"]] == ["r2"]
    assert v["rx-103"]["verdict"] == "SUPERSEDED" and sorted(e["id"] for e in v["rx-103"]["since"]) == ["o1", "r3"]
    assert v["rx-104"]["verdict"] == "STANDS"
    first = sw["by_event"][0]
    assert first["event"]["id"] == "r2" and {d["agent"] for d in first["decisions"]} == {"agent-a", "agent-b"}
    assert "STALE" in T.demo()


def test_should_have_asked_and_misrecorded():
    law = {"schema": K.SCHEMA, "components": {"limit": {"kind": "rule", "owners": ["a", "b"], "initial": 3}}}
    tables = {"t": {"rules": [{"when": {"days": {">": {"ref": "limit"}}}, "then": "hold"}], "default": "go"}}
    ev = [{"id": "a1", "by": "a", "op": "set", "target": "limit", "value": 7, "at": "2026-11-01"},
          {"id": "b1", "by": "b", "op": "set", "target": "limit", "value": 3, "at": "2026-11-02",
           "known_at": "2026-11-20"}]
    st = T.stamp(law, ev, tables, {"id": "x", "table": "t", "situation": {"days": 5}}, "2026-11-10", "ag")
    assert st["decision"] == "go"
    r = T.revalidate(st, law, ev, tables)
    assert r["verdict"] == "SHOULD_HAVE_ASKED" and r["ask"] == ["a", "b"] and r["late_events"][0]["id"] == "b1"
    assert T.revalidate(dict(st, decision="hold"), law, ev, tables)["verdict"] == "MISRECORDED"
    hidden = dict(st, basis=[], basis_digest=T._digest([]))        # claims it knew nothing
    assert T.revalidate(hidden, law, ev, tables)["verdict"] == "MISRECORDED"


def test_gate_stamps_and_rechecks():
    from contradish.approval import Gate
    g = Gate()
    g.fact("refills_left", owners=["records"], values=[0, 1, 2])
    g.rule("max_early_days", owners=["owner"], default=3)
    g.table("refill", [{"when": {"refills_left": 0}, "then": "hold"},
                       {"when": {"days_early": {">": {"ref": "max_early_days"}}}, "then": "too early"}], default="release")
    g.answer("refills_left", 2, by="records", at="2026-11-01", known_at="2026-11-01")
    g.answer("max_early_days", 7, by="owner", at="2026-11-25", effective_from="2026-12-01", known_at="2026-11-25")
    r1 = g.check("refill", {"days_early": 5}, id="rx1", at="2026-11-26", agent="a")
    assert r1.decision == "too early"                                  # the 7-day rule is not yet in force
    r2 = g.check("refill", {"days_early": 5}, id="rx2", at="2026-12-02", agent="a")
    assert r2.decision == "release"
    g.answer("refills_left", 0, by="records", at="2026-11-30", known_at="2026-12-03")
    sw = g.recheck([r1.stamp, r2.stamp], now="2026-12-03")
    assert [r["verdict"] for r in sw["results"]] == ["SUPERSEDED", "STALE"]


def test_certificate_and_independent_checker(tmp_path):
    w = json.load(open(os.path.join(HERE, "contradish", "templates", "stale_example.json")))
    cert = T.certify(w["law"], w["events"], w["tables"], w["stamps"], now="2026-12-03")
    assert TC.check(cert) == []
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cert))
    assert TC.main([str(p)]) == 0

    def forged(f):
        x = copy.deepcopy(cert)
        f(x)
        x["digest"] = K.digest({k: v for k, v in x.items() if k != "digest"})
        return TC.check(x)
    assert forged(lambda x: x["result"]["results"][0].update(verdict="STANDS"))
    assert forged(lambda x: x["result"]["results"][0].update(late_events=[]))
    assert forged(lambda x: x["events"][1].update(known_at="2026-11-19"))      # blaming the agents after the fact
    tampered = copy.deepcopy(cert)
    tampered["now"] = "2027-01-01"
    assert any("digest" in m for m in TC.check(tampered))


def test_properties_hold_on_random_histories():
    r = T.theory(n=150, seed=5)
    assert r["verdict"] == "HOLDS", r["failures"]
    assert r["verdicts"]["STALE"] and r["verdicts"]["SUPERSEDED"] and r["verdicts"]["STANDS"]


def test_cli(capsys):
    import argparse
    from contradish import cli_stale
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    cli_stale.register(sub)
    f = os.path.join(HERE, "contradish", "templates", "stale_example.json")
    assert cli_stale.dispatch(p.parse_args(["stale", "check", f, "--now", "2026-12-03"]))
    assert "2 stale" in capsys.readouterr().out
