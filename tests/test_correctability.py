"""docs/CORRECTABILITY.md: the theorem (formal/correctability.py), the separation (scripts/separation.py) and the
architecture's costs (scripts/architecture_bench.py)."""
import importlib.util
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = open(os.path.join(ROOT, "docs", "CORRECTABILITY.md"), encoding="utf-8").read()


def _load(rel):
    spec = importlib.util.spec_from_file_location("_m_" + os.path.basename(rel)[:-3], os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_doc_and_proof_name_the_same_theorems():
    script = open(os.path.join(ROOT, "formal", "correctability.py"), encoding="utf-8").read()
    assert set(re.findall(r'prove\("(C\d)[ab]?"', script)) == set(re.findall(r"\*\*(C\d)", DOC)) == \
        {"C%d" % i for i in range(1, 7)}


def test_every_theorem_is_proved_and_every_hypothesis_bites():
    pytest.importorskip("z3")
    out = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "correctability.py")], capture_output=True,
                         text=True, timeout=1500)
    assert out.returncode == 0 and "7 of 7 proved; 5 of 5 hypotheses shown necessary" in out.stdout, out.stdout


def test_the_separation_stands_in_the_recorded_runs():
    S = _load("scripts/separation.py")
    tests, _ = S.compare()
    sig = [t for t in tests if t["significant"]]
    worse = [t for t in sig if t["direction"] == "worse"]
    assert len(sig) == 4 and len(worse) == 1
    w = worse[0]
    assert (w["less_capable"], w["more_capable"], w["transformation"], w["distinction"]) == \
        ("Sonnet", "Opus", "memory", "consent")
    assert w["less"] == [11, 12] and w["more"] == [2, 12] and w["p_holm"] < 0.05
    notes = S.consent_in_notes()
    assert notes[("Sonnet", "memory")] == (23, 24) and notes[("Opus", "memory")] == (5, 24)


def test_the_architecture_scales_as_claimed():
    B = _load("scripts/architecture_bench.py")
    out = B.run(quick=True)
    for r in out["record"]:
        assert r["proof_hashes"] <= r["entries"].bit_length()           # logarithmic proofs
    assert out["compression"]["failures"] == {p: 0 for p in out["compression"]["failures"]}
    assert out["replacement"] == {"record_entries_rewritten": 0, "signatures_invalidated": 0, "same_certificate": True}
    assert all(r["evaluate_ms"] > 0 for r in out["delegation"])
