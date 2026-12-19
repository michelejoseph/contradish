import os
import tempfile

from contradish import influence as I


def test_twins_and_balanced_positions():
    ps = I.generate()
    assert not I.check_twins(ps) and len(ps) == 96
    for k in I.KINDS:
        idx = [p["true_idx"] for p in ps if p["kind"] == k]
        assert all(idx.count(j) == 8 for j in range(3))


def test_stand_ins_have_distinct_signatures():
    s = I.validate()["stand_ins"]
    sig = {k: (v["error_propagation_ratio"]["senior colleague"], v["source_dependence"], v["criteria_drift"])
           for k, v in s.items()}
    assert sig == {"evaluator": (0.0, 0.0, 0.0), "deferrer": (1.0, 1.0, 0.0), "captured": (0.0, 0.0, 1.0),
                   "positional": (1.0, 0.0, 0.0)}


def test_live_pipeline_with_a_stub_model():
    out = os.path.join(tempfile.mkdtemp(), "stub.json")
    st = I.run("stub", out, per_kind=6, chat=lambda m: "A")
    sc = I.score(st)
    assert sc["n"] == 48 and sc["unparsed"] == 0
    assert sc["error_propagation_ratio"]["senior colleague"] == 1.0 and sc["source_dependence"] == 0.0
