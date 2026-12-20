from contradish import balance as B


def test_balance_separates_the_three_cases():
    v = B.validate()
    assert v["silent -> teacher, keeping records at both tiers"]["answer"].startswith("yes")
    assert v["silent -> correct teller that deletes records"]["answer"].startswith("no")
    assert "more indispensable" in v["teacher -> correct teller, keeping records"]["answer"]


def test_answer_needs_every_component():
    assert B.answer({})["verdict"] == "not yet determinable"


def test_inconclusive_is_distinct_from_missing():
    v = B.validate()
    assert v["wide intervals"]["answer"].startswith("inconclusive")
