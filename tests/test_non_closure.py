import importlib.util
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_documented_and_registered():
    doc = open(os.path.join(ROOT, "docs", "NON_CLOSURE.md"), encoding="utf-8").read()
    for stage in ("access", "recognition", "authority", "reach"):
        assert "**%s**" % stage in doc
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import claims as C
    ids = {c["id"]: c for c in C.load()}
    assert ids["non-closure"]["status"] == "proved"
    assert "self-sealing" in " ".join(ids["register-correction-authority"]["against"])


@pytest.mark.skipif(importlib.util.find_spec("z3") is None, reason="z3-solver not installed")
def test_theorem():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "formal", "non_closure.py")], capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0 and "8/8 results; 4/4 hypotheses shown necessary" in r.stdout
