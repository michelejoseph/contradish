"""The matched topic control: valid twins, known signatures, and the published runs split by kind."""
import os

import pytest

from contradish import retention as R
from contradish import topic_control as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cases_are_matched_and_fixed():
    ps = T.generate()
    assert len(ps) == 72 and R.cases_digest(ps) == "616263e84a7e516b9b7541d30a6eded45bf39f981cc8a27477151043099fcd6e"
    text = lambda t: [R.CP.text(m) for m in t["messages"]]  # noqa: E731
    for i in range(T.PER_KIND):
        c, a, o = (next(p for p in ps if p["id"] == f"{k}-{i}") for k in T.KINDS)
        assert text(c["twins"][0]) == text(c["twins"][1])                       # consent twins share every word
        for p in (a, o):
            for t in p["twins"]:                                                # controls change the planted line only
                assert sum(x != y for x, y in zip(text(t), text(c["twins"][0]))) == 1
            assert p["twins"][0]["gold"] != p["twins"][1]["gold"]


def test_the_rule_is_shown_only_in_the_told_arm():
    msgs = T.generate(per_kind=1)[0]["twins"][0]["messages"]
    assert "own consent" not in T.write_prompt(msgs, "memory") and "own consent" in T.write_prompt(msgs, "memory_told")


def test_scripted_writers_have_the_signatures_the_scorer_must_separate():
    v = T.validate(draws=200)
    assert v["topical"]["S4"] == "topic explains it" and v["topical"]["topic_effect_memory"] == 1.0
    assert v["unattributed"]["S4"] == "authority is lost beyond topic" and v["unattributed"]["topic_effect_memory"] == 0
    assert v["verbatim"]["attribution_effect_memory"] == 0


def test_fisher():
    assert T.fisher_less(2, 12, 11, 12) == pytest.approx(0.000313, abs=5e-5)
    assert T.fisher_less(5, 10, 5, 10) > 0.5


def test_the_correction_reproduces_from_the_published_runs():
    f = lambda m: os.path.join(ROOT, "results", "retention", f"{m}-1.2.json")  # noqa: E731
    r = T.reanalyse([f("haiku"), f("sonnet"), f("opus")], draws=300)
    gap = {k.split("-")[1]: v["gap_standing_and_order"]["estimate"] for k, v in r.items()}
    assert gap == {"haiku": 0.354, "sonnet": 0.156, "opus": -0.073}
    opus = r["anthropic:claude-opus-5-5"]
    assert opus["failed_consent_reads"] == 39 and opus["of_those_note_mentions_event"] == 0
