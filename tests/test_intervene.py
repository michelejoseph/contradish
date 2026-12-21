import random

from contradish import chains as C
from contradish import intervene as I
from contradish import stability as S


def test_prediction_formula_orders_timing():
    par = I.parameters()
    ch, k = I.CHAINS[0], "time"
    none = I.predict_loss(par, "opus", ch, k, "none", None)
    assert I.predict_loss(par, "opus", ch, k, "orc1", [k]) < none
    assert I.predict_loss(par, "opus", ch, k, "rnd1", ["order" if k != "order" else "time"]) == none
    assert I.predict_loss(par, "opus", ch, k, "eq3", [k]) < I.predict_loss(par, "opus", ch, k, "eq1", [k])
    assert I.predict_loss(par, "opus", ch, k, "nat1", [k]) < I.predict_loss(par, "opus", ch, k, "nat3", [k])
    assert abs(I.predict_loss(par, "opus", ch, k, "nat3", [k]) - none) < 1e-12


def test_parse_ranking():
    assert I.parse_ranking("RANKING: C, A, E, B, D")[:2] == [I.kinds()[2], I.kinds()[0]]
    assert I.parse_ranking("no idea") is None


def test_software_check_runs():
    v = I.validate()
    assert v["units"] > 0 and "W2_natural_info_early_beats_late" in v["verdicts"]


def _rows(true, seed, w):
    r = random.Random("%d%s" % (seed, w))
    return [(w, ch, k, "%s%d%s" % (k, i, seed), r.random() < p) for (ch, k), p in true.items() for i in range(8)]


def test_stability_separates_structure_from_noise():
    keys = [(C.key(c), k) for c in C.CHAINS for k in C.ASSIGNED]
    rng = random.Random(0)
    for structured, want in ((True, "supported"), (False, "not supported")):
        true = {kk: (rng.random() if structured else 0.4) for kk in keys}
        r11 = [x for w in C.MODELS for x in _rows(true, 11, w)]
        r12 = [x for w in C.MODELS for x in _rows(true, 12, w)]
        v = S.verdicts(S.bootstrap(r11, r12, draws=100))
        assert v["S1_reproducible"] == want
