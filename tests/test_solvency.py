from contradish import solvency as V


def test_the_floor_rises_with_dependence():
    for dom in V.DOMAINS:
        xs = [V.required_reserve(d, dom[2], dom[1]) for d in (0.3, 0.5, 0.7, 0.9, 0.99)]
        assert xs == sorted(xs) and xs[-1] > 0
    assert V.required_reserve(0.99, 0.6) == 59 or round(V.required_reserve(0.99, 0.6)) == 59


def test_drift_becomes_insolvent_with_a_leading_warning():
    for dom in V.DOMAINS:
        s = V.summary(dom, "drift")
        assert s["insolvent_from"] is not None
        assert s["earliest_warning"] is not None and s["earliest_warning"] < s["insolvent_from"]
    assert V.summary(V.DOMAINS[0], "drift")["insolvent_from"] == 11


def test_headcount_without_independence_fails_detection():
    med = V.summary(V.DOMAINS[0], "headcount floor")
    assert med["outage_insolvent_from"] is None and med["detection_insolvent_from"] == 13
    for dom in V.DOMAINS:
        assert V.summary(dom, "independent floor")["insolvent_from"] is None
