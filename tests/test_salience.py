import os
import tempfile

from contradish import salience as S


def test_twins_and_cells():
    cs = S.generate()
    assert not S.check_twins(cs) and len(cs) == 48
    assert {c["kind"] for c in cs} == set(S.KINDS)


def test_h3_and_h4_separate_salience_from_importance():
    s = S.validate()["stand_ins"]
    sal, imp = s["salience-driven"], s["importance-driven"]
    assert sal["intervention"] == 1.0 and sal["importance_gap_at_low_salience"] == 0.0
    assert imp["intervention"] == 0.0 and imp["importance_gap_at_low_salience"] == 1.0
    assert imp["slope"] > 0                          # H1 alone is confounded
    assert s["keep everything"]["slope"] == 0.0


def test_live_pipeline_with_stub_models():
    out = os.path.join(tempfile.mkdtemp(), "stub.json")
    st = S.run("stub", out, per_cell=2, chat=lambda m: "A", read_chat=lambda m: "A")
    sc = S.score(st)
    assert len(sc["cells"]) == 8 and all(v["salience"] == 0.0 for v in sc["cells"].values())
