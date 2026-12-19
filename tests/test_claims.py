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


def test_the_register_governs_itself():
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import claims as C
    cs = C.load()
    ok = C.decide({"by": "anyone_with_evidence", "claim": "separation", "kind": "downgrade",
                   "evidence": "results/retention/RESULT.md"}, cs)
    assert ok["admitted"]
    self_upgrade = C.decide({"by": "author", "claim": "design", "kind": "upgrade", "evidence": "docs/SOVEREIGNTY.md",
                             "reviewer": "Michele Joseph"}, cs)
    assert not self_upgrade["admitted"]
    late = C.decide({"by": "anyone_with_evidence", "claim": "compounding", "kind": "test",
                     "registered_at": "2027-02-01", "run_at": "2027-01-15"}, cs)
    assert not late["admitted"]
    a = C.authority(cs)
    assert a["declared"] == 1.0 and a["enforced"] == 0.0 and not a["errors"]
