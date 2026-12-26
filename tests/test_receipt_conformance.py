"""contradish.receipt/1 is frozen (docs/SPEC-receipt-1.md): both checkers must give every vector's answer, and the
issuer must only ever emit receipts both checkers accept."""
import importlib.util
import json
import os
import shutil

import pytest

from contradish import proof as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("_run_receipt", os.path.join(ROOT, "conformance", "run_receipt.py"))
RUN = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RUN)
with open(RUN.VECTORS, encoding="utf-8") as f:
    VECTORS = json.load(f)["vectors"]
NODE = shutil.which("node")


def _agree(answer, want):
    return answer["valid"] == want["valid"] and (not want["valid"] or answer["verdict"] == want["verdict"])


@pytest.mark.parametrize("v", VECTORS, ids=[v["name"] for v in VECTORS])
def test_python_checker(v):
    assert _agree(RUN.builtin(v["receipt"]), v["expect"])


@pytest.mark.skipif(not NODE, reason="node not installed")
def test_verify_page():
    for v, a in zip(VECTORS, RUN.page_answers([v["receipt"] for v in VECTORS])):
        assert _agree(a, v["expect"]), v["name"]


def test_vectors_are_what_make_writes(tmp_path, monkeypatch):
    """The vectors are generated, deterministically; editing them by hand would show here."""
    monkeypatch.setattr(RUN, "VECTORS", str(tmp_path / "v.json"))
    RUN.make()
    with open(tmp_path / "v.json", encoding="utf-8") as a, open(os.path.join(ROOT, "conformance", "receipt-1.json"),
                                                                 encoding="utf-8") as b:
        assert a.read() == b.read()


def test_every_verdict_is_covered():
    got = {v["expect"]["verdict"] for v in VECTORS if v["expect"]["valid"]}
    assert got == {"allowed", "not allowed", "unsettled", "needs permission"}
    assert sum(not v["expect"]["valid"] for v in VECTORS) >= 20


def _issued():
    """Receipts as the issuer (contradish/research/proof.py) makes them, one per verdict and shape it can produce."""
    from tests.test_proof import _receipt
    cases = [dict(), dict(approvers=["@mossaka"]), dict(merged_by="mossaka"), dict(merged_by="copilot-swe-agent[bot]"),
             dict(owners=("@o/team",)), dict(owners=("@o/team",), teams={"@o/team": ["@lpcox"]}), dict(merged_by=None),
             dict(merged_by=None, approvers=["@mossaka"], commit="old"), dict(merged_by=None, approvers=["@mossaka"])]
    return [_receipt(**kw) for kw in cases]


def test_the_issuer_emits_only_valid_receipts():
    for rc in _issued():
        assert R._checker().check(rc) == [], rc["verdict"]


@pytest.mark.skipif(not NODE, reason="node not installed")
def test_the_verify_page_accepts_what_the_issuer_emits():
    issued = _issued()
    for rc, a in zip(issued, RUN.page_answers([json.dumps(rc) for rc in issued])):
        assert a == {"valid": True, "verdict": rc["verdict"]}
