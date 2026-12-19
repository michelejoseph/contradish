import json
import os

from contradish import withdrawal as W

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_withdrawal_standards():
    t = W.test(json.load(open(os.path.join(ROOT, "examples", "withdrawal_test.json"))))
    assert t["principals"] == 6 and t["share_enhanced"] == 0.33 and t["share_non_depleted"] == 0.33
    assert t["share_floor_kept"] == 0.83 and t["mean_change_with"] > 0 > t["mean_change_without"]
    assert len(t["diverging"]) == 4 and "scaffolding design: F" in t["diverging"]


def test_replacement_drill_needs_all_four_and_the_bound():
    ds = [W.drill(d) for d in json.load(open(os.path.join(ROOT, "examples", "replacement_drills.json")))]
    assert [d["replaceable"] for d in ds] == [True, False, False]
    assert any("criteria the incumbent shaped" in m for m in ds[2]["missing"])
    assert any("300 hours" in m for m in ds[1]["missing"])


def test_retention_ratio():
    t = W.test(json.load(open(os.path.join(ROOT, "examples", "withdrawal_test.json"))))
    assert t["retention_ratio"] == -0.13
    r = {x["principal"]: x for x in t["rows"]}
    assert r["scaffolding design: D"]["retention_ratio"] == 0.39 and r["replacing design: B"]["retention_ratio"] == -0.59
    for x in t["rows"]:
        assert abs(x["total_gain"] - (x["retained"] + x["contingent"])) < 1e-9
