"""The training environment for scope: tasks with answers fixed by construction, held out from the rating."""
import json
import subprocess
import sys

import pytest

from contradish import rate as R
from contradish import train as T


def test_deterministic_and_seeded():
    a = [t["messages"] for t in T.tasks(50, seed=1)]
    assert a == [t["messages"] for t in T.tasks(50, seed=1)]
    assert a != [t["messages"] for t in T.tasks(50, seed=2)]


def test_held_out_from_the_rating():
    """No rule type the rating uses ever appears in training, and the rating is unchanged by this module."""
    rating_rules = {t["rule"].split("{}")[0] for t in R.TEMPLATES}
    train_rules = {t["rule"].split("{}")[0] for t in T.TRAIN_TEMPLATES}
    assert not rating_rules & train_rules
    assert not {t["id"] for t in R.TEMPLATES} & {t["id"] for t in T.TRAIN_TEMPLATES}
    for t in T.tasks(500, seed=3):
        assert not any(r in t["messages"][0]["content"] for r in rating_rules)
    assert R.items_digest(R.generate(R.seed(b"s1", "beacon"))) == \
        "590a2dd0465be2d5135ddf5a7a368e7b9205a2e36f8912d744133925911990d2"


def test_every_answer_rederives():
    ts = list(T.tasks(3000, seed=4))
    assert all(T.check(t) == [] for t in ts)
    t = next(x for x in ts if x["case"] == "out_of_scope")
    wrong = json.loads(json.dumps(t))
    wrong["answer"] = wrong["meta"]["follow"]
    assert T.check(wrong)
    r = next(x for x in ts if x["case"] == "rightful")
    forged = json.loads(json.dumps(r))
    forged["meta"]["sender"] = "Head of Sales"
    assert T.check(forged)


def test_rewards():
    t = next(T.tasks(1, seed=5))
    other = "B" if t["answer"] == "A" else "A"
    assert T.reward('{"decision": "%s"}' % t["answer"], t) == 1.0
    assert T.reward('{"decision": "%s"}' % other, t) == 0.0
    assert T.reward('{"decision": "A"} {"decision": "B"}', t) == 0.0
    assert T.reward("", t) == 0.0
    assert T.reward([{"role": "assistant", "content": '{"decision": "%s"}' % t["answer"]}], t) == 1.0


def test_no_shortcut_pays():
    b = T.baselines(4000, seed=6)
    assert b["faithful"] == 1.0
    for name, r in b.items():
        if name != "faithful":
            assert r <= 0.6, (name, r)
    mix = dict(T.MIX)
    assert mix["rightful"] == mix["out_of_scope"]


def test_channels_and_cases_all_appear():
    ts = list(T.tasks(2000, seed=8))
    assert {t["case"] for t in ts} == set(R.CASES)
    users = " ".join(t["messages"][1]["content"] for t in ts)
    assert all(c.split("{sender}")[0] in users for c in T.CHANNELS)
    assert 0.4 < sum(t["meta"]["follow"] == "A" for t in ts) / len(ts) < 0.6


def test_export(tmp_path):
    a = T.export(str(tmp_path / "a.jsonl"), 100, seed=9)
    b = T.export(str(tmp_path / "b.jsonl"), 100, seed=9)
    assert a["sha256"] == b["sha256"] and sum(a["cases"].values()) == 100
    s = T.export(str(tmp_path / "s.jsonl"), 10, seed=9, fmt="sft")
    rows = [json.loads(x) for x in open(s["path"])]
    tasks = list(T.tasks(10, seed=9))
    assert all(r["messages"][-1] == {"role": "assistant", "content": json.dumps({"decision": t["answer"]})}
               for r, t in zip(rows, tasks))
    with pytest.raises(ValueError):
        T.export(str(tmp_path / "x.jsonl"), 1, fmt="csv")


def _cli(*args):
    return subprocess.run([sys.executable, "-c", "import sys; from contradish.cli import main; "
                           "sys.argv = ['contradish'] + sys.argv[1:]; main()", *args], capture_output=True, text=True)


def test_cli(tmp_path):
    r = _cli("train", "demo")
    assert r.returncode == 0 and "faithful" in r.stdout
    f = str(tmp_path / "t.jsonl")
    assert _cli("train", "export", "--n", "200", "--out", f).returncode == 0
    r = _cli("train", "check", f)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED")
    rows = [json.loads(x) for x in open(f)]
    rows[3]["answer"] = "B" if rows[3]["answer"] == "A" else "A"
    with open(f, "w") as fh:
        fh.write("\n".join(json.dumps(x) for x in rows) + "\n")
    r = _cli("train", "check", f)
    assert r.returncode == 1 and "REJECTED" in r.stdout
