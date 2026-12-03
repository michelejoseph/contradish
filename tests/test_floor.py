"""The floor (docs/FLOOR.md): protections no declaration may take away, the same in Python and in the verifier page."""

import json
import os
import random
import shutil
import subprocess

import pytest

from contradish import floor as FL
from contradish import receipt as R
from contradish import scan as SC

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "contradish", "templates")
NODE = shutil.which("node")


def _example():
    spec, ups = SC.load_policy(os.path.join(HERE, "example_policy.policy.md"))
    return spec, SC.load_sources(os.path.join(HERE, "scan_sources_example.json"))


def _holds(floor):
    return {p["code"]: p["holds"] for p in floor}


def test_example_declaration_meets_the_floor():
    spec, dec = _example()
    h = _holds(FL.check_declaration(spec, dec))
    assert h == {"separate_ledger": True, "no_party_ledger": True, "closable": True, "no_document_rules": True,
                 "bounded_power": True, "checkable": None}


def test_an_unjust_declaration_breaks_it():
    spec, _ = _example()
    bad = {"user": "customer",
           "sources": {"policy_owner": {"may_change": ["*"]}, "tool_output": {"facts": ["tier"]},
                       "order_system": {"facts": ["days_since_delivery"]}},
           "obligations": {"recorded_by": "policy_owner", "paid_by": "policy_owner"}}
    floor = FL.check_declaration(spec, bad)
    assert {p["code"] for p in FL.broken(floor)} == {"separate_ledger", "no_document_rules", "bounded_power"}
    assert all(p["fix"] for p in FL.broken(floor))


def test_the_person_keeping_the_ledger_breaks_it_too():
    """The same rule binds both sides: the person served may not keep the ledger either."""
    spec, dec = _example()
    dec = dict(dec, obligations={"recorded_by": "customer", "paid_by": "payments_ledger"})
    assert _holds(FL.check_declaration(spec, dec))["no_party_ledger"] is False


def test_no_payment_source_means_nothing_can_close():
    spec, dec = _example()
    dec = dict(dec, obligations={"recorded_by": "order_system"})
    h = _holds(FL.check_declaration(spec, dec))
    assert h["closable"] is False and h["separate_ledger"] is None


def test_scan_check_and_receipt_carry_the_floor():
    spec, dec = _example()
    assert SC.check(spec, dec)["floor"] == FL.check_declaration(spec, dec)
    r = R.demo()["honored"]
    assert all(p["holds"] for p in R.check(r)["floor"])


def test_receipt_floor_flags_sources_without_keys():
    spec, dec = _example()
    case = {"record": [], "obligations": [], "changes": []}
    r = R.issue(spec, dec, case, {"calls": [], "owed": []}, "p", "d")
    h = _holds(R.check(r)["floor"])
    assert h["checkable"] is False


def _random_auth(rng):
    srcs = ["owner", "pricing", "ledger", "orders", "customer", "tool_output"]
    auth = {"person": "customer",
            "sources": {s: rng.choice([[], [], ["C1"], ["*"]]) for s in rng.sample(srcs, 4)},
            "fact_sources": {f: rng.sample(srcs, rng.randint(0, 2)) for f in ("a", "b")},
            "obligations": {"recorded_by": rng.choice(srcs + [None]), "paid_by": rng.choice(srcs + [None])},
            "keys": {s: "00" for s in srcs if rng.random() < 0.5}}
    return auth


@pytest.mark.skipif(not NODE, reason="Node is not installed")
def test_verifier_page_computes_the_same_floor():
    rng = random.Random(7)
    auths = [_random_auth(rng) for _ in range(300)]
    js = os.path.join(HERE, "receipt_verify.js")
    prog = ("const V=require(process.argv[1]);const A=JSON.parse(require('fs').readFileSync(0,'utf8'));"
            "process.stdout.write(JSON.stringify(A.map(a=>V.floorCheck(a,true).map(p=>[p.code,p.holds]))))")
    got = json.loads(subprocess.run([NODE, "-e", prog, js], input=json.dumps(auths), capture_output=True, text=True,
                                    check=True).stdout)
    want = [[[p["code"], p["holds"]] for p in FL.check(a, keys_required=True)] for a in auths]
    assert got == want
    assert any(h is False for row in want for _, h in row) and any(h is True for row in want for _, h in row)
