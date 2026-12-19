"""docs/INSTITUTIONAL_STATE.md: every theorem is machine-checked by formal/institutional_state.py (Z3), and every key
hypothesis is shown necessary. The doc and the script must name the same theorems."""
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "formal", "institutional_state.py")
DOC = os.path.join(ROOT, "docs", "INSTITUTIONAL_STATE.md")


def test_doc_and_script_name_the_same_theorems():
    script = open(SCRIPT, encoding="utf-8").read()
    doc = open(DOC, encoding="utf-8").read()
    proved = set(re.findall(r'prove\("(T\d+)[ab]?"', script))
    stated = set(re.findall(r"\*\*(T\d+) \(", doc))
    assert proved == stated == {"T%d" % i for i in range(1, 11)}


def test_every_theorem_is_proved_and_every_hypothesis_bites():
    pytest.importorskip("z3")
    out = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, timeout=1200)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "11 of 11 proved; 9 of 9 hypotheses shown necessary" in out.stdout
    assert "NOT PROVED" not in out.stdout and "DOES NOT BITE" not in out.stdout
