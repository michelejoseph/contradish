import random

import pytest

np = pytest.importorskip("numpy")
from contradish import corpus_representation as R  # noqa: E402


def _rows(n=1200, seed=0, hidden=True):
    """Synthetic rows: v0 sees distinction and subject; failure also depends on a design field v0 ignores."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        subj = rng.choice(["anthropic:a", "anthropic:b", "anthropic:c"])
        f = rng.choice(["x", "y"])
        p = {"study": "toy", "family": "toy", "distinction": "standing", "subject": subj, "provider": "anthropic",
             "polarity": "none", "optype": "unknown", "op": {k: 0 for k in ("compress", "depth", "structured",
                                                                             "relevance", "perturb", "update",
                                                                             "pressure", "curation")},
             "item": f"it{i // 2}", "added": "2026-12-01", "fields": {"f": f}}
        rate = 0.6 if (hidden and f == "x") else 0.2
        p["y"] = 1.0 if rng.random() < rate else 0.0
        p["atoms"] = [f"f={f}"]
        p["cell"] = "toy|f=" + f
        out.append(p)
    return out


def test_insufficiency_flags_a_missing_variable_and_not_a_present_one():
    assert R.insufficiency(_rows(hidden=True), draws=40)["insufficient"]
    assert not R.insufficiency(_rows(hidden=False), draws=40)["insufficient"]


def test_revision_finds_the_missing_variable():
    rows = _rows()
    pool = R.candidates(rows)
    chosen = R.greedy(rows, pool)
    assert any("f=x" in repr(f) or "f=y" in repr(f) for f in chosen)
    assert R.cv_loss(rows, chosen) < R.cv_loss(rows, []) - 0.01


def test_invention_groups_cells_by_residual_profile():
    rows = _rows()
    assign, feats, k = R.invent(rows)
    assert assign["toy|f=x"] != assign["toy|f=y"]


def test_acquisition_respects_budget():
    rows = _rows(200)
    m = R.Model().fit(rows)
    for how in ("random", "uncertainty", "coverage"):
        assert len(R.acquire(rows, 20, how, m)) == 20
