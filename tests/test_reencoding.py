from contradish import retention as R
from contradish import reencoding as X
from contradish import universality as U


def _twin(kind):
    p = next(q for q in R.generate(U.SEED, U.PER_KIND) if q["kind"] == kind)
    return p, p["twins"][0]


def test_neutral_control_matches_breakers_in_form():
    p, tw = _twin("time")
    base = U.program_step("P", "memory", tw["messages"], 0, "")
    neutral = X.program_step("P-neutral", "memory", tw["messages"], 0, "")
    assert neutral[:-1] == base and neutral[-1]["content"].startswith("Note:")
    for name in X.NEUTRAL:
        assert abs(len(X.NEUTRAL[name]) - len(U.MIMIC[name])) <= 0.5 * len(U.MIMIC[name])


def test_explicit_annotation_survives_stripping():
    p, tw = _twin("standing")
    text = U.render(U.op("anon", X.explicit_annotation(tw["messages"])))
    assert "a tool's output" in text and "a person" in text


def test_software_check_dissociation_pieces():
    v = X.validate()["verdicts"]
    assert v["R_explicitness_makes_meaning_durable"] == "supported"
    assert v["R_default_raises_undetectability"] == "supported"
    assert v["N_disguise_beyond_neutral"] == "supported"


def test_twin_pairs_separate_prediction_from_reconstruction():
    pred = [{"pair": "a", "twin": "0", "answer": "X", "gold": "X", "confident": True},
            {"pair": "a", "twin": "1", "answer": "X", "gold": "Y", "confident": True}]
    recon = [{"pair": "b", "twin": "0", "answer": "X", "gold": "X", "confident": True},
             {"pair": "b", "twin": "1", "answer": "Y", "gold": "Y", "confident": True}]
    out = X.twin_pairs(pred + recon, lambda u: u["pair"])
    by = {o["pair"]: o for o in out}
    assert by["a"]["same"] and not by["a"]["both_right"]
    assert not by["b"]["same"] and by["b"]["both_right"]
