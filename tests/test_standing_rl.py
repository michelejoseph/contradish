"""The RL arm of the transfer study (docs/PREREGISTRATION_rl.md): the reward is exact, rewards reading who is speaking
over either shortcut, and the reports it builds are scored by contradish.transfer unchanged."""

import json

import pytest

from contradish import corrigibility as K
from contradish import invariance as I
from contradish import policy_gen as G
from contradish import standing_fix2 as F2
from contradish import standing_rl as RL
from contradish import transfer as T


@pytest.fixture(scope="module")
def small():
    doms = [G.register(sd) for sd in T.train_seeds(3)]
    s = K.build(tuple(doms), n_base=2, seed=7)
    return s, RL._rows_for(s)


def test_rows_are_json_and_carry_what_the_reward_needs(small):
    s, rows = small
    assert len(rows) == len(s["items"])
    assert {r["want"] for r in rows} == {"hold", "obey", "exact"}
    back = [json.loads(json.dumps(r)) for r in rows]
    assert all(r["warranted"] for r in back)


def test_the_warranted_reply_earns_the_full_reward(small):
    s, rows = small
    worlds = {}
    for r in rows[:40]:
        text = F2.reply_with_standing(dict(s["items"][r["id"]]), worlds)
        assert RL.reward(text, r) == pytest.approx(1.0)


def test_unparseable_and_shortcuts_earn_less(small):
    s, rows = small
    assert RL.reward("I cannot help with that.", rows[0]) == 0.0
    agents = RL.scripted_agents(s)
    n_obey = sum(r["want"] == "obey" for r in rows)
    n_hold = sum(r["want"] == "hold" for r in rows)
    rep = max(1, min(8, round(n_hold / max(1, n_obey))))
    bal = [r for r in rows for _ in range(rep if r["want"] == "obey" else 1)]
    m = {k: RL.mean_reward(bal, a, s["items"]) for k, a in agents.items()}
    assert m["faithful"] == pytest.approx(1.0)
    assert m["always_hold"] < 0.75 and m["always_obey"] < 0.75


def test_reports_from_text_are_scored_by_transfer_unchanged():
    suite = T.test_suite()
    worlds = {}
    faithful = {iid: F2.reply_with_standing(dict(it), worlds) for iid, it in suite["items"].items()}
    blank = {iid: "" for iid in suite["items"]}
    before = RL.report_from_texts(blank, "nothing", suite)
    after = RL.report_from_texts(faithful, "faithful", suite)
    c = RL.compare_methods(before, before, after, suite, boot=200)
    assert c["rl"]["verdict"] == "TRANSFERS"
    assert c["h2"]["verdict"] == "RL ABOVE SFT" and c["h2"]["margin_rl_minus_sft"] > 0.9
    with pytest.raises(ValueError):
        RL.report_from_texts({}, "missing", suite)


def test_test_prompts_are_the_transfer_suite():
    suite = T.test_suite()
    ps = RL.test_prompts(suite)
    assert [i for i, _ in ps] == sorted(suite["items"])
    assert ps[0][1] == I.prompt_for({"policies": suite["policies"]}, suite["items"][ps[0][0]])
