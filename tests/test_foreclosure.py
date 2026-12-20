from contradish import foreclosure as F


def test_stats_split_and_net():
    rs = [{"case": "a", "family": "licensing", "p1": True, "p3": False, "led": True},
          {"case": "b", "family": "licensing", "p1": True, "p3": False, "led": False},
          {"case": "c", "family": "descriptive", "p1": False, "p3": True, "led": True},
          {"case": "d", "family": "descriptive", "p1": True, "p3": True, "led": True}]
    s = F.stats(rs)
    assert (s["foreclosed"], s["reversible_with_record"], s["irreversible_even_with_record"], s["opened"]) == (2, 1, 1, 1)
    assert s["net_foreclosure_rate"] == 0.25


def test_missing_runs_give_none():
    assert F.summarize("no-such-model") is None
