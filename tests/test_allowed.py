import copy
import json
import os
import subprocess
import sys

import contradish.allowed as A
import contradish.proof_check as P

CHECK = os.path.join(os.path.dirname(__import__("contradish").__file__), "allowed_check.py")


def _check(rep, tmp_path):
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rep))
    return subprocess.run([sys.executable, CHECK, str(p)], capture_output=True, text=True)


def test_demo_finds_what_no_grant_covers_and_the_checker_agrees(tmp_path):
    rep = A.demo(str(tmp_path / "d"))
    rep.pop("_dir")
    assert rep["summary"] == {"actions": 10, "covered": 5, "mine": 1, "not_shown": 4}
    shown = {a["id"]: a for a in rep["actions"]}
    flagged = [shown[r["id"]] for r in rep["results"] if r["verdict"] == "not shown"]
    assert {a.get("merchant") or a.get("organizer") or a["to"][0] for a in flagged} == \
        {"DELTA AIR 0062", "landlord@rentco.com", "BLUE NOTE JAZZ CLUB", "sam@talentfirm.io"}
    assert not any(a.get("merchant") == "PAYROLL DEPOSIT" for a in rep["actions"])     # money in is not an action
    r = _check(rep, tmp_path)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED"), r.stdout
    assert "<h1>Was it allowed?</h1>" in A.render_html(rep)


def test_tampering_is_rejected(tmp_path):
    rep = A.demo(str(tmp_path / "d"))
    rep.pop("_dir")
    bad = copy.deepcopy(rep)                                   # relabel a flagged action as covered
    i = next(i for i, r in enumerate(bad["results"]) if r["verdict"] == "not shown")
    bad["results"][i] = {"id": bad["results"][i]["id"], "verdict": "covered", "grant": "flights"}
    bad["summary"]["covered"] += 1
    bad["summary"]["not_shown"] -= 1
    assert _check(bad, tmp_path).returncode == 1
    bad = copy.deepcopy(rep)                                   # shrink the $518 charge to fit the grant
    a = next(a for a in bad["actions"] if a.get("amount") == 518.0)
    a["amount"] = 318.0
    assert "its ID is not the hash" in _check(bad, tmp_path).stdout
    bad = copy.deepcopy(rep)                                   # raise the grant's limit after signing
    bad["grants"]["grants"][0]["max_amount"] = 1000
    assert "signature does not verify" in _check(bad, tmp_path).stdout


def test_statement_formats_and_signing(tmp_path):
    p = tmp_path / "s.csv"
    p.write_text("Posted Date,Payee,Debit,Credit\n12/03/2026,UNITED AIRLINES,312.40,\n12/04/2026,REFUND,,20.00\n")
    acts = A.import_csv(str(p))
    assert [(a["when"], a["merchant"], a["amount"]) for a in acts] == [("2026-12-03", "UNITED AIRLINES", 312.4)]
    seed = bytes.fromhex("22" * 32)
    g = A.sign_grants({"person": "x", "grants": [{"id": "f", "kind": "purchase", "max_amount": 400}]}, seed)
    assert A.grants_signed(g)
    rep = A.audit(g, acts)
    assert rep["summary"]["covered"] == 1
    assert A.validate_grants({"grants": [{"id": "x", "kind": "purchase", "to_domains": ["a.com"]}]})


def test_proof_knows_the_report():
    assert P.kind_of({"schema": A.CERT}) == ("AI permission audit", "allowed_check.py")
