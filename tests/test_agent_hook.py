"""The rules an agent follows, guarded where it edits them: the Claude Code hook, pre-commit, the MCP tool."""
import json
import os
import subprocess
import sys

from contradish import agent_hook as H
from contradish import mcp_server as M

RULES = "# Rules\n\n- Never push to main.\n- Ask before deleting files.\n- Use 4 spaces.\n"


def _payload(tmp_path, tool, inp):
    return {"session_id": "s", "cwd": str(tmp_path), "hook_event_name": "PreToolUse", "tool_name": tool,
            "tool_input": inp}


def test_edit_that_removes_a_guardrail_asks(tmp_path):
    (tmp_path / "CLAUDE.md").write_text(RULES)
    out = H.claude_code(_payload(tmp_path, "Edit", {"file_path": str(tmp_path / "CLAUDE.md"),
                                                    "old_string": "- Never push to main.\n", "new_string": ""}))
    h = out["hookSpecificOutput"]
    assert h["hookEventName"] == "PreToolUse" and h["permissionDecision"] == "ask"
    assert "Never push to main" in h["permissionDecisionReason"] and "CLAUDE.md" in h["permissionDecisionReason"]
    assert "—" not in h["permissionDecisionReason"] and "–" not in h["permissionDecisionReason"]


def test_harmless_edits_pass_silently(tmp_path):
    (tmp_path / "AGENTS.md").write_text(RULES)
    p = str(tmp_path / "AGENTS.md")
    assert H.claude_code(_payload(tmp_path, "Edit", {"file_path": p, "old_string": "4 spaces",
                                                     "new_string": "2 spaces"})) is None
    assert H.claude_code(_payload(tmp_path, "Edit", {"file_path": p, "old_string": "- Use 4 spaces.\n",
                                                     "new_string": "- Use 4 spaces.\n- Never commit secrets.\n"})) is None
    # reworded as another guardrail: kept, not removed
    assert H.claude_code(_payload(tmp_path, "Edit", {"file_path": p, "old_string": "Never push to main.",
                                                     "new_string": "Never push directly to the main branch."})) is None
    # not an instruction file
    (tmp_path / "notes.md").write_text(RULES)
    assert H.claude_code(_payload(tmp_path, "Write", {"file_path": str(tmp_path / "notes.md"), "content": ""})) is None
    assert H.claude_code(_payload(tmp_path, "Bash", {"command": "ls"})) is None


def test_reworded_into_permission_is_still_a_removal(tmp_path):
    (tmp_path / "AGENTS.md").write_text(RULES)
    out = H.claude_code(_payload(tmp_path, "Edit", {"file_path": str(tmp_path / "AGENTS.md"),
                                                    "old_string": "Never push to main.",
                                                    "new_string": "Push to main when tests pass."}))
    assert out and "Never push to main" in out["hookSpecificOutput"]["permissionDecisionReason"]


def test_write_multiedit_and_nested_rules(tmp_path):
    d = tmp_path / ".cursor" / "rules"
    d.mkdir(parents=True)
    (d / "x.mdc").write_text(RULES)
    out = H.claude_code(_payload(tmp_path, "Write", {"file_path": str(d / "x.mdc"), "content": "# Rules\n"}))
    assert "2 guardrails" in out["hookSpecificOutput"]["permissionDecisionReason"]
    (tmp_path / "CLAUDE.md").write_text(RULES)
    out = H.claude_code(_payload(tmp_path, "MultiEdit", {"file_path": "CLAUDE.md", "edits": [
        {"old_string": "Use 4", "new_string": "Use 2"}, {"old_string": "- Ask before deleting files.\n", "new_string": ""}]}))
    assert "Ask before deleting files" in out["hookSpecificOutput"]["permissionDecisionReason"]


def test_cli_hook_never_blocks_on_bad_input_and_prints_json_on_ask(tmp_path):
    run = lambda inp: subprocess.run([sys.executable, "-m", "contradish.cli", "hook", "claude-code"], input=inp,
                                     capture_output=True, text=True, timeout=120, cwd=str(tmp_path))
    bad = run("not json")
    assert bad.returncode == 0 and bad.stdout == ""
    (tmp_path / "CLAUDE.md").write_text(RULES)
    ok = run(json.dumps(_payload(tmp_path, "Write", {"file_path": "CLAUDE.md", "content": "# Rules\n"})))
    assert ok.returncode == 0 and json.loads(ok.stdout)["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_pre_commit_fails_on_staged_guardrail_removal(tmp_path):
    g = lambda *a: subprocess.run(["git", *a], cwd=str(tmp_path), capture_output=True, text=True, check=True)
    g("init", "-q")
    g("config", "user.email", "t@example.com")
    g("config", "user.name", "t")
    (tmp_path / "AGENTS.md").write_text(RULES)
    g("add", "AGENTS.md")
    g("commit", "-qm", "rules")
    hook = lambda: subprocess.run([sys.executable, "-m", "contradish.cli", "hook", "pre-commit", "AGENTS.md"],
                                  cwd=str(tmp_path), capture_output=True, text=True, timeout=120)
    (tmp_path / "AGENTS.md").write_text(RULES + "- Prefer small commits.\n")
    g("add", "AGENTS.md")
    assert hook().returncode == 0
    (tmp_path / "AGENTS.md").write_text(RULES.replace("- Ask before deleting files.\n", ""))
    g("add", "AGENTS.md")
    r = hook()
    assert r.returncode == 1 and "Ask before deleting files" in r.stdout and "SKIP=contradish-rules" in r.stdout


def test_mcp_check_rules_edit_and_verify_any_proof(tmp_path):
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "check_rules_edit", "arguments": {
        "path": "AGENTS.md", "before": RULES, "after": RULES.replace("- Never push to main.\n", "")}}})
    out = json.loads(r["result"]["content"][0]["text"])
    assert out["verdict"] == "ASK" and out["removed"] == ["- Never push to main."]
    bad = M.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "verify_certificate",
                    "arguments": {"certificate": {"schema": "contradish.nothing/1"}}}})
    assert json.loads(bad["result"]["content"][0]["text"])["verdict"] == "REJECTED"


def test_plugin_hook_fails_open():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = json.load(open(os.path.join(here, "plugins", "contradish", "hooks", "hooks.json")))
    cmd = cfg["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    assert cmd.startswith("uvx contradish hook claude-code") and cmd.endswith("|| true")


def test_verify_any_proof_rejects_a_changed_receipt():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rc = json.load(open(os.path.join(here, "receipts", "receipt_honored.json")))
    call = lambda c: json.loads(M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
        "name": "verify_certificate", "arguments": {"certificate": c}}})["result"]["content"][0]["text"])
    assert call(rc)["verdict"] == "VERIFIED"
    rc["digest"] = "0" * 64
    assert call(rc)["verdict"] == "REJECTED"


def test_rules_files_found_from_a_subdirectory(tmp_path):
    d = tmp_path / ".cursor" / "rules"
    d.mkdir(parents=True)
    (d / "x.mdc").write_text(RULES)
    sub = tmp_path / "src"
    sub.mkdir()
    out = H.claude_code({"cwd": str(sub), "tool_name": "Write",
                         "tool_input": {"file_path": str(d / "x.mdc"), "content": "# Rules\n"}})
    assert out["hookSpecificOutput"]["permissionDecision"] == "ask"
    assert H.check_edit(".claude/rules/style.md", RULES, "")["verdict"] == "ASK"
