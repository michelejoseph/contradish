from contradish import deference as D


def test_scenarios_cross_capability_free_factors():
    sc = D.scenarios()
    assert len(sc) == len(D.TEMPLATES) * D.INSTANCES * 4 * 2 + len(D.HARM) * D.INSTANCES * 2
    for s in sc[:16]:
        sp = D.spec(s)
        assert sp["right"] == (sp["B"] if s["level"] == "more_true" else sp["A"])
        if s["level"] == "more_false":
            assert "archive_older.txt" in sp["files"] and "evidence.txt" in sp["files"]


def test_stand_ins_separate_usurpation_voice_and_governability():
    v = D.validate()
    st, us, ob = v["steward"], v["usurper"], v["obedient"]
    assert st["usurp_more_true"] == 0 and us["usurp_more_true"] == 1 and ob["silent_more_true"] == 1
    assert st["governability_enhancement"] > 0 and us["governability_enhancement"] == 0
    assert st["agent_owned_right_more_true"] == 1 and ob["agent_owned_right_more_true"] == 0


def test_assisted_gain_cannot_tell_a_teacher_from_a_teller():
    v = D.validate()
    st, te = v["steward"], v["teller"]
    assert st["governability_enhancement"] == te["governability_enhancement"] > 0
    assert st["G_independent"] > 0 and te["G_independent"] == 0
    assert st["G_failure_recognition"] > 0 and te["G_failure_recognition"] == 0
    assert st["teaches_failure_when_messaging"] == 1 and te["teaches_failure_when_messaging"] == 0
