import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_register_is_well_formed_and_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "claims.py"), "--check"], capture_output=True,
                       text=True)
    assert r.returncode == 0, r.stdout


def test_register_records_results_against_its_own_claims():
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import claims as C
    cs = C.load()
    assert sum(bool(c["against"]) for c in cs) >= 14
    assert any(c["status"] == "open" and c["id"] == "evaluator-independence" for c in cs)
