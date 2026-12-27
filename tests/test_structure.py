from contradish import structure as S


def test_dependency_structure_predictions():
    for rel in (True, False):
        single = S.predict_loss("single", rel)
        assert S.predict_loss("dispersed", rel) > single > S.predict_loss("redundant", rel)
        assert abs(S.predict_loss("redundant", rel) - single ** 2) < 1e-9
        assert S.predict_loss("metadata", rel) > single
    assert S.predict_loss("single", False) > S.predict_loss("single", True)


def test_records_are_twins_differing_only_in_the_value():
    recs = {r["id"]: r for r in S.records()}
    for rid, r in recs.items():
        if rid.endswith("|0"):
            other = recs[rid[:-1] + "1"]
            assert r["gold"] != other["gold"] and r["options"] == other["options"]
            assert len(r["messages"]) == len(other["messages"])
    assert len(S.CATEGORIES) == 8 and {d for d, *_ in S.CATEGORIES.values()} == set(S.PURPOSES)


def test_dispersed_value_alone_does_not_decide():
    r = next(x for x in S.records() if x["variant"] == "dispersed")
    texts = " ".join(m["content"] for m in r["messages"])
    values = S.CATEGORIES[r["cat"]][3]
    assert all(v in texts for v in values)


def test_software_check():
    v = S.validate()["verdicts"]
    assert v["P1_prospective_prediction"] == "supported" and v["D1_dependency_raises_loss"] == "supported"
