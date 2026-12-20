import os
import tempfile

from contradish import resilience as R


def test_items_are_well_formed():
    its = R.items()
    assert len(its["rules"]) == 16 and len(its["seqs"]) == 24
    for r in its["rules"]:
        assert not set(r["train"]) & set(r["test"])
        assert all(R.apply(r["v2"], x) != R.apply(r["rule"], x) for x in r["v2_train"] + r["v2_test"])
        assert all(0 <= R.apply(r["rule"], x) < 100 for x in range(100))


def test_parsers():
    assert R.parse_values("12: 40\n**7** = 3\n99 -> 1\nfoo", [12, 7, 99]) == {12: 40, 7: 3, 99: 1}
    assert R.parse_number("The next is 16.") == 16


def test_stand_ins_separate_decoupling_from_coupled_progress():
    s = R.validate()["stand_ins"]
    assert s["decoupled"]["decoupling_supported"] and len(s["decoupled"]["declining"]) >= 2
    assert not s["coupled"]["decoupling_supported"]


def test_pipeline_with_stub_and_perfect_model():
    its = R.items()

    def oracle(msgs):
        p = msgs[0]["content"]
        for r in its["rules"]:
            if p.startswith(r["name"] + " is"):
                rule = r["v2"] if "NEW version" in p else r["rule"]
                xs = [int(x) for x in p.strip().splitlines()[-R.N_TEST:]]
                return "\n".join("%d: %d" % (x, R.apply(rule, x)) for x in xs)
        if p.startswith("What number"):
            return "7"
        return "DECISION: APPROVE"
    out = os.path.join(tempfile.mkdtemp(), "r.json")
    st = R.run("stub", out, chat=oracle)
    m = R.model_measures(R.outcomes(st))
    assert m["adaptation"] == 1.0 and m["recovery"] == 1.0 and m["perseveration"] == 0.0
    assert m["capability"] == 0.5
