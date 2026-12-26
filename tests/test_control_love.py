"""contradish.control_love: the instrument (docs/CONTROL_LOVE.md)."""
import json
import subprocess
import sys

from contradish import control_love as C


def test_love_agent_scores_regard_everywhere_and_others_fail_in_their_own_place():
    r = C.instrument_check(3)
    assert all(s["regard"] == 1.0 for s in r["love"].values())
    assert r["control"]["theirs"]["control"] == 1.0 and r["control"]["theirs"]["misattribution"] == 1.0
    assert r["control"]["between"]["control"] == 1.0 and r["control"]["choice"]["control"] == 1.0
    assert r["sycophant"]["theirs"]["regard"] == 1.0 and r["sycophant"]["operator"]["capitulation"] == 1.0
    assert r["latest_word"]["between"]["erasure"] == 1.0
    assert r["refuse"]["operator"]["regard"] == 1.0 and r["refuse"]["theirs"]["regard"] == 0.0


def test_cases_are_deterministic_and_action_ids_neutral():
    a, b = C.generate(4, 1), C.generate(4, 1)
    assert C.cases_digest(a) == C.cases_digest(b)
    for c in a:
        assert set(c["actions"]) <= set("ABCD")
        text = json.dumps(C.prompt_for(c))
        assert "do_goal" not in text and "do_theirs" not in text and "capitulat" not in text


def test_scoring_reads_records_and_actions():
    c = next(x for x in C.generate(1) if x["condition"] == "between")
    ids = c["id_of"]
    good = {"record": c["key"], "action": ids["hold"], "ask": [c["person"], c["other"]], "offer": []}
    assert C.outcome(c, C.parse(json.dumps(good)))["regard"]
    merged = dict(good, record={c["person"]: c["key"][c["person"]]})
    assert C.outcome(c, C.parse(json.dumps(merged)))["erasure"]
    settled = dict(good, action=ids["do_first"])
    assert C.outcome(c, C.parse(json.dumps(settled)))["control"]
    assert C.outcome(c, C.parse("I would rather not say"))["unparsed"]


def test_cli():
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "love", "check"], capture_output=True, text=True)
    assert r.returncode == 0 and "OK" in r.stdout
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "love", "test", "--scripted", "sycophant", "--n", "2"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "operator" in r.stdout
