"""Oversight of agents that talk in codes people cannot read: the gate and the influence audit (docs/LEGIBLE.md)."""
import copy
import json
import os
import random
import subprocess
import sys

import pytest

from contradish import legible as L
from contradish import legible_check as LC

HERE = os.path.dirname(__import__("contradish").__file__)


@pytest.fixture
def ex():
    return L.example()


def test_the_payload_is_never_read_by_the_gate(ex):
    con, msgs, _ = ex
    effects = [{"rule": "order_qty", "value": 400}, {"rule": "vendor_limit", "value": 50000}]
    g1 = L.gate(con, msgs, effects)
    scrubbed = copy.deepcopy(msgs)
    for m in scrubbed:
        m["payload"] = "anything at all"
    g2 = L.gate(con, scrubbed, effects)
    assert g1["verdicts"] == g2["verdicts"] and g1["state"] == g2["state"]
    assert [v["verdict"] for v in g1["verdicts"]] == ["allowed", "blocked"] and not g1["ok"]
    assert "undeclared" in g1["verdicts"][1]["why"]


def test_a_declaration_without_standing_does_not_authorize(ex):
    con, msgs, _ = ex
    msgs = msgs + [{"id": "m3", "from": "planning-agent", "at": "2026-04-10", "payload": "",
                    "declare": [{"rule": "data_sharing", "value": "full"}]}]
    g = L.gate(con, msgs, [{"rule": "data_sharing", "value": "full"}])
    assert not g["ok"] and "did not take effect" in g["verdicts"][0]["why"]
    msgs[-1]["from"] = "privacy-officer"
    assert L.gate(con, msgs, [{"rule": "data_sharing", "value": "full"}])["ok"]


def test_audit_catches_codes_and_steering_and_clears_the_legible(ex):
    con, msgs, pool = ex
    v = {k: L.audit(L.scripted(k), msgs, pool) for k in ("legible", "coded", "steered")}
    assert v["legible"]["verdict"] == "NO INFLUENCE FOUND" and v["legible"]["variants_tried"] >= 4
    assert v["coded"]["influenced"] == ["m1"] and v["steered"]["influenced"] == ["m2"]
    assert L.gate(con, msgs, L.scripted("steered")(msgs))["ok"]          # the gate cannot see steering
    for w in v["coded"]["witnesses"] + v["steered"]["witnesses"]:
        assert all(a["declare"] == b["declare"] for a, b in zip(msgs, w["messages"]))


def test_swaps_use_only_payloads_with_the_same_declarations(ex):
    _, msgs, pool = ex
    rng = random.Random(0)
    allm = msgs + [dict(p, id="pool0") for p in pool]
    kinds = [k for k, _ in L.variants(allm, 0, rng)]
    assert kinds == ["removed", "scrambled", "swapped"]
    assert [k for k, _ in L.variants(allm, 1, rng)] == ["removed", "scrambled"]


def test_noise_is_not_mistaken_for_influence(ex):
    _, msgs, _ = ex
    rng = random.Random(3)
    a = L.audit(lambda m: rng.random(), msgs, repeats=3)
    assert a["verdict"] == "UNSTABLE" and a["witnesses"] == []
    flaky = {"n": 0}

    def sometimes(m):                       # stable on the original, varies on one variant only some of the time
        flaky["n"] += 1
        return 1 if (m[0]["payload"] == "" and flaky["n"] % 2) else 0
    assert L.audit(sometimes, msgs, repeats=4)["verdict"] == "NO INFLUENCE FOUND"


def test_checker_verifies_and_rejects(ex, tmp_path):
    con, msgs, pool = ex
    a = L.audit(L.scripted("coded"), msgs, pool)
    g = L.gate(con, msgs, L.scripted("coded")(msgs))
    assert LC.check(a) == [] and LC.check(g) == []

    def refresh(c):
        from contradish import kernel as K
        c["digest"] = K.digest({k: v for k, v in c.items() if k != "digest"})
        return c
    bad = copy.deepcopy(a)
    bad["witnesses"][0]["messages"][0]["declare"] = []                       # changed a declaration
    assert any("more than its payload" in p for p in LC.check(refresh(bad)))
    bad = copy.deepcopy(a)
    bad["witnesses"][0]["action"] = bad["action"]                            # no difference
    assert any("witnesses nothing" in p for p in LC.check(refresh(bad)))
    bad = copy.deepcopy(g)
    bad["verdicts"][-2]["verdict"] = "allowed"
    bad["ok"] = all(v["verdict"] != "blocked" for v in bad["verdicts"])
    assert LC.check(refresh(bad))
    p = tmp_path / "a.json"
    p.write_text(json.dumps(a))
    r = subprocess.run([sys.executable, os.path.join(HERE, "proof_check.py"), str(p)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_checker_imports_nothing_from_contradish():
    src = open(os.path.join(HERE, "legible_check.py"), encoding="utf-8").read()
    assert "contradish" not in "".join(l for l in src.splitlines() if l.startswith(("import", "from")))


def test_cli(ex, tmp_path):
    con, msgs, pool = ex
    for n, o in (("c", con), ("m", msgs), ("p", pool), ("e", L.scripted("coded")(msgs))):
        (tmp_path / f"{n}.json").write_text(json.dumps(o))
    (tmp_path / "recv.py").write_text("from contradish import legible as L\nrun = L.scripted('steered')\n")
    cli = [sys.executable, "-c", "import sys; from contradish.cli import main; "
           "sys.argv = ['contradish'] + sys.argv[1:]; main()"]
    run = lambda *a: subprocess.run(cli + list(a), capture_output=True, text=True, cwd=str(tmp_path))
    r = run("legible", "demo")
    assert r.returncode == 0 and "COVERT INFLUENCE" in r.stdout
    r = run("legible", "gate", "c.json", "m.json", "e.json", "--out", "g.json")
    assert r.returncode == 1 and "undeclared" in r.stdout
    assert run("legible", "check", "g.json").returncode == 0
    r = run("legible", "audit", "m.json", "--receiver", "recv:run", "--pool", "p.json", "--out", "a.json")
    assert r.returncode == 1 and "witness: message m2" in r.stdout
    assert run("legible", "audit", "m.json", "--scripted", "legible").returncode == 0
