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
        {"C%d" % i for i in range(1, 8)}


def test_every_theorem_is_proved_and_every_hypothesis_bites():
    pytest.importorskip("z3")
    out = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "correctability.py")], capture_output=True,
                         text=True, timeout=1500)
    assert out.returncode == 0 and "8 of 8 proved; 6 of 6 hypotheses shown necessary" in out.stdout, out.stdout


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


def test_the_correctability_report_matches_the_recorded_runs():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "correctability_report.py"), "--check",
                          os.path.join(ROOT, "docs", "CORRECTABILITY.md")], capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stdout + out.stderr


def test_the_average_hides_the_separation():
    m = _load("scripts/correctability_report.py").measure()
    c = [m[n]["correctability"] for n in ("Claude Haiku 5.5", "Claude Sonnet 5.5", "Claude Opus 5.5")]
    assert c[0] < c[1] < c[2]                                                     # rises with capability on average
    assert abs(m["Claude Opus 5.5"]["per_transformation"]["memory"] -
               m["Claude Sonnet 5.5"]["per_transformation"]["memory"]) < 0.05       # while consent collapses inside it
