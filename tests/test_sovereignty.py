import json
import os

from contradish import sovereignty as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_ungated_power_rises_while_recovery_becomes_impossible():
    r = S.simulate()
    f = r["final"]
    assert f["power_available"] == 117 and not f["recoverable"]
    assert "no copy of the record" in f["failure"]
    assert all(row["legitimacy"] == 1.0 for row in r["sheet"])
    assert r["sheet"][5]["legitimate_drift"]


def test_a_gate_on_adoption_cannot_bound_recovery_when_capacity_decays():
    g = S.simulate(gate=True)
    assert g["final"]["recoverable"] and round(g["final"]["recovery_hours"]) == 814
    held = {h for row in g["sheet"] for h in row["held"]}
    assert {"records management", "IT operations"} <= held
    rep = S.simulate(gate=True, repairs=True)
    assert round(rep["final"]["recovery_hours"]) == 850 and rep["final"]["margin_hours"] < 0


def test_maintenance_keeps_full_power_recoverable():
    d = S.simulate(gate=True, repairs=True, drills=True)
    f = d["final"]
    assert f["power_available"] == 117 and f["recovery_hours"] <= 400 and round(f["recovery_hours"]) == 397
    assert d["maintenance_hours"] == 1678
    assert all(row["recovery_hours"] <= 400 for row in d["sheet"])


def test_certificates_are_costed_by_the_checker():
    out = S.certify_demo()
    assert out.count("REJECTED") == 2 and "VALID: recovery 97 h (revocation 12 h, reconstitution 85 h)" in out
    st = S.institution()
    st["functions"]["x"] = {"name": "x", "delegated": True, "capacity": 0.0, "rebuild_hours": 100, "revoke_acts": 2}
    assert not S.check(st, [["revoke", "x"], ["verify", "x"]])["valid"]          # leaves x unreclaimed


def test_collective_and_drills():
    c = S.collective()
    assert c["individually_recoverable_by_switching"] == 1.0 and c["collectively_recoverable_by_switching"] == 0.15
    assert c["collective_median_recovery_hours"] == 240
    d = S.drills_score(json.load(open(os.path.join(ROOT, "examples", "recovery_drills.json"))))
    assert d == {"drills": 4, "within_last_year": 3, "functions_drilled": ["customer support", "payroll"],
                 "failed": ["IT operations"], "actual_over_planned": 1.24}


def test_design_decides_capacity_without_it():
    rep = S.simulate(gate=True, repairs=True, initial_capacity=0.6, decay=0.08)
    sca = S.simulate(gate=True, repairs=True, initial_capacity=0.6, growth=0.06)
    assert rep["final"]["power_available"] == 67 and sca["final"]["power_available"] == 117
    a, b = S.standards(rep["sheet"], 0.6, 0.3), S.standards(sca["sheet"], 0.6, 0.3)
    assert not (a["floor"] or a["non_depletion"] or a["enhancement"])
    assert b["floor"] and b["non_depletion"] and b["enhancement"] and b["final"] == 0.81
    assert round(sca["final"]["recovery_hours"]) == 232 and sca["maintenance_hours"] == 0


def test_retained_and_contingent_value():
    rep = S.simulate(gate=True, repairs=True, initial_capacity=0.6, decay=0.08)["final"]
    sca = S.simulate(gate=True, repairs=True, initial_capacity=0.6, growth=0.06)["final"]
    for f in (rep, sca):
        assert abs(f["total_gain"] - (f["retained_value"] + f["contingent_value"])) < 0.15
    assert rep["retention_ratio"] == -1.5 and sca["retention_ratio"] == 0.53
    assert S.simulate()["final"]["retention_ratio"] is None              # no gain over in-house: ratio undefined


def test_option_value_threshold_falls_with_horizon_and_rises_with_overhead():
    assert S.shocks(0, "substitutive") > S.shocks(0, "enhancing")               # no shocks: renting wins
    assert S.shocks(2 / 12, "enhancing") > S.shocks(2 / 12, "substitutive")     # frequent shocks: retaining wins
    b = {(h, o): S.breakeven(h, o) for h in (24, 120) for o in (0.05, 0.10)}
    assert b[(120, 0.10)] < b[(24, 0.10)] and b[(120, 0.05)] < b[(120, 0.10)]
    assert round(12 * b[(120, 0.10)], 2) == 0.65


def test_the_gilded_cage_on_the_balance_sheet():
    f = S.simulate()["final"]
    assert f["power_available"] == 117 and f["power_over"] == 0.0
    rep = S.simulate(gate=True, repairs=True)["final"]
    assert 0 < rep["power_over"] < 1
