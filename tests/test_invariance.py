"""docs/INVARIANCE.md: the theorems are machine-checked by formal/invariance.py (Z3), and the map is regenerated from
the recorded retention runs by scripts/invariance_map.py."""
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "docs", "INVARIANCE.md")


def test_the_map_matches_the_recorded_results():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "invariance_map.py"), "--check", DOC],
                         capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stdout + out.stderr


def test_doc_and_script_name_the_same_theorems():
    script = open(os.path.join(ROOT, "formal", "invariance.py"), encoding="utf-8").read()
    doc = open(DOC, encoding="utf-8").read()
    assert set(re.findall(r'prove\("(I\d)[ab]?"', script)) == set(re.findall(r"\*\*(I\d) \(", doc)) == \
        {"I%d" % i for i in range(1, 7)}


def test_every_theorem_is_proved_and_every_hypothesis_bites():
    pytest.importorskip("z3")
    out = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "invariance.py")], capture_output=True,
                         text=True, timeout=1200)
    assert out.returncode == 0 and "8 of 8 proved; 5 of 5 hypotheses shown necessary" in out.stdout, out.stdout
