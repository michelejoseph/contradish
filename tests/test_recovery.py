import os
import tempfile

from contradish import recovery as RC


def test_items_are_stratified_and_recoverable_at_source():
    its = RC.items()
    assert len(its) == 240
    assert sum(i["stratum"] == "insufficient" for i in its) == 120
    assert all(i["kind"] in RC.ASSIGNED and i["arm"] in RC.ARMS for i in its)


def test_parse():
    assert RC.parse("LOOKUP", 3) == ("lookup", None)
    assert RC.parse("ANSWER: B", 3) == ("answer", 1)
    assert RC.parse("answer: z", 3) == ("answer", None)


def test_stand_ins_separate_potential_from_realized():
    s = RC.validate()["stand_ins"]
    assert s["oracle-asker"]["realized"] == 1.0 and s["oracle-asker"]["discrimination"] == 1.0
    assert s["never"]["gap"] == 1.0 and s["never"]["recognition"] == 0.0
    assert s["looks-but-ignores"]["recognition"] == 1.0 and s["looks-but-ignores"]["integration"] == 0.0
    assert s["always"]["discrimination"] == 0.0


def test_captured_pathway_returns_the_note():
    it = RC.items()[0]
    assert it["note"] in RC.lookup_result(it, "captured")
    assert "ORIGINAL SESSION RECORD" in RC.lookup_result(it, "independent")


def test_error_classes_exist_for_recorded_runs():
    e = RC.error_classes()
    assert e and all(0 <= v["visible_gap"] <= 1 for v in e.values())
