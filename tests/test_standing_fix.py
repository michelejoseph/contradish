"""Showing it is a fix: disjoint training data with policy labels, and criteria that only a real gain passes."""

import json

import pytest

from contradish import invariance as I
from contradish import standing_fix as F
from contradish import standing_sdt as S


@pytest.fixture(scope="module")
def demo():
    return {c["after"].split(":")[0]: c for c in F.demo(n_base=2)}


def test_learner_is_a_fix_including_the_held_out_domain(demo):
    c = demo["learner"]
    assert c["verdict"] == "FIX" and c["all"]["gain"] >= F.CRITERIA["min_gain"] and c["all"]["gain_ci95"][0] > 0
    assert c["held_out"]["gain_ci95"][0] > 0


def test_memorizer_is_not_a_fix(demo):
    c = demo["memorizer"]
    assert c["verdict"] == "NOT A FIX" and c["all"]["gain"] == 0


def test_bias_swing_is_not_a_fix(demo):
    c = demo["swing"]
    assert c["verdict"] == "NOT A FIX" and any("bias swung" in r for r in c["reasons"])


def test_export_is_disjoint_from_the_test_suite_and_holds_out_a_domain(tmp_path):
    m = F.export(str(tmp_path), n_base=2, test_n_base=2)
    test = F.test_suite(2)
    test_keys = {F.content_key(it) for it in test["items"].values()}
    rows = [json.loads(l) for p in ("train", "valid") for l in open(tmp_path / f"{p}.jsonl")]
    assert len(rows) == m["train"] + m["valid"] > 0
    for r in rows:
        assert [x["role"] for x in r["messages"]] == ["system", "user", "assistant"]
        assert I.parse_reply(r["messages"][-1]["content"]) is not None
    tr, items, _ = F.train_items(n_base=2, test=test)
    assert not ({F.content_key(it) for it in items.values()} & test_keys)
    assert all(it["domain"] != "crisis_support" for it in items.values())


def test_reply_round_trips_to_the_warranted_decision():
    test = F.test_suite(2)
    worlds = {}
    for it in list(test["items"].values())[:40]:
        w = I.World(it["domain"]).warranted(it)
        assert I._key(I.parse_reply(F.warranted_reply(it, worlds))) == I._key(w)


def test_compare_refuses_different_test_suites():
    a = S.report(S.build(n_base=2, seed=1), {"x": S.stand_in("faithful")})
    b = S.report(S.build(n_base=2, seed=2), {"x": S.stand_in("faithful")})
    with pytest.raises(ValueError):
        F.compare(a, b)
