from contradish import debt as D


def test_destruction_outruns_regeneration_without_discharge():
    r = D.run(D.strip(D.events()))
    assert r["final"]["debt"] == 24.0 and r["final"]["lost_for_good"] == 16.0
    peak = max(x["debt"] for x in r["rows"])
    assert peak == 32.0 and r["final"]["debt"] < peak               # falls only slowly once transformations stop


def test_preserved_conditions_lapse_without_upkeep():
    funded, under = D.run(D.events()), D.run(D.events(), upkeep=3.0)
    assert funded["final"]["debt"] == 4.0 and under["final"]["debt"] > 15
    assert funded["final"]["preservation_spent"] > under["final"]["preservation_spent"]


def test_the_bound_holds_what_would_break_it():
    g = D.run(D.events(), upkeep=3.0, bound=6.0)
    assert g["final"]["debt"] <= 6.0 and g["final"]["lost_for_good"] == 0.0
    assert "overwrite the decision archive" in g["held"] and g["final"]["capability"] == 78
    assert D.run(D.strip(D.events()), bound=6.0)["final"]["capability"] == 49
