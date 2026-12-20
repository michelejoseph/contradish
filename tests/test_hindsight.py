from contradish import hindsight as H


def test_metrics_are_comparable_and_unfitted():
    us = [{"case": str(i), "cond": "plain", "kind": "time", "foresight": f, "hindsight": h, "silent": y}
          for i, (f, h, y) in enumerate([(0.9, 0.2, True), (0.8, 0.9, True), (0.1, 0.8, False), (0.2, 0.1, False)] * 5)]
    m = H.measures(us)
    assert m["auc_foresight"] == 1.0 and m["auc_hindsight"] == 0.75
    assert m["F1_auc_foresight_minus_hindsight"] == 0.25
    assert m["recall10_foresight"] == 0.2 and 0 <= m["auc_combined"] <= 1
