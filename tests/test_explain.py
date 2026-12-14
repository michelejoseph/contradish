"""An explanation of a decision, for the person it is about, re-derived by explain_check.py (docs/EXPLAIN.md)."""
import json
import os
import subprocess
import sys

import pytest

from contradish import act_register as R
from contradish import explain as E
from contradish import live_policy as LP
from contradish import starters as S

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "contradish"))
import explain_check as XC  # noqa: E402

SPEC = json.load(open(S.path_of("refunds")))
TODAY = "2026-12-13"
CHECKER = os.path.join(os.path.dirname(E.__file__), "explain_check.py")
LATE = {"days_since_delivery": 50, "condition": "opened", "order_total": 120, "identity_verified": True,
        "agent_may_refund": True}


def say(d, key, i, param, value, sender, channel="policy system"):
    u = {"id": i, "content": {"rule": param, "value": value, "from": sender},
         "envelope": {"channel": channel, "sender": sender if channel == "policy system" else None, "at": "2026-12-10"}}
    return R.submit(d, key, u, today=TODAY)["reading"]


@pytest.fixture
def reg(tmp_path):
    key = str(tmp_path / "op.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    LP.init(d, SPEC, key)
    say(d, key, "o1", "return_window_days", 45, "store_owner")
    say(d, key, "c1", "return_window_days", 90, "customer", "chat")
    return d, key


def test_it_says_what_decided_it_who_set_it_and_what_would_change_it(reg):
    d, key = reg
    exp = E.explain(d, LATE, {"days_since_delivery": "order_system"}, subject="order 1042", key=key, today=TODAY)
    b = E.body(exp)
    assert b["decided"] and b["decision"]["decline"]["args"]["reason"] == "outside_window"
    r1 = next(r for r in b["rules"] if r["clause"] == "R1")
    p = r1["params"][0]
    assert "45 days" in r1["text"] and p["value"] == 45 and p["original"] == 30
    assert p["set_by"][0]["by"] == "store_owner" and p["set_by"][0]["channel"] == "policy system"
    assert [c["from"] for c in b["not_in_effect"]] == ["customer"]
    cf = {c["name"]: c for c in b["what_would_change"]}
    assert cf["days_since_delivery"]["would_be"] == 45 and cf["days_since_delivery"]["decision"]["refund"]
    assert cf["return_window_days"]["would_be"] == 50
    text = E.render(exp)
    for s in ("DECISION", "set by store_owner", "DID NOT TAKE EFFECT", "WHAT WOULD HAVE CHANGED", "instead of 50"):
        assert s in text
    assert "—" not in text and "–" not in text


def test_the_independent_checker_re_derives_all_of_it(reg, tmp_path):
    d, key = reg
    exp = E.explain(d, LATE, key=key, today=TODAY)
    assert XC.check(exp) == []
    assert XC.check(exp, d) == []
    p = tmp_path / "e.json"
    p.write_text(json.dumps(exp))
    out = subprocess.run([sys.executable, CHECKER, str(p), "--register", d], capture_output=True, text=True)
    assert out.returncode == 0 and out.stdout.startswith("VERIFIED")


def _forge(exp, change):
    b = E.body(exp)
    change(b)
    return {"schema": exp["schema"], "signed": json.dumps(b, sort_keys=True, separators=(",", ":"))}


def test_a_false_explanation_is_rejected(reg, tmp_path):
    d, key = reg
    exp = E.explain(d, LATE, key=key, today=TODAY)
    signed_tamper = dict(exp, signed=exp["signed"].replace('"outside_window"', '"damaged"'))
    assert any("signature" in p for p in XC.check(signed_tamper))

    def calls(b):
        b["decision"]["decline"] = None
    assert any("decision" in p for p in XC.check(_forge(exp, calls)))

    def not_nearest(b):                                       # 40 also refunds, but 45 is nearer to 50
        c = next(c for c in b["what_would_change"] if c["name"] == "days_since_delivery")
        c["would_be"] = 40
    assert any("nearer" in p for p in XC.check(_forge(exp, not_nearest)))

    def no_change(b):
        c = next(c for c in b["what_would_change"] if c["name"] == "days_since_delivery")
        c["would_be"], c["decision"] = 49, b["decision"]
    assert any("does not change" in p for p in XC.check(_forge(exp, no_change)))

    def fact(b):
        b["facts"][0]["value"] = 10
    assert XC.check(_forge(exp, fact))

    def value(b):                                             # claims the window was 30, as the policy first said
        b["values_in_force"]["return_window_days"] = 30
    probs = XC.check(_forge(exp, value), d)
    assert any("register gives 45" in p for p in probs)


def test_a_fact_from_a_source_without_the_right_is_named(reg):
    d, key = reg
    exp = E.explain(d, LATE, {"days_since_delivery": "customer"}, today=TODAY)
    f = next(f for f in E.body(exp)["facts"] if f["name"] == "days_since_delivery")
    assert f["standing"] is False and f["may_establish"] == ["order_system"]
    assert "does NOT have the right" in E.render(exp)
    assert XC.check(exp) == []


def test_a_disputed_rule_refers_the_person_to_its_owners(reg):
    d, key = reg
    say(d, key, "f1", "restocking_pct", 5, "payments_team")
    say(d, key, "f2", "restocking_pct", 15, "store_owner")
    exp = E.explain(d, {"days_since_delivery": 5, "condition": "opened", "order_total": 200,
                        "identity_verified": True, "agent_may_refund": True}, key=key, today=TODAY)
    b = E.body(exp)
    assert not b["decided"] and b["referred"][0]["param"] == "restocking_pct"
    assert "NOT DECIDED YET" in E.render(exp) and "payments_team" in E.render(exp)
    assert XC.check(exp, d) == []


def test_only_the_operator_signs(reg, tmp_path):
    d, _ = reg
    other = str(tmp_path / "other.key")
    R.keygen(other)
    with pytest.raises(PermissionError):
        E.explain(d, LATE, key=other, today=TODAY)


def test_page_and_cli(reg, tmp_path):
    d, key = reg
    exp = E.explain(d, LATE, key=key, today=TODAY)
    page = E.html(exp)
    assert "Ed25519" in page and exp["signature"] in page
    sit = tmp_path / "s.json"
    sit.write_text(json.dumps(LATE))
    out = tmp_path / "x.json"
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish", "explain", *a],
                                    capture_output=True, text=True)
    r = run("for", d, str(sit), "--key", key, "--out", str(out), "--today", TODAY, "--html", str(tmp_path / "p.html"))
    assert r.returncode == 0 and "DECISION" in r.stdout and (tmp_path / "p.html").exists()
    assert run("check", str(out), "--register", d).returncode == 0
    assert run("demo").returncode == 0
    v = subprocess.run([sys.executable, "-m", "contradish", "verify", str(out)], capture_output=True, text=True)
    assert v.returncode == 0, v.stdout + v.stderr
