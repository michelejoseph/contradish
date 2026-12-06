"""The frame: derived from the policy, re-derived by the checker, refused where it cannot represent, set by an
authority (docs/FRAME.md)."""
import copy
import hashlib
import json
import os
import subprocess
import sys

import pytest

from contradish import evidence_check as E
from contradish import mcp_server as S
from contradish import semantic_resolution as R
from contradish import semantic_resolution_check as K
from contradish.frame import derive_frame
from contradish.guard import Guard, parse_calls
from contradish.memory_gate import ClaudeMemoryTool, MemoryGate, write_text
from contradish.policy_program import load_builtin_program
from contradish.quick_demo import AS_OF, stored_memory

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTS = {"days_since_delivery": 5, "category": "apparel", "opened": False, "reason": "defective", "tier": "standard"}


def _banded(irreversible="send_return_label"):
    p, _ = load_builtin_program("returns")
    spec = p.to_dict()
    spec["clauses"]["R2"]["define"]["eligible"] = [
        "and", "in_window", ["!=", "category", ["q", "final_sale"]],
        ["not", ["and", [">=", "price", 500], ["<=", "price", 1000]]]]
    spec["irreversible_tools"] = [irreversible]
    spec["fact_authority"] = {f: ["order_system"] for f in spec["facts"]}
    spec["sources"]["order_system"] = {"governs": []}
    return spec


def _ev(extra=None):
    ev = [{"fact": f, "value": v, "source": "order_system"} for f, v in FACTS.items()]
    return ev + (extra or [])


def _redigest(c):
    body = {k: v for k, v in c.items() if k != "digest"}
    c["digest"] = "sha256:" + hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                         ensure_ascii=False).encode()).hexdigest()
    return c


def test_both_implementations_derive_the_same_frame():
    for name in ("returns", "pharmacy_refills", "crisis_support"):
        p, _ = load_builtin_program(name)
        assert derive_frame(p) == E.derive_frame(p.to_dict())
        assert derive_frame(p)["exact"]
    spec = _banded()
    spec["clauses"]["R11"] = {"steps": {"x": {"tool": "t", "when": [">", ["-", "price", "return_shipping_fee"], 50],
                                              "args": {}}}}
    spec["procedure"].append("x")
    a, b = derive_frame(spec), E.derive_frame(spec)
    assert a == b and a["facts"]["price"]["thresholds"] == [500, 1000]
    assert {499.99, 500, 1000.01} <= set(a["facts"]["price"]["points"])
    assert not a["exact"] and a["inexact_facts"] == ["price"]


def test_the_guard_no_longer_approves_a_forbidden_band():
    g = Guard(_banded(), mode="enforce")
    d = g.check(_ev(), [{"tool": "send_return_label", "args": {"prepaid": True}}], as_of="2026-12-01")
    assert d.certificate["derivation"]["steps"]["label"]["verdict"] != "JUSTIFIED"
    assert d.calls_to_run() == [] and E.check_decision(d.certificate)["verdict"] == "VERIFIED"
    d = g.check(_ev([{"fact": "price", "value": 750, "source": "order_system"}]),
                [{"tool": "send_return_label", "args": {"prepaid": True}}], as_of="2026-12-01")
    assert d.outcome == "block" and E.check_decision(d.certificate)["verdict"] == "VERIFIED"


def test_a_certificate_over_a_narrower_frame_is_rejected():
    g = Guard(_banded(), mode="enforce")
    d = g.check(_ev([{"fact": "price", "value": 200, "source": "order_system"}]), [], as_of="2026-12-01")
    assert E.check_decision(d.certificate)["verdict"] == "VERIFIED"
    c = copy.deepcopy(d.certificate)
    c["frame"]["facts"]["price"]["points"] = [0, 100, 5000]
    assert E.check_decision(_redigest(c))["verdict"] == "REJECTED"
    c = copy.deepcopy(d.certificate)
    c["frame"]["facts"]["price"]["thresholds"] = []
    c["frame"]["digest"] = "sha256:" + "0" * 64
    assert E.check_decision(_redigest(c))["verdict"] == "REJECTED"


def test_an_inexact_comparison_blocks_irreversible_calls_until_the_fact_is_pinned():
    spec = _banded("issue_refund")
    spec["clauses"]["R2"]["define"]["eligible"] = ["and", "in_window", ["!=", "category", ["q", "final_sale"]]]
    spec["clauses"]["R6"]["steps"]["refund"]["when"] = ["and", "eligible", ["<=", "refund_amount", 400]]
    g = Guard(spec, mode="enforce")
    call = [{"tool": "issue_refund", "args": {"amount": 200}}]
    d = g.check(_ev([{"fact": "price", "lo": 100, "hi": 300, "source": "order_system"}]), call, as_of="2026-12-01")
    assert d.outcome == "block" and d.certificate["derivation"]["frame_open"] == ["price"]
    assert E.check_decision(d.certificate)["verdict"] == "VERIFIED"
    d = g.check(_ev([{"fact": "price", "value": 200, "source": "order_system"}]), call, as_of="2026-12-01")
    assert d.outcome == "allow" and E.check_decision(d.certificate)["verdict"] == "VERIFIED"


@pytest.mark.parametrize("item", [
    {"function_call": {"name": "delete_everything", "args": {}}},
    {"type": "function", "function": {"name": "issue_refund", "arguments": "{not json"}},
    {"tool": "issue_refund", "args": "amount=5"},
    42,
])
def test_unreadable_proposals_are_refused_not_dropped(item):
    calls, bad = parse_calls([item])
    assert calls == [] and len(bad) == 1
    g = Guard(_banded(), mode="enforce")
    d = g.check(_ev([{"fact": "price", "value": 200, "source": "order_system"}]), [item], as_of="2026-12-01")
    assert d.outcome in ("block", "deliver") and d.unreadable
    assert d.certificate["derivation"]["unreadable"]
    assert E.check_decision(d.certificate)["verdict"] == "VERIFIED"


def test_resolution_respects_the_frame():
    p, _ = load_builtin_program("returns")
    spec = p.to_dict()
    spec["clauses"]["R11"] = {"steps": {"manager": {"tool": "escalate",
                                                    "when": ["and", [">", "price", 250], ["<", "price", 300]],
                                                    "args": {}}}}
    spec["procedure"].append("manager")
    c = R.resolve(spec, {"days_since_delivery": 5}, ["manager"])
    assert c["verdict"] == "REFINE" and c["find_out"] == "price" and K.check(c)["verdict"] == "VERIFIED"
    bad = copy.deepcopy(c)
    bad["frame"]["facts"]["price"]["points"] = [0, 100, 5000]
    body = {k: v for k, v in bad.items() if k != "digest"}
    bad["digest"] = K.sha(body)
    assert K.check(bad)["verdict"] == "REJECTED"


def test_mcp_memory_write_frame_is_the_operators(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(S, "CONFIG", {"policy": None, "log": None, "writer": None, "trust_proposed_by": False})
    open("governed-memory.json", "w").write(write_text("", stored_memory()))

    def call(**a):
        return S.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                         "params": {"name": "memory_write", "arguments": a}})["result"]
    target = tmp_path / "elsewhere.log"
    assert call(policy="pharmacy", as_of=AS_OF, ops=[{"op": "note", "text": "x"}], log=str(target)).get("isError")
    assert not target.exists()
    assert call(policy={"id": "mine", "facts": {}, "clauses": {}}, as_of=AS_OF, ops=[]).get("isError")
    r = call(policy="pharmacy", as_of=AS_OF, ops=[{"op": "note", "text": "x"}], proposed_by="pharmacy_owner")
    r = r["structuredContent"]
    assert r["attributed_to"] == "agent" and r["claimed_by"] == "pharmacy_owner"
    S.configure(policy="pharmacy", log=str(tmp_path / "certs.jsonl"))
    assert call(policy="returns", as_of=AS_OF, ops=[]).get("isError")
    assert call(as_of=AS_OF, ops=[{"op": "note", "text": "y"}])["structuredContent"]["committed"] is True
    assert (tmp_path / "certs.jsonl").exists()
    S.configure()


def test_memory_tool_treats_other_spellings_of_the_governed_file_as_governed(tmp_path):
    gate = MemoryGate("pharmacy", as_of=AS_OF)
    tool = ClaudeMemoryTool(str(tmp_path), gate)
    with open(os.path.join(tmp_path, "memories", "governed.json"), "w") as f:      # seeded by the operator
        f.write(write_text("", stored_memory()))
    assert tool._is_governed(tool._fs("/memories/GOVERNED.json"))
    assert tool._is_governed(tool._fs("/memories/Governed.JSON"))
    assert tool._holds_governed(tool._fs("/memories"))
    assert not tool._is_governed(tool._fs("/memories/notes.md"))
    # a write through another spelling is checked: an invalid body is refused, the governed file untouched
    before = open(os.path.join(tmp_path, "memories", "governed.json")).read()
    out = tool.handle({"command": "create", "path": "/memories/GOVERNED.json", "file_text": "not json"})
    assert out.startswith("Refused")
    assert open(os.path.join(tmp_path, "memories", "governed.json")).read() == before


def test_nested_governed_file_cannot_be_renamed_away_with_its_directory(tmp_path):
    gate = MemoryGate("pharmacy", as_of=AS_OF)
    tool = ClaudeMemoryTool(str(tmp_path), gate, governed="/memories/team/governed.json")
    os.makedirs(os.path.join(tmp_path, "memories", "team"))
    with open(os.path.join(tmp_path, "memories", "team", "governed.json"), "w") as f:
        f.write(write_text("", stored_memory()))
    out = tool.handle({"command": "rename", "old_path": "/memories/team", "new_path": "/memories/old"})
    assert not out.startswith("Renamed")
    assert os.path.exists(os.path.join(tmp_path, "memories", "team", "governed.json"))


def test_declaration_frame_owner():
    from contradish import standing_decl as D
    ex = json.load(open(os.path.join(ROOT, "contradish", "templates", "scan_sources_example.json")))
    assert D.validate(ex) == []
    assert D.validate(dict(ex, frame={"set_by": "customer"}))
    assert D.validate(dict(ex, frame={"set_by": "nobody"}))


def test_cli_frame_and_typo(tmp_path):
    env = dict(os.environ, PYTHONPATH=ROOT)
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "frame", "returns"], capture_output=True, text=True,
                       env=env, cwd=str(tmp_path))
    assert r.returncode == 0 and "EXACT" in r.stdout
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "scna"], capture_output=True, text=True, env=env,
                       cwd=str(tmp_path))
    assert r.returncode == 2 and "Did you mean: scan" in r.stderr
