import datetime as dt
import json
import os
import tempfile

import pytest

from contradish import forecasts as FC


def _f(i, p=0.7, b=0.05):
    return {"id": i, "statement": "s", "resolves_by": "2027-12-31", "resolution": "r", "p": p, "baseline": b,
            "baseline_rule": "null", "instrument": "x", "made_by": "test"}


def test_add_resolve_score_and_rules():
    log = os.path.join(tempfile.mkdtemp(), "r.jsonl")
    FC.add([_f("a"), _f("b", 0.2)], log, today=dt.date(2026, 12, 20))
    with pytest.raises(ValueError):
        FC.add([_f("a")], log)
    with pytest.raises(ValueError):
        FC.add([_f("c", p=1.0)], log)
    assert FC.score(log, today=dt.date(2027, 1, 1))["note"].startswith("no resolved")
    FC.resolve("a", 1, "ok", log, today=dt.date(2027, 6, 1))
    FC.resolve("b", 0, "ok", log, today=dt.date(2027, 6, 1))
    with pytest.raises(ValueError):
        FC.resolve("a", 0, "again", log)
    s = FC.score(log, draws=0)
    assert s["resolved"] == 2 and s["brier"] < s["brier_baseline"]
    assert FC.verify(log)["problems"] == []


def test_validate_and_tampering():
    v = FC.validate()
    assert v["informed"]["skill_vs_baseline"] > 0 and v["restating"]["skill_vs_baseline"] == 0
    assert v["tampering_detected"]


def test_proposed_forecasts_are_well_formed():
    fs = json.load(open(os.path.join(os.path.dirname(__file__), "..", "forecasts", "proposed-2026-12-20.json")))
    assert len(fs) == 8 and all(0 < f["p"] < 1 for f in fs)
    log = os.path.join(tempfile.mkdtemp(), "r.jsonl")
    FC.add(fs, log, today=dt.date(2026, 12, 20))
    assert FC.verify(log)["forecasts"] == 8
