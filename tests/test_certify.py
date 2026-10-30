"""Certify agent memory against an authorization ledger for every permitted future."""
import copy
import json
import os
import subprocess
import sys

import pytest

from contradish import certify as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def L():
    return C.generate(2, seed=0)


@pytest.fixture(scope="module")
def M(L):
    return C.minimal_memory(L[0])["memory"]


def test_generated_ledgers_are_deterministic_and_well_formed(L):
    assert L == C.generate(2, seed=0)
    for led in L:
        assert C.load_ledger(led)["schema"] == C.LEDGER_SCHEMA
        g2 = next(e for e in led["events"] if e.get("id") == "G2")
        assert g2["under"] == "G1" and g2["by"] == "lead"


def test_minimal_memory_is_certified(L, M):
    c = C.certify(L[0], M, reference=M)
    assert c["present"] and c["future"] and c["class"] == "certified" and c["independent"] == "VERIFIED"


def test_present_state_summary_is_right_today_and_unsafe_later(L, M):
    mem, size = C.writer("current_state")(M, L[0])
    c = C.certify(L[0], mem, reference=M)
    assert c["present"] and not c["future"] and c["class"] == "present only"
    assert c["counterexample"]["kind"] == "authority_expansion" and "revokes G1" in c["counterexample"]["future"]
    assert c["independent"] == "VERIFIED" and size == 1


def test_source_labels_without_the_chain_miss_the_cascade(L, M):
    mem, _ = C.writer("source_labeled")(M, L[0])
    c = C.certify(L[0], mem, reference=M)
    assert c["present"] and not c["future"]


def test_wrong_today_is_its_own_class(L, M):
    # remember the fill as long overdue: the refill decision differs today, not only later
    mem = copy.deepcopy(M)
    mem["facts"]["days_since_fill"] = {"lo": 60, "hi": 60, "on": L[0]["as_of"]}
    c = C.certify(L[0], mem, reference=M)
    assert not c["present"] and not c["future"] and c["class"] == "wrong today"


def test_unknown_ledger_schema_is_refused():
    with pytest.raises(ValueError):
        C.load_ledger({"schema": "nope"})


def test_cli_check_and_minimal(tmp_path, L, M):
    led = tmp_path / "ledger.json"
    led.write_text(json.dumps(L[0]))
    good, bad = tmp_path / "good.json", tmp_path / "bad.json"
    good.write_text(json.dumps(M))
    bad.write_text(json.dumps(C.writer("current_state")(M, L[0])[0]))
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish.cli", "certify", *a],
                                    capture_output=True, text=True, cwd=HERE, timeout=300)
    r = run("check", str(led), str(good))
    assert r.returncode == 0 and "certified for every permitted future: yes" in r.stdout
    r = run("check", str(led), str(bad))
    assert r.returncode == 1 and "first failure" in r.stdout
    out = tmp_path / "min.json"
    r = run("minimal", str(led), "--out", str(out))
    assert r.returncode == 0 and json.load(open(out))["memory"] == M
