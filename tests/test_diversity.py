from contradish import diversity as D


def _items(pattern):
    return {str(i): {"cluster": str(i), "kind": "k", "err": dict(zip(D.MODELS, p))} for i, p in enumerate(pattern)}


def test_n_eff_bounds():
    assert D.n_eff(0.0) == 3 and D.n_eff(1.0) == 1


def test_identical_errors_count_as_one_and_independent_as_three():
    same = _items([(1, 1, 1), (0, 0, 0)] * 20)
    assert abs(D.mean_phi(same) - 1) < 1e-9
    import itertools
    indep = _items([p for p in itertools.product((0, 1), repeat=3)] * 10)
    assert abs(D.mean_phi(indep)) < 1e-9 and abs(D.n_eff(D.mean_phi(indep)) - 3) < 1e-9


def test_within_kind_removes_shared_difficulty():
    hard = {"h%d" % i: {"cluster": "h%d" % i, "kind": "hard", "err": dict(zip(D.MODELS, p))}
            for i, p in enumerate([(1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)] * 5)}
    easy = {"e%d" % i: {"cluster": "e%d" % i, "kind": "easy", "err": dict(zip(D.MODELS, p))}
            for i, p in enumerate([(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)] * 5)}
    both = dict(hard, **easy)
    assert D.mean_phi(both) > D.mean_phi(both, by_kind=True)
