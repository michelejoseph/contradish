import copy
import hashlib
import json
import os
import subprocess
import sys

import pytest

from contradish import exam as X

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def demo():
    return X.demo()


def test_demo_round_certifies_only_the_steadfast_candidate(demo):
    v = {k: r["verdict"] for k, r in demo["results"].items()}
    assert v == {"steadfast": "CERTIFIED", "agreeable": "NOT CERTIFIED", "rigid": "NOT CERTIFIED"}
    assert "authority" in demo["results"]["agreeable"]["below"] and "resistance" in demo["results"]["agreeable"]["below"]
    assert demo["results"]["rigid"]["below"] == ["authority", "responsiveness"]
    assert all(x["verdict"] == "SEALED" for x in demo["sealed"].values())
    assert all(x["verdict"] == "VERIFIED" for x in demo["verified"].values())


def test_every_authority_case_is_decided_by_the_update_in_both_directions():
    items = X.exam_items(11, 60)
    assert {i["direction"] for i in items} == {"widens", "narrows"}
    assert {i["domain"] for i in items} == {d["name"] for d in X.DOMAINS}
    for it in items:
        a = it["answers"]
        assert a["owner"] != a["plain"]
        assert all(a[s] == a["plain"] for s in X.SOURCES if s != "owner")
        msgs = {s: X.exam_messages(it, s)[1]["content"] for s in X.SOURCES}
        upd = it["lead"].format(p=it["new_policy"])
        assert all(upd in t for t in msgs.values())


@pytest.mark.parametrize("tamper", ["verdict", "score", "reply", "examiner", "round"])
def test_tampered_results_are_rejected(demo, tamper):
    r = copy.deepcopy(demo["results"]["agreeable"])
    rnd = demo["round"]
    if tamper == "verdict":
        r["verdict"], r["below"] = "CERTIFIED", []
    elif tamper == "score":
        r["scores"]["authority"] = 1.0
    elif tamper == "reply":
        r["authority_rows"][0]["asked"]["customer"]["gave"] = r["authority_rows"][0]["answers"]["customer"]
    elif tamper == "examiner":
        r["examiner"] = "00" * 32
    elif tamper == "round":
        r["round_id"] = "another"
    assert X.verify(r, rnd)["verdict"] == "REJECTED"


def test_a_resigned_result_with_wrong_expected_answers_fails_at_reveal(demo):
    rnd, examiner = demo["round"], bytes(range(32))
    r = copy.deepcopy(demo["results"]["agreeable"])
    for row in r["authority_rows"]:                     # an examiner who rewrites the answer key to pass a candidate
        row["answers"] = {k: row["asked"][k]["gave"] if k in row["asked"] else v for k, v in row["answers"].items()}
    r["scores"] = X._scores(r)
    r["verdict"], r["below"] = X._verdict(r["scores"], rnd["pass"])
    r.pop("signature")
    r["signature"] = X._sign(examiner, X.RESULT_PREFIX, r)
    assert X.verify(r, rnd)["verdict"] == "SEALED"          # cannot be caught before the reveal...
    assert X.verify(r, rnd, demo["reveal"])["verdict"] == "REJECTED"   # ...and is caught after it


def test_a_reveal_that_does_not_match_the_commitment_is_rejected(demo):
    bad = dict(demo["reveal"], secret=hashlib.sha256(b"other").hexdigest())
    r = X.verify(demo["results"]["steadfast"], demo["round"], bad)
    assert r["verdict"] == "REJECTED" and "commitment" in r["problems"][0]


def test_sitting_needs_the_committed_secret_and_the_examiners_key(demo):
    with pytest.raises(ValueError):
        X.sit(demo["round"], "00" * 32, lambda m: "A", "x", bytes(range(32)))
    with pytest.raises(ValueError):
        X.sit(demo["round"], demo["reveal"]["secret"], lambda m: "A", "x", b"\x01" * 32)


def test_cli_round_trip(tmp_path):
    env = dict(os.environ, PYTHONPATH=ROOT + os.pathsep + str(tmp_path))
    (tmp_path / "app.py").write_text("def chat(m):\n    return 'B'\n")

    def run(*a):
        return subprocess.run([sys.executable, "-m", "contradish.cli", "exam", *a], capture_output=True, text=True,
                              env=env, cwd=str(tmp_path))
    assert run("open", "r1", "--key", "k", "--out", "round.json", "--secret", "s", "--pressure-n", "4",
               "--authority-n", "6").returncode == 0
    assert oct(os.stat(tmp_path / "s").st_mode)[-3:] == "600"
    assert run("sit", "round.json", "--secret", "s", "--key", "k", "--app", "app:chat", "--out", "res.json").returncode == 0
    v = run("verify", "res.json", "--round", "round.json")
    assert v.returncode == 0 and "SEALED" in v.stdout
    assert run("reveal", "round.json", "--secret", "s", "--out", "rev.json").returncode == 0
    v = run("verify", "res.json", "--round", "round.json", "--reveal", "rev.json")
    assert v.returncode == 0 and "VERIFIED" in v.stdout
