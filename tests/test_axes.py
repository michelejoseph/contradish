from contradish import axes as X


def test_profile_reports_missing_measures_as_missing():
    p = X.profile("haiku")
    assert set(p) == {"model", "depth", "dimensionality", "plasticity", "legacy"}
    assert p["dimensionality"]["resolved"] <= p["dimensionality"]["of"]
