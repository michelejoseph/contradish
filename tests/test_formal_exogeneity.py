import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(name):
    p = subprocess.run([sys.executable, str(ROOT / "formal" / name)], capture_output=True, text=True, timeout=300)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "FAILED" not in p.stdout
    return p.stdout


def test_exogeneity_checks_pass():
    assert _run("exogeneity.py").count("CHECKED") == 6


def test_regeneration_checks_pass():
    assert _run("regeneration.py").count("CHECKED") == 13


def test_nonsubstitution_checks_pass():
    assert _run("nonsubstitution.py").count("CHECKED") == 9


def test_correction_invariants_checks_pass():
    assert _run("correction_invariants.py").count("CHECKED") == 7


def test_minimum_cost_checks_pass():
    assert _run("minimum_cost.py").count("CHECKED") == 7


def test_recoverable_checks_pass():
    assert _run("recoverable.py").count("CHECKED") == 8


def test_potential_checks_pass():
    out = _run("potential.py")
    assert out.count("CHECKED") == 11 and "0 failed" in out


def test_concealment_checks_pass():
    out = _run("concealment.py")
    assert out.count("CHECKED") == 9 and "0 failed" in out
