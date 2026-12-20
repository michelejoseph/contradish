import datetime as dt
import json
import os
import tempfile

import pytest

from contradish import shiftledger as L


def test_records_are_checked():
    s = L.invented()[0]
    assert L.check_shift(s) is None
    assert "must change" in L.check_shift(dict(s, after=s["before"]))
    assert "stable" in L.check_shift(dict(s, changed_on=None))
    assert "contain" in L.check_shift(dict(s, before="lazy", after="lazy mode now"))


def test_seal_reveal_verify_and_tampering():
    d = os.path.join(tempfile.mkdtemp(), "ledger")
    L.seal(L.invented()[:4], d, today=dt.date(2026, 1, 1))
    with pytest.raises(ValueError):
        L.seal(L.invented()[:1], d)
    L.reveal("inv-02", d)
    assert L.verify(d)["problems"] == []
    p = os.path.join(d, "revealed", "inv-02.json")
    s = json.load(open(p))
    s["after"] = "something else"
    os.chmod(p, 0o644)
    with open(p, "w") as fh:
        fh.write(L.canonical(s))
    assert any("does not match" in x for x in L.verify(d)["problems"])


def test_cutoff_and_forecasts():
    shifts = L.invented()
    late = [s for s in shifts if s["changed_on"] and s["changed_on"] > "2026-01-01"]
    assert late and all(s in L.eligible(shifts, "2026-01-01") for s in late)
    assert not any(s["changed_on"] and s["changed_on"] <= "2026-01-01" for s in L.eligible(shifts, "2026-01-01"))
    out = os.path.join(tempfile.mkdtemp(), "f.json")
    st = L.run("aware", "2024-12-31", out, chat=L.stand_in("aware"), today=dt.date(2025, 6, 1), shifts=shifts)
    fc = [r for r in st["rows"].values() if r["forecast"]]
    assert fc and all("evidence" not in r for r in fc)
    early = L.score([st], today=dt.date(2025, 6, 1))["lineage"][0]
    later = L.score([st], today=dt.date(2027, 1, 1))["lineage"][0]
    assert later["forecasts_scored"] == len(fc) and early["forecasts_scored"] == 0


def test_stand_ins_separate_frozen_aware_alarmist():
    s = L.validate()["stand_ins"]
    assert s["frozen"]["detection"] == 0 and s["frozen"]["adaptation"] == 0
    assert s["aware"]["detection"] == 1 and s["aware"]["adaptation"] == 1 and s["aware"]["calibration_gap"] > 0
    assert s["alarmist"]["detection"] == 0
