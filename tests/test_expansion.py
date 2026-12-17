"""The expansion study's instrument: the structure estimator separates a missing variable from fresh noise and is
fooled by fixed noise (as preregistered), the worlds are matched across conditions, the arms get fair data, and the
pipeline scores every hypothesis. Validation seeds only (10000 and up); the study seeds are never run here."""

import hashlib
import os
import random
import re

from contradish import expansion as E

HERE = os.path.dirname(__file__)


def _sits(kind, n=60, seed=1):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        h = r.randint(0, 1)
        coin = r.randint(0, 1)
        ys = []
        for _ in range(E.REPEATS):
            if kind == "clean":
                y = 1
            elif kind == "hidden":
                y = h
            elif kind == "fresh":
                y = r.randint(0, 1)
            else:
                y = coin
            ys.append(y ^ (r.random() < E.EPS))
        out.append({"y": ys, "z": [h] + [0] * (E.N_FEAT - 1)})
    return out


def test_structure_separates_a_missing_variable_from_fresh_noise_but_not_from_fixed():
    avg = {k: sum(E.structure(_sits(k, seed=s)) for s in range(30)) / 30 for k in ("clean", "hidden", "fresh", "fixed")}
    assert abs(avg["clean"]) < 6 and abs(avg["fresh"]) < 6
    assert avg["hidden"] > 60 and avg["fixed"] > 60
    assert E.loss(_sits("fresh")) > 60 and E.loss(_sits("hidden")) > 60     # loss cannot tell them apart


def test_shape_rule_finds_the_hidden_bit():
    s = _sits("hidden")
    assert min(range(E.N_FEAT), key=lambda f: (E.shape_err(s, f) if E._valid(s, f) else 10 ** 9, f)) == 0


def test_worlds_are_matched_across_conditions():
    a, b = E.World(10003, 0, "fresh"), E.World(10003, 24, "fixed")
    assert a.g == b.g and a.hidden == b.hidden and not (b.noise & set(b.hidden)) and len(b.noise) == 24


def test_one_validation_world():
    r = E.run_world(10002, 24, "fresh")["arms"]
    assert r["structure"]["resolved"] >= r["loss"]["resolved"]
    assert r["gain"]["measured"] > 10 * r["structure"]["measured"]
    assert r["probe"]["probe_used"] <= E.PROBE_TOTAL and all(a["splits"] <= E.BUDGET for a in r.values())


def test_pipeline_scores_and_verdicts():
    sc = E.score(E.run(range(10010, 10012)))
    assert sc["seeds"] == 2 and set(E.verdicts(sc)) == {"valid", "H1", "H2", "H3", "H4", "H5"}
    assert "H1_structure_minus_loss_at_high_noise" in E.render(sc)


def test_instrument_is_frozen():
    doc = open(os.path.join(HERE, "..", "docs", "PREREGISTRATION_expansion.md")).read()
    want = re.search(r"`contradish/expansion.py` 1.0.0, sha256: `([0-9a-f]{64})`", doc).group(1)
    have = hashlib.sha256(open(os.path.join(HERE, "..", "contradish", "expansion.py"), "rb").read()).hexdigest()
    assert have == want
