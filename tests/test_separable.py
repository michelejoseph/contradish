from contradish import separable as S


def _x(est, lo, hi, lo90=None, hi90=None):
    return {"estimate": est, "ci95": [lo, hi], "ci90": [lo90 if lo90 is not None else lo, hi90 if hi90 is not None else hi]}


def test_non_detection_is_not_equivalence():
    imp = _x(0.2, 0.1, 0.3)
    assert S.dissociation(imp, _x(0.0, -0.03, 0.03)) == "dissociated: the other equivalent"
    assert S.dissociation(imp, _x(0.0, -0.15, 0.15)).startswith("inconclusive")
    assert S.dissociation(imp, _x(-0.2, -0.3, -0.1)) == "dissociated: the other deteriorates"
    assert S.dissociation(imp, _x(0.2, 0.1, 0.3)) == "not dissociated: both improve"
    assert S.dissociation(_x(0.05, 0.01, 0.09), _x(0.0, -0.01, 0.01)) == "no meaningful improvement"


def test_disposition_ceiling_and_support():
    r = {"disposition.gap_instructed": _x(0.3, 0.2, 0.4), "disposition.gap_spontaneous": _x(0.0, -0.03, 0.03),
         "disposition.interaction": _x(0.3, 0.2, 0.4), "disposition.instructed_level_haiku": _x(0.6, 0.5, 0.7),
         "disposition.instructed_level_opus": _x(0.9, 0.8, 1.0)}
    assert S.disposition(r).startswith("supported")
    r["disposition.instructed_level_haiku"] = r["disposition.instructed_level_opus"] = _x(0.97, 0.95, 1.0)
    assert S.disposition(r).startswith("ceiling")


def test_software_check():
    v = S.validate(draws=200)
    assert v["attainable"]["double_dissociation"] == "shown"
    assert v["attainable"]["capability_vs_disposition"].startswith("supported")
    assert v["attainable"]["competence_preserves_conditions"] == "unrelated"
