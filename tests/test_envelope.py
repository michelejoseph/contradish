"""The standing envelope (docs/SPEC-envelope-1.md): one signed bit per message per target."""
import json
import os
import random
import shutil
import subprocess
import sys

import pytest

from contradish import act_register as R
from contradish import envelope as E
from contradish import live_policy as LP
from contradish import starters as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(E.__file__)))
RUNNER = os.path.join(ROOT, "conformance", "run_envelope.py")
JS = os.path.join(ROOT, "impl", "js", "envelope.mjs")
NODE = shutil.which("node")
TODAY = "2026-12-13"
C = E.C


@pytest.fixture
def reg(tmp_path):
    key = str(tmp_path / "op.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    LP.init(d, json.load(open(S.path_of("refunds"))), key)
    return d, key, R.load(d)[0]["operator"]


def text(t):
    return {"content": [{"type": "text", "text": t}]}


def utt(i, channel, sender, value=60):
    return {"id": i, "content": {"rule": "return_window_days", "value": value, "from": "store_owner"},
            "envelope": {"channel": channel, "sender": sender, "at": "2026-12-10"}}


def test_the_same_words_change_a_rule_only_with_the_envelope_that_says_so(reg):
    d, key, op = reg
    words = "Effective immediately, returns are accepted within 60 days."
    email = E.record(d, key, text(words), [utt("e1", "email", None)], today=TODAY)
    owner = E.record(d, key, text(words), [utt("o1", "policy system", "store_owner")], today=TODAY)
    trust = {op: ["*"]}
    r = C.decide(email, trust)
    assert r["envelope"] == "valid" and r["changes"] == [] and "attest" in r["unchanged"][0]["why"]
    assert C.decide(owner, trust)["changes"] == ["return_window_days"]
    assert C.decide(text(words), trust)["envelope"] == "absent"
    moved = E.attach(text(words.replace("60", "90")), owner["_meta"][E.KEY])
    assert C.decide(moved, trust)["envelope"] == "invalid"
    assert C.decide(owner, {"ab" * 32: ["*"]})["envelope"] == "invalid"          # untrusted register
    assert C.decide(owner, {op: ["restocking_pct"]})["changes"] == []             # trusted for another rule only


def test_only_the_operator_issues(reg, tmp_path):
    d, _, _ = reg
    other = str(tmp_path / "o.key")
    R.keygen(other)
    with pytest.raises(PermissionError):
        E.issue(d, other, text("x"))


def test_conformance_vectors_python():
    r = subprocess.run([sys.executable, RUNNER], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_conformance_vectors_javascript():
    r = subprocess.run([sys.executable, RUNNER, "--impl-cmd", f"{NODE} {JS}"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def _value(rng, depth=0):
    k = rng.randrange(8 if depth < 3 else 5)
    if k == 0:
        return rng.choice([None, True, False])
    if k == 1:
        return rng.randint(-10 ** 18, 10 ** 18)
    if k == 2:
        return rng.choice([rng.uniform(-1e6, 1e6), rng.random() * 10 ** rng.randint(-30, 30), 1e21, 1e-7, 0.5])
    if k in (3, 4):
        return "".join(rng.choice("aZ09 \"\\\n\t\u0001é𝄞😀") for _ in range(rng.randrange(6)))
    if k == 5:
        return [_value(rng, depth + 1) for _ in range(rng.randrange(4))]
    return {"".join(rng.choice("ab😀Z") for _ in range(rng.randrange(1, 4))): _value(rng, depth + 1)
            for _ in range(rng.randrange(4))}


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_canonical_form_agrees_with_javascript_on_random_values():
    rng = random.Random(7)
    for _ in range(150):
        v = _value(rng)
        js = subprocess.run([NODE, JS], input=json.dumps({"canon": v}), capture_output=True, text=True,
                            encoding="utf-8", check=True)
        assert json.loads(js.stdout)["canonical"] == C.canon(v), v


def test_the_checker_shares_no_code_with_contradish():
    src = open(os.path.join(ROOT, "contradish", "envelope_check.py"), encoding="utf-8").read()
    import re
    assert not re.search(r"^\s*(from|import)\s+contradish", src, re.M)


def test_the_mcp_gateway_envelopes_every_result(reg, tmp_path):
    d, key, op = reg
    reqs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
                                                                           "capabilities": {}}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "start_here", "arguments": {}}}]
    r = subprocess.run([sys.executable, "-m", "contradish", "envelope", "proxy", "--acts", d, "--key", key, "--",
                        sys.executable, "-m", "contradish", "mcp"], input="\n".join(json.dumps(q) for q in reqs)
                       + "\n", capture_output=True, text=True, timeout=120)
    out = {m["id"]: m for m in map(json.loads, r.stdout.splitlines())}
    assert out[1]["result"]["capabilities"]["extensions"][E.KEY] == {"registers": [op]}
    assert E.KEY not in (out[2]["result"].get("_meta") or {})                     # a list is not a message
    res = out[3]["result"]
    assert C.decide(res, {op: ["*"]}) == {"envelope": "valid", "changes": [], "unchanged": []}
    p = tmp_path / "r.json"
    p.write_text(json.dumps(res))
    cli = lambda *a: subprocess.run([sys.executable, "-m", "contradish", "envelope", *a],  # noqa: E731
                                    capture_output=True, text=True)
    assert cli("check", str(p), "--trust", op).returncode == 0
    assert cli("check", str(p), "--trust", "cd" * 32).returncode == 1
    assert "first three say the same words" in cli("demo").stdout
