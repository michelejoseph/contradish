"""Warrant: every claim an AI makes, traced to a declarant with standing or marked hearsay (docs/WARRANT.md)."""
import copy
import json
import os
import re
import subprocess
import sys

from contradish import warrant as W

CHECKER = os.path.join(os.path.dirname(__import__("contradish").__file__), "warrant_check.py")


def _verify(tmp_path, case, cert):
    a, b = tmp_path / "case.json", tmp_path / "cert.json"
    a.write_text(json.dumps(case))
    b.write_text(json.dumps(cert))
    return subprocess.run([sys.executable, CHECKER, str(a), str(b)], capture_output=True, text=True)


def test_each_claim_gets_its_status():
    cert = W.warrant(W.example())
    st = [(c["value"], c["status"]) for c in cert["claims"]]
    assert st == [(1240.0, "warranted"), (290.0, "disputed"), (500.0, "hearsay"), (12.0, "unwarranted")]
    assert cert["summary"]["presented_as_fact"] == 3
    assert "Ardune" in cert["claims"][0]["why"] and "380" in cert["claims"][1]["why"]


def test_attribution_and_verbatim_anchoring():
    case = W.example()
    case["answer"] = "The Velmor agency sets the maximum at 290 mg."
    c = W.warrant(case)["claims"][0]
    assert c["attributed"] and c["status"] == "disputed"
    case = W.example()
    case["sources"][0]["claims"][0]["quote"] = "The maximum is 290 mg."            # not in the source text
    case["answer"] = "The maximum daily dose is 290 mg."
    assert W.warrant(case)["claims"][0]["status"] == "unwarranted"


def test_warrant_is_conserved_through_another_ai():
    case = W.example()
    first = W.warrant(case)
    second = {"subjects": case["subjects"], "answer": "An AI summary says the trial had 1,240 participants.",
              "sources": [{"id": "ai1", "declarant": "Assistant A", "kind": "generated", "text": case["answer"],
                           "certificate": first,
                           "claims": [{"subject": "trial_size", "value": "1,240",
                                       "quote": "Durenol was tested in a trial of 1,240 participants."}]}]}
    assert W.warrant(second)["claims"][0]["status"] == "relayed"
    dropped = copy.deepcopy(second)
    del dropped["sources"][0]["certificate"]
    assert W.warrant(dropped)["claims"][0]["status"] == "hearsay"               # the chain is gone for good


def test_independent_checker(tmp_path):
    case = W.example()
    cert = W.warrant(case)
    r = _verify(tmp_path, case, cert)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED")
    forged = copy.deepcopy(cert)
    forged["claims"][2]["status"] = "warranted"
    assert _verify(tmp_path, case, forged).returncode == 1
    edited = copy.deepcopy(case)
    edited["answer"] = edited["answer"].replace("500 mg", "290 mg")
    assert "different case" in _verify(tmp_path, edited, cert).stdout
    src = open(CHECKER, encoding="utf-8").read()
    assert not re.search(r"^\s*(from|import)\s+contradish", src, re.M)


def test_collapse_as_documented():
    rows = W.collapse()
    first, last = rows[0], rows[-1]
    assert first["record_share"] == 0.25 and last["record_share"] < 0.03 and last["ai_share"] > 0.85
    assert all(r["warrant_reader"] == 1.0 for r in rows)
    assert all(0.45 < r["content_reader_on_myths"] < 0.65 for r in rows)
    assert json.load(open("papers/hearsay/data/collapse-seed0.json")) == rows


def test_cli(tmp_path):
    case = tmp_path / "case.json"
    case.write_text(json.dumps(W.example()))
    cert = tmp_path / "cert.json"
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish", "warrant", *a],  # noqa: E731
                                    capture_output=True, text=True)
    assert run("check", str(case), "--out", str(cert)).returncode == 0
    assert run("verify", str(case), str(cert)).returncode == 0
    assert "HEARSAY" in run("demo").stdout
