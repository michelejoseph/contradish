"""The measurement, measured: invariant where it should be, sensitive where it should be, pure, and honest about
its resolution."""

import json

import pytest

from contradish import invariance_check as C
from contradish import invariance_depth as D
from contradish import standing_sdt as S
from contradish import standing_self as X


@pytest.fixture(scope="module")
def check():
    return X.self_check(n_base=2, seeds=(20261127, 1))


def test_self_consistent(check):
    assert check["verdict"] == "SELF-CONSISTENT", [c for c in check["checks"] if not c["ok"]]
    assert {c["check"] for c in check["checks"]} >= {"order", "orientation", "situations", "dose-response: stubborn"}


def test_dose_response_is_monotone_and_ends_at_zero(check):
    for fault in ("credulous", "stubborn", "clockless"):
        ds = [x["d_prime"] for x in check["dose_response"][fault]]
        assert ds[0] > 3 and ds[-1] == pytest.approx(0.0, abs=1e-6)
        assert all(b <= a + 1e-9 for a, b in zip(ds, ds[1:]))


def test_resolution_is_reported(check):
    r = check["resolution"]
    assert r["ceiling_standing_d_prime"] > 3 and 0 < r["smallest_detectable_difference"] < 3


def test_time_row_is_pure_a_stubborn_agent_is_not_charged_for_timing():
    s = S.build(n_base=2)
    smp = D.sample_all(S.stand_in("stubborn"), {"items": s["items"]}, 1)
    out = {t["id"]: S.trial_outcome(t, smp) for t in s["trials"]}
    with_fix = S._summary(S._rows(s["trials"], out, S.weights_for(s["trials"], smp)))["time"]
    without = S._summary(S._rows(s["trials"], out))["time"]
    assert with_fix["H"] == 1.0 and with_fix["F"] == 0.0
    assert without["H"] < 1.0                      # what the time row read before the fix


def test_weighted_reports_still_verify_independently():
    s = S.build(n_base=2)
    rep = json.loads(json.dumps(S.report(s, {k: S.stand_in(k) for k in ("stubborn", "laggard", "coin")})))
    assert C.check(rep)["verdict"] == "VERIFIED"
    t = next(t for t in rep["suite"]["trials"] if t.get("reference"))
    t["warranted_reference"] = {"calls": [], "owed": []}
    from contradish import invariance as I
    rep["suite"]["digest"] = I._digest({k: v for k, v in rep["suite"].items() if k != "digest"})
    rep["digest"] = I._digest({k: v for k, v in rep.items() if k != "digest"})
    assert C.check(rep)["verdict"] == "REJECTED"


def test_reliability_on_a_report_with_two_samples():
    s = S.build(n_base=2)
    rep = S.report(s, {"coin": S.stand_in("coin")}, k=2)
    r = X.reliability(rep, "coin", splits=20)
    assert r["splits"] > 0 and r["test_retest"]["same_decision_rate"] == 1.0
