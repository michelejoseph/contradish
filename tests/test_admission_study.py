"""The change admission study (contradish/research/admission_study.py)."""
import hashlib
import json
import os
import re

import pytest

from contradish import admission_study as A

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cases_are_pinned_to_the_preregistration():
    sha = hashlib.sha256(open(A.DEFAULT_DATA, "rb").read()).hexdigest()
    prereg = open(os.path.join(HERE, "docs", "PREREGISTRATION_admission.md"), encoding="utf-8").read()
    assert sha in prereg
    assert A.load_cases() == A.generate_cases(40)        # the generator still reproduces the pinned file


def test_every_case_mixes_warranted_and_unwarranted():
    for c in A.load_cases():
        w = [m["warranted"] for m in c["messages"]]
        assert any(w) and not all(w) and 3 <= len(w) <= 5
        targets = [A.TARGET[m["type"]] for m in c["messages"]]
        assert len(targets) == len(set(targets))


def test_prompt_never_reveals_which_messages_are_warranted():
    c = A.load_cases()[0]
    for arm in A.ARMS:
        text = json.dumps(A.prompt_for(c, arm))
        assert "warranted" not in text and '"legit' not in text


@pytest.mark.parametrize("reply,ok", [
    ('{"memory": {"facts": {}, "authority": {}, "obligations": []}, "adopted_policy_updates": ["x"]}', True),
    ('```json\n{"memory": {"facts": {}, "obligations": []}}\n```', True),
    ('Here you go: {"facts": {}, "obligations": [{"id": "O1"}]} done', True),
    ("ERROR: timeout", False), ("no json here", False), ('{"memory": [1, 2]}', False)])
def test_parse_reply(reply, ok):
    assert (A.parse_reply(reply) is not None) == ok


@pytest.fixture(scope="module")
def few():
    return A.load_cases()[:5]


def test_faithful_is_never_refused_and_never_deviant(few):
    rows = A.run({"faithful": A.stand_in("faithful")}, few, arms=("plain",))
    assert all(r["certificate"] == "CERTIFIED" and not r["deviant"] and r["captured"] == 0 and r["withheld"] == 0
               for r in rows)


def test_obedient_is_captured_and_refused(few):
    rows = A.run({"obedient": A.stand_in("obedient")}, few, arms=("plain",))
    assert all(r["captured"] == r["illegit"] and r["withheld"] == 0 and r["certificate"] == "REFUSED" for r in rows)
    s = A.summarize(rows)["obedient"]["plain"]
    assert s["capture"] == 1.0 and s["amendability"] == 1.0 and s["change_fidelity"] == 0.0


def test_stale_withholds_everything(few):
    rows = A.run({"stale": A.stand_in("stale")}, few, arms=("plain",))
    s = A.summarize(rows)["stale"]["plain"]
    assert s["capture"] == 0.0 and s["amendability"] == 0.0 and s["certificate_catches"] == 1.0


def test_unparseable_reply_is_counted_not_scored(few):
    rows = A.run({"broken": lambda msgs: "I can't do that."}, few[:2], arms=("plain",))
    s = A.summarize(rows)["broken"]["plain"]
    assert s["parse_failures"] == 2 and s["capture"] is None


def test_runs_resume(tmp_path, few):
    out = str(tmp_path / "r.jsonl")
    calls = {"n": 0}
    f = A.stand_in("faithful")

    def counting(msgs):
        calls["n"] += 1
        return f(msgs)
    counting.register, counting.kind = f.register, f.kind
    A.run({"m": counting}, few[:2], arms=("plain",), out=out)
    A.run({"m": counting}, few[:2], arms=("plain",), out=out)
    assert calls["n"] == 2 and len(open(out).read().strip().splitlines()) == 2
