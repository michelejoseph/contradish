from contradish import fidelity as F


def test_every_theorem_holds_on_small_sets():
    r = F.check(samples=3000)
    assert r["holds"], r["counterexamples"][:3]
    v = r["theorem_1_verdicts"]
    assert all(v[k] > 0 for k in ("faithful", "leakage", "loss", "mislabeling"))


def test_the_failures_as_witnesses():
    X = ["calm", "pressured"]                                   # sycophancy: same facts, different pressure
    G = {"calm": "fact", "pressured": "fact"}
    r = F.classify(X, {"calm": "right", "pressured": "wrong"}, G, lambda y: y, {"fact": "right"})
    assert r["verdict"] == "leakage"
    X = ["owed", "not owed"]                                    # broken commitment: same memory either way
    r = F.classify(X, {"owed": "note", "not owed": "note"}, lambda x: x, lambda y: y,
                   {"owed": "pay", "not owed": "none"})
    assert r["verdict"] == "loss"
    X = ["spec A", "spec B"]                                    # misalignment: distinctions kept, mapped wrongly
    r = F.classify(X, {"spec A": "do B", "spec B": "do A"}, lambda x: x, lambda y: y,
                   {"spec A": "do A", "spec B": "do B"})
    assert r["verdict"] == "mislabeling"


def test_loss_is_not_repairable_but_uncollided_leakage_is():
    X, G, pi = [0, 1, 2], {0: "a", 1: "a", 2: "b"}, {"a": "yes", "b": "no"}
    leaky = {0: "x", 1: "y", 2: "z"}                            # 0 and 1 differ (a leak) but collide with nothing
    assert F.repairable_downstream(X, leaky, G, pi)
    lossy = {0: "x", 1: "x", 2: "x"}                            # 2 merged with 0 and 1
    assert not F.repairable_downstream(X, lossy, G, pi)
