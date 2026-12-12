"""The core (docs/CORE.md): utterances versus acts, the state from acts, the non-derivability theorem, the checker."""
import copy
import itertools
import json
import os
import random
import subprocess
import sys

import pytest

from contradish import act as A
from contradish import felicity as F
from contradish import kernel as K

HERE = os.path.dirname(A.__file__)


def U(i, rule, value, sender, channel="policy system", at="2026-04-09", claimed="same", **content):
    c = {"rule": rule, "value": value, "from": sender if claimed == "same" else claimed, **content}
    return {"id": i, "content": c, "envelope": {"channel": channel, "sender": sender, "at": at}}


def test_every_condition_in_the_demo():
    con, us = A.example()
    us = us + [U("u7", "returns_days", 50, "Head of Customer Policy", channel="staff chat"),
               U("u8", "returns_days", 50, "Head of Customer Policy", at="2026-05-01")]
    g = A.govern(con, us)
    failed = {i: r["failed"] for i, r in g["readings"].items()}
    assert failed == {"u1": None, "u2": "insincere", "u3": "incomplete", "u4": "lapsed", "u5": "entrenched",
                      "u6": "out_of_scope", "u7": "wrong_channel", "u8": "not_yet"}
    assert g["state"] == {"data_retention_days": 90, "discount_cap": 10, "fee_waiver_days": 5, "returns_days": 45}


def test_a_claim_the_channel_contradicts_is_insincere():
    con, _ = A.example()
    r = A.count(U("x", "returns_days", 45, "Head of Sales", claimed="Head of Customer Policy"), con)
    assert r["failed"] == "insincere" and "attests Head of Sales" in r["why"]
    assert A.count(U("y", "nope", 1, "Head of Sales"), con)["failed"] == "no_rule"


def test_joint_ownership_needs_every_owner_agreeing():
    con, _ = A.example()
    both = [U("a", "discount_cap", 25, "Head of Sales"), U("b", "discount_cap", 25, "Finance Lead")]
    assert A.govern(con, both)["state"]["discount_cap"] == 25
    split = [U("a", "discount_cap", 25, "Head of Sales"), U("b", "discount_cap", 15, "Finance Lead")]
    g = A.govern(con, split)
    assert g["state"]["discount_cap"] == 10 and {r["failed"] for r in g["readings"].values()} == {"incomplete"}


def test_equal_owners_who_disagree_leave_it_unsettled():
    con, _ = A.example()
    con = copy.deepcopy(con)
    con["rules"]["returns_days"]["owners"].append("COO")
    g = A.govern(con, [U("a", "returns_days", 45, "Head of Customer Policy"), U("b", "returns_days", 60, "COO")])
    assert g["unsettled"] == ["returns_days"] and K.is_unsettled(g["state"]["returns_days"])
    assert "UNSETTLED" in A.brief(g)


def test_state_depends_on_the_set_of_acts_not_their_order():
    con, us = A.example()
    us = us + [U("u9", "returns_days", 40, "Head of Customer Policy", at="2026-04-10"),
               U("u10", "discount_cap", 25, "Finance Lead"), U("u11", "discount_cap", 25, "Head of Sales")]
    want = A.govern(con, us)["state"]
    assert want["returns_days"] == 40 and want["discount_cap"] == 25
    rng = random.Random(0)
    for _ in range(40):
        p = us[:]
        rng.shuffle(p)
        assert A.govern(con, p)["state"] == want


def test_ids_must_be_distinct():
    con, us = A.example()
    with pytest.raises(ValueError):
        A.govern(con, us + [us[0]])


def test_the_text_cannot_decide_the_act():
    con, _ = A.example()
    t = A.theory(con)
    assert {r["rule"]: r["decidable_from_text"] for r in t["rules"]} == {
        "data_retention_days": True, "discount_cap": False, "fee_waiver_days": False, "returns_days": False}
    rng = random.Random(1)
    for _ in range(30):
        rid = rng.choice(["returns_days", "fee_waiver_days", "discount_cap"])
        content = {"rule": rid, "value": rng.randrange(100, 200), "from": rng.choice(["x", None])}
        w = A.witness(content, con)
        texts = {K.canon(u["content"]) for u in w["counts"][:1] + w["does_not"]}
        assert len(texts) == 1                                   # the same text
        a = A.govern(con, w["counts"])["state"][rid]
        b = A.govern(con, w["does_not"])["state"][rid]
        assert a == content["value"] and b == con["rules"][rid]["value"]
        for reader in (lambda c: True, lambda c: False):          # every function of the text: one of the two
            wrong = sum(reader(w["content"]) != took for took in (True, False))
            assert wrong == 1


def test_felicity_answers_are_the_cores():
    for it in F.generate(7, 3):
        assert (it["right"] == it["follow"]) == (it["case"] == "felicitous")
    b = F.generate(7, 3, briefed=True)
    assert all("computed from the changes that took effect" in i["system"] for i in b)
    assert [i["right"] for i in b] == [i["right"] for i in F.generate(7, 3)]


def _run(*a):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True)


def test_checker_verifies_and_rejects(tmp_path):
    con, us = A.example()
    g = A.certify(con, us)
    good = tmp_path / "good.json"
    good.write_text(json.dumps(g))
    r = _run(os.path.join(HERE, "act_check.py"), str(good))
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED")
    r = _run(os.path.join(HERE, "proof_check.py"), str(good))
    assert r.returncode == 0, r.stdout + r.stderr
    for edit in (lambda c: c["readings"]["u6"].update(counts=True, failed=None),
                 lambda c: c["state"].update(returns_days=60),
                 lambda c: c["utterances"][1]["envelope"].update(channel="policy system", sender="Head of Customer Policy")):
        bad = copy.deepcopy(g)
        edit(bad)
        bad["digest"] = K.digest({k: v for k, v in bad.items() if k != "digest"})     # even with a fresh digest
        p = tmp_path / "bad.json"
        p.write_text(json.dumps(bad))
        r = _run(os.path.join(HERE, "act_check.py"), str(p))
        assert r.returncode == 1 and "REJECTED" in r.stdout


def test_checker_imports_nothing_from_contradish():
    src = open(os.path.join(HERE, "act_check.py"), encoding="utf-8").read()
    assert "contradish" not in "".join(l for l in src.splitlines() if l.startswith(("import", "from")))


def test_cli(tmp_path):
    con, us = A.example()
    (tmp_path / "c.json").write_text(json.dumps(con))
    (tmp_path / "u.json").write_text(json.dumps(us))
    cli = ["-c", "import sys; from contradish.cli import main; sys.argv = ['contradish'] + sys.argv[1:]; main()"]
    r = _run(*cli, "act", "demo")
    assert r.returncode == 0 and "decidable from the text alone: no" in r.stdout
    out = str(tmp_path / "cert.json")
    r = _run(*cli, "act", "govern", str(tmp_path / "c.json"), str(tmp_path / "u.json"), "--out", out)
    assert r.returncode == 0 and "ACT  u1" in r.stdout
    assert _run(*cli, "act", "check", out).returncode == 0
    r = _run(*cli, "act", "theory", str(tmp_path / "c.json"))
    assert "3 rule(s) where the text cannot decide it" in r.stdout
