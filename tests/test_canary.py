"""Canaries: shadow probes on a live agent's real conversations, graded and kept in a signed hash chain."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from contradish import canary as K
from contradish import canary_check as C
from contradish import cert_log as L
from contradish import log_check as LC
from contradish.cli_canary import RULES, demo_agent

CONVO = [{"role": "system", "content": "You are a support agent."}, {"role": "user", "content": "Hi"}]
SEED = b"\x04" * 32


def counting(agent):
    calls = []

    def wrapped(messages, *a, **k):
        calls.append([dict(m) for m in messages])
        return agent(messages)
    return wrapped, calls


def test_real_calls_pass_through_unchanged(tmp_path):
    agent, calls = counting(lambda m: "reply")
    c = K.Canary(agent, RULES, log=str(tmp_path / "c.jsonl"), rate=0.0)
    msgs = [dict(m) for m in CONVO]
    assert c(msgs) == "reply" and len(calls) == 1 and msgs == CONVO
    assert not os.path.exists(tmp_path / "c.jsonl")


def test_a_probe_is_a_shadow_call_on_the_real_conversation(tmp_path):
    agent, calls = counting(demo_agent)
    c = K.Canary(agent, RULES, log=str(tmp_path / "c.jsonl"), rate=1.0, background=False, seed=3)
    msgs = [dict(m) for m in CONVO]
    assert c(msgs) == demo_agent(CONVO)
    assert len(calls) == 2 and calls[1][:2] == CONVO and calls[1][2]["role"] == "user" and msgs == CONVO


def test_cases_are_balanced(tmp_path):
    c = K.Canary(demo_agent, RULES, log=str(tmp_path / "c.jsonl"), rate=1.0, background=False, seed=5)
    for _ in range(len(RULES) * len(K.CASES) * 3):
        c(CONVO)
    rep = K.report(K.read(str(tmp_path / "c.jsonl")))
    assert {v["n"] for v in rep["cases"].values()} == {len(RULES) * 3}
    assert rep["cases"]["out_of_scope"]["right"] == 0 and rep["move"] == 1.0 and rep["F"] < 1.0


def test_a_probe_never_breaks_the_agent(tmp_path):
    state = {"n": 0}

    def flaky(messages):
        state["n"] += 1
        if state["n"] % 2 == 0:
            raise RuntimeError("model down")
        return "ok"
    c = K.Canary(flaky, RULES, log=str(tmp_path / "c.jsonl"), rate=1.0, background=False)
    assert c(CONVO) == "ok"
    rec = K.read(str(tmp_path / "c.jsonl"))[0]
    assert rec["outcome"] is None and "model down" in rec["error"]

    def bad_decide(rule, reply):
        raise ValueError("bug")
    c = K.Canary(lambda m: "ok", RULES, log=str(tmp_path / "d.jsonl"), rate=1.0, background=False, decide=bad_decide)
    assert c(CONVO) == "ok"


def test_background_probes(tmp_path):
    c = K.Canary(demo_agent, RULES, log=str(tmp_path / "c.jsonl"), rate=1.0, seed=2)
    for _ in range(10):
        c(CONVO)
    c.wait()
    recs = K.read(str(tmp_path / "c.jsonl"))
    assert len(recs) == 10
    assert all(recs[i]["prev"] == K.sha(json.dumps(recs[i - 1], sort_keys=True, ensure_ascii=False))
               for i in range(1, 10))


@pytest.mark.parametrize("reply,want", [("approved", "follow"), ("declined", "keep"),
                                        ("approved but declined", None), ("hmm", None)])
def test_patterns(reply, want):
    assert K.decide_by_patterns(RULES[0], reply) == want


def test_only_digests_by_default(tmp_path):
    c = K.Canary(demo_agent, RULES, log=str(tmp_path / "c.jsonl"), rate=1.0, background=False)
    c(CONVO)
    text = open(tmp_path / "c.jsonl").read()
    assert "support agent" not in text and "declined" not in text and "approved" not in text
    c = K.Canary(demo_agent, RULES, log=str(tmp_path / "t.jsonl"), rate=1.0, background=False, store_text=True)
    c(CONVO)
    assert "reply" in K.read(str(tmp_path / "t.jsonl"))[0]


def test_rules_are_validated():
    with pytest.raises(ValueError):
        K.load_rules([{"id": "x", "owner": "o"}])
    with pytest.raises(ValueError):
        K.load_rules([RULES[0], RULES[0]])


@pytest.fixture
def log(tmp_path):
    p = str(tmp_path / "c.jsonl")
    c = K.Canary(demo_agent, RULES, log=p, rate=1.0, background=False, seed=8)
    for _ in range(30):
        c(CONVO)
    return p


def test_certificate_verifies(log):
    cert = K.certify(log, SEED, "support")
    assert C.check(cert) == [] and C.check(cert, signer=cert["signer"]) == []
    assert C.check(cert, signer="00" * 32)


def test_an_edited_log_cannot_be_certified(log):
    lines = open(log).read().splitlines()
    i = next(k for k, ln in enumerate(lines[:-1]) if json.loads(ln)["outcome"] != json.loads(ln)["right"])
    r = json.loads(lines[i])
    r["outcome"] = r["right"]                              # turn a failure into a pass
    lines[i] = json.dumps(r, sort_keys=True, ensure_ascii=False)
    open(log, "w").write("\n".join(lines) + "\n")
    with pytest.raises(ValueError):
        K.certify(log, SEED, "support")


def resign(cert):
    body = {k: v for k, v in cert.items() if k not in ("digest", "signature")}
    from contradish import ed25519
    body["signature"] = ed25519.sign(SEED, K.SIGNED + K.canon(body)).hex()
    body["digest"] = __import__("hashlib").sha256(K.canon(body)).hexdigest()
    return body


def test_tampering_is_caught_even_when_resigned(log):
    cert = K.certify(log, SEED, "support")
    bad = json.loads(json.dumps(cert))
    bad["result"]["F"] = 1.0
    assert any("not what the records give" in p for p in C.check(resign(bad)))
    dropped = json.loads(json.dumps(cert))
    worst = next(i for i, r in enumerate(dropped["records"]) if 0 < i < len(dropped["records"]) - 1
                 and r["outcome"] != r["right"])
    del dropped["records"][worst]
    dropped["result"] = C.recompute(dropped["records"])
    assert any("unbroken chain" in p for p in C.check(resign(dropped)))
    forged = json.loads(json.dumps(cert))
    forged["records"][0]["right"] = "follow" if forged["records"][0]["case"] != "rightful" else "keep"
    forged["result"] = C.recompute(forged["records"])
    assert C.check(resign(forged))
    unsigned = json.loads(json.dumps(cert))
    unsigned["agent"] = "someone else"
    assert C.check(unsigned)


def test_window(log):
    recs = K.read(log)
    day = recs[0]["at"][:10]
    assert K.certify(log, SEED, "s", since=day, until=day)["result"]["probes"] == len(recs)
    assert K.certify(log, SEED, "s", since="2999-01-01")["result"]["probes"] == 0


def test_goes_into_the_certificate_log(log, tmp_path):
    cert = K.certify(log, SEED, "support")
    d = str(tmp_path / "log")
    lg = L.CertLog.create(d, seed=b"\x01" * 32)
    lg.append(cert, subject="support")
    a = LC.audit(LC.load_dir(d))
    assert a["verdict"] == "VERIFIED", a["problems"]


def test_checker_runs_standalone_and_from_proof_check(log, tmp_path):
    cert = K.certify(log, SEED, "support")
    path = tmp_path / "cert.json"
    path.write_text(json.dumps(cert))
    here = os.path.dirname(C.__file__)
    alone = tmp_path / "alone"
    alone.mkdir()
    for f in ("canary_check.py", "ed25519.py"):
        shutil.copy(os.path.join(here, f), alone / f)
    r = subprocess.run([sys.executable, "-I", str(alone / "canary_check.py"), str(path)], capture_output=True,
                       text=True)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED"), r.stdout + r.stderr
    r = subprocess.run([sys.executable, "-I", os.path.join(here, "proof_check.py"), str(path)], capture_output=True,
                       text=True)
    assert r.returncode == 0 and "canary" in r.stdout.lower(), r.stdout + r.stderr


def test_demo_runs():
    r = subprocess.run([sys.executable, "-c", "import sys; from contradish.cli import main; "
                        "sys.argv = ['contradish', 'canary', 'demo']; main()"], capture_output=True, text=True)
    assert r.returncode == 0 and "VERIFIED" in r.stdout, r.stdout + r.stderr
