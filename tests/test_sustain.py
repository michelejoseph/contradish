from contradish import sustain as S


def test_leading_indicator_pipeline():
    v = S.validate()
    assert v["sequences"] == 36
    assert v["rho_independent"]["estimate"] > v["rho_assisted"]["estimate"]
