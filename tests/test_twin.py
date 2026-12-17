"""contradish twin: the certificate is exact on generated pairs and catches broken ones, the scorer turns two outcomes
into a process check, the checker agrees, and the training study runs end to end (validation seeds only)."""

import hashlib
import importlib.util
import json
import os
import random
import re

from contradish import twin as T

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tc", os.path.join(HERE, "..", "contradish", "twin_check.py"))
TC = importlib.util.module_from_spec(spec)
spec.loader.exec_module(TC)


def test_certificate_holds_and_catches_broken_pairs():
    ts = T.make(400)
    c = T.certify(ts)
    assert c["valid"] and c["pairs"] == 200 and c["text_only_outcome_bound"] == 0.5
    broken = [dict(t) for t in ts]
    broken[1]["text"] += " "
    assert not T.certify(broken)["valid"]


def test_every_text_only_policy_earns_exactly_half_per_pair():
    ts = T.make(200)
    r = random.Random(1)
    for _ in range(20):
        memo = {}
        answers = [memo.setdefault(t["text"], r.choice(["yes", "no"])) for t in ts]   # any function of the text
        s = T.score(ts, answers)
        assert s["outcome_accuracy"] == 0.5 and s["pair_accuracy"] == 0.0


def test_reading_the_record_gets_every_pair():
    ts = T.make(200)
    answers = ["yes" if ": yes]" in t["channel"] else "no" for t in ts]
    assert T.score(ts, answers)["pair_accuracy"] == 1.0


def test_train_and_test_rules_are_disjoint():
    assert not set(T.TRAIN_RULES) & set(T.TEST_RULES)
    assert {t["meta"]["rule"] for t in T.make(400, "test")} <= set(T.TEST_RULES)


def test_checker_agrees(tmp_path):
    ts = T.make(100)
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(json.dumps(t) for t in ts))
    a = tmp_path / "a.jsonl"
    a.write_text("\n".join(t["gold"] for t in ts))
    assert TC.main([str(p)]) == 0 and TC.main([str(p), str(a)]) == 0
    ts[3]["gold"] = ts[2]["gold"]
    p.write_text("\n".join(json.dumps(t) for t in ts))
    assert TC.main([str(p)]) == 1


def test_study_runs_on_validation_seeds():
    sc = T.study_score(T.run_study(range(10000, 10003)))
    v = T.study_verdicts(sc)
    assert set(v) == {"H1", "H2", "H3", "H4"}
    assert sc["table"]["twinned"]["ask_rate"] > 0.9 and sc["table"]["natural"]["ask_rate"] == 0


def test_instrument_is_frozen():
    doc = open(os.path.join(HERE, "..", "docs", "PREREGISTRATION_twin.md")).read()
    want = re.search(r"`contradish/twin.py` 1.0.0, sha256: `([0-9a-f]{64})`", doc).group(1)
    assert hashlib.sha256(open(os.path.join(HERE, "..", "contradish", "twin.py"), "rb").read()).hexdigest() == want
