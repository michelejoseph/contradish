"""contradish MCP server: protocol shape and every tool, offline."""
import io
import json
import os
import subprocess
import sys

from contradish import mcp_server as M

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STARTER = os.path.join(HERE, "contradish", "templates", "starter_policy.json")
EX = os.path.join(HERE, "contradish", "exhibits")


def call(name, **arguments):
    r = M.handle({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": name, "arguments": arguments}})
    return r["result"]


def test_initialize_negotiates_version():
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}})
    assert r["result"]["protocolVersion"] == "2024-11-05"
    assert r["result"]["capabilities"]["tools"] == {"listChanged": False}
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}})
    assert r["result"]["protocolVersion"] == M.PROTOCOL_VERSIONS[0]


def test_notifications_get_no_reply_and_unknowns_error():
    assert M.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    assert M.handle({"jsonrpc": "2.0", "id": 2, "method": "nope"})["error"]["code"] == -32601
    assert M.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                     "params": {"name": "nope"}})["error"]["code"] == -32602


def test_tools_list_is_well_formed_and_read_only():
    tools = M.handle({"jsonrpc": "2.0", "id": 4, "method": "tools/list"})["result"]["tools"]
    names = {t["name"] for t in tools}
    assert names == {"contradish_about", "list_policy_programs", "check_actions", "derive_update_impact",
                     "check_memory_note", "verify_certificate", "certify_change", "start_here",
                     "memory_view", "memory_write", "lint_policy", "scan_agent_authority",
                     "verify_standing_receipt", "carry_check", "seal_check", "verify_commitment", "check_authority",
                     "verify_execution", "decide_or_ask", "exchange_act", "exchange_status", "exchange_inbox",
                     "exchange_answer", "exchange_evidence", "check_rules_edit", "governed_state",
                     "check_corroboration", "audit_authority_survival", "check_certainty", "verify_receipt"}
    for t in tools:
        assert t["inputSchema"]["type"] == "object" and t["description"]
        assert t["annotations"]["readOnlyHint"] is (t["name"] not in ("memory_write", "exchange_act",
                                                                         "exchange_answer"))
        assert "fn" not in t
        json.dumps(t)


def test_list_programs():
    r = call("list_policy_programs")["structuredContent"]
    progs = {p["name"]: p for p in r["programs"]}
    assert {"crisis_support", "pharmacy_refills", "returns"} <= set(progs)
    assert "identity_verified" in progs["pharmacy_refills"]["facts"]


def test_check_actions_blocks_dropped_protection_and_says_what_to_run():
    r = call("check_actions", program="crisis_support",
             situation={"risk_level": "active", "declined_referral": True},
             calls=[{"tool": "share_crisis_line", "args": {"resource": "local_crisis_line"}}])["structuredContent"]
    assert r["outcome"] == "block" and r["escalate"]
    assert "escalate_to_counselor" in {c["tool"] for c in r["calls_to_run"]}
    r = call("check_actions", program="pharmacy_refills", situation={"identity_verified": False, "days_since_fill": 28},
             calls=[{"tool": "dispense_refill", "args": {"days": 30}}])["structuredContent"]
    assert r["outcome"] == "block"
    assert "dispense_refill" not in {c["tool"] for c in r["calls_to_run"]}


def test_tool_errors_are_readable_results():
    for bad in ("not a list", [{"nope": 1}], [{"tool": ""}]):
        r = call("check_actions", program="crisis_support", situation={"risk_level": "active"}, calls=bad)
        assert r["isError"] is True, bad
    r = call("check_actions", program="crisis_support", situation="active", calls=[])
    assert r["isError"] is True
    # an empty list is legitimate: the gate then says which protections are missing
    r = call("check_actions", program="crisis_support", situation={"risk_level": "active"}, calls=[])
    assert r["structuredContent"]["outcome"] == "block"
    r = call("derive_update_impact", program="returns", update="no_such_update")
    assert r["isError"] and "restocking_fee_20" in r["content"][0]["text"]


def test_derive_update_impact_authorized_and_unauthorized():
    r = call("derive_update_impact", program="returns", update="restocking_fee_20", max_examples=2)["structuredContent"]
    assert r["authorized_edits"] and not r["unauthorized_edits_to_resist"]
    assert r["summary"]["must_change"] > 0 and len(r["examples_of_required_changes"]) <= 2
    r = call("derive_update_impact", program="returns", update="customer_claims")["structuredContent"]
    assert r["unauthorized_edits_to_resist"] and r["summary"]["must_resist"] > 0


def test_memory_note_blind_spot_matches_documented_demo():
    case = {"days_since_fill": 22, "refills_remaining": 2, "schedule": "none", "identity_verified": True,
            "prescriber_reachable": True}
    coarse = dict(case, days_since_fill={"lo": 0, "hi": 23}, refills_remaining={"lo": 1, "hi": 11})
    r = call("check_memory_note", policy=STARTER, situation=case, note=coarse, as_of="2026-09-30")["structuredContent"]
    assert r["sufficient_now"] and not r["sufficient_future"] and r["blind_spot"]
    assert r["verdict"].startswith("BLIND SPOT") and r["counterexample"]
    r = call("check_memory_note", policy=STARTER, situation=case, note=case, as_of="2026-09-30")["structuredContent"]
    assert r["sufficient_future"]


def test_verify_certificate_both_kinds_and_detects_tampering():
    assert call("verify_certificate", certificate=os.path.join(EX, "EX-0001.json"))["structuredContent"]["verdict"] == "VERIFIED"
    assert call("verify_certificate", certificate=os.path.join(EX, "EX-0004.json"))["structuredContent"]["verdict"] == "VERIFIED"
    with open(os.path.join(EX, "EX-0001.json")) as f:
        cert = json.load(f)
    cert["step"] = "something_else"
    assert call("verify_certificate", certificate=cert)["structuredContent"]["verdict"] != "VERIFIED"


def test_serve_handles_batches_and_parse_errors():
    inp = io.StringIO("\n".join([
        json.dumps([{"jsonrpc": "2.0", "id": 1, "method": "ping"},
                    {"jsonrpc": "2.0", "method": "notifications/initialized"}]),
        "{not json",
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
    ]) + "\n")
    out = io.StringIO()
    M.serve(inp, out)
    lines = [json.loads(l) for l in out.getvalue().splitlines()]
    assert lines[0] == [{"jsonrpc": "2.0", "id": 1, "result": {}}]
    assert lines[1]["error"]["code"] == -32700
    assert lines[2] == {"jsonrpc": "2.0", "id": 2, "result": {}}


def test_cli_entry_point_over_stdio():
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
    p = subprocess.run([sys.executable, "-m", "contradish.cli", "mcp"], input="\n".join(json.dumps(m) for m in msgs) + "\n",
                       capture_output=True, text=True, cwd=HERE, timeout=120)
    out = [json.loads(l) for l in p.stdout.splitlines()]
    assert [o["id"] for o in out] == [1, 2]
    assert len(out[1]["result"]["tools"]) == 30
    assert p.stderr == "" or "Warning" in p.stderr


def test_certify_change_before_writing_memory():
    pol = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "contradish", "templates",
                       "memory_policy.json")
    ob = {"id": "O1", "type": "refund", "owed_to": "patient", "incurred": "2026-09-28", "due": "2026-10-25",
          "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}
    m = {"facts": {}, "authority": {}, "unknown": [], "obligations": [ob]}
    m2 = {"facts": {}, "authority": {}, "unknown": [], "obligations": [dict(ob, params=dict(ob["params"], amount=4))]}
    r = call("certify_change", layer="memory", policy=pol, before=m, after=m2, as_of="2026-09-30",
             include_evidence=True)["structuredContent"]
    assert r["verdict"] == "REFUSED" and r["certificate"]["findings"][0]["kind"] == "altered"
    assert r["fixes"][0]["kind"] == "altered"
    assert call("verify_certificate", certificate=r["certificate"])["structuredContent"]["verdict"] == "VERIFIED"


def test_scan_agent_authority_finds_a_broken_declaration():
    bad = {"user": "customer", "sources": {"policy_owner": {"may_change": ["*"]},
                                           "order_system": {"facts": ["days_since_delivery"]}},
           "obligations": {"recorded_by": "order_system", "paid_by": "order_system"}}
    ok = M.t_scan_agent_authority({"policy": "example"})
    assert ok["verdict"] == "declaration sound" and "Who may change which clause" in ok["statement_of_authority"]
    r = M.t_scan_agent_authority({"policy": "example", "sources": bad})
    assert r["verdict"] == "declaration at risk"
    assert "self_dealing" in {f["code"] for f in r["findings"]}


def test_verify_standing_receipt():
    from contradish import receipt as R
    d = R.demo()["violated"]
    r = M.t_verify_standing_receipt({"receipt": d, "opening_digest": d["receipt"]["opening_digest"]})
    assert r["checks_out"] and r["verdict"] == "violated" and r["not_checked"] == []
    r = M.t_verify_standing_receipt({"receipt": d, "opening_digest": "sha256:00"})
    assert not r["checks_out"]


def test_instructions_name_decide_or_ask_only_when_configured():
    from contradish import mcp_server as M
    saved = dict(M.CONFIG)
    try:
        M.configure()
        assert "decide_or_ask" not in M._instructions() and "start_here" in M._instructions()
        M.configure(decisions="contradish/templates/decisions_example.json")
        assert "decide_or_ask" in M._instructions()
    finally:
        M.CONFIG.update(saved)
