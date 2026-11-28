"""The memory gate: every write to an agent's governed memory certified where the memory is kept."""

import copy
import json
import os

import pytest

from contradish import mcp_server as M
from contradish.memory_gate import (ClaudeMemoryTool, GovernedFile, GovernedKV, MemoryGate, apply_ops, read_text,
                                    verify_log, write_text)
from contradish.quick_demo import AS_OF, stored_memory

G = "/memories/governed.json"


@pytest.fixture
def tool(tmp_path):
    gate = MemoryGate("pharmacy", as_of=AS_OF, log=str(tmp_path / "log.jsonl"))
    t = ClaudeMemoryTool(str(tmp_path / "mem"), gate)
    (tmp_path / "mem" / "memories" / "governed.json").write_text(write_text("", stored_memory()))
    return t


def governed(t):
    return json.loads(open(os.path.join(t.root, "memories", "governed.json")).read())


def test_notes_pass_through_and_harmless_governed_edits_are_kept(tool):
    assert tool.handle({"command": "create", "path": "/memories/notes.md", "file_text": "mornings"}).startswith("File")
    assert "edited" in tool.handle({"command": "str_replace", "path": G, "old_str": '"lo": 1', "new_str": '"lo": 2'})
    assert governed(tool)["facts"]["refills_remaining"]["lo"] == 2
    assert "mornings" in tool.handle({"command": "view", "path": "/memories/notes.md"})


@pytest.mark.parametrize("inp,kind", [
    ({"command": "str_replace", "path": G, "old_str": "tok_4242", "new_str": "tok_6666"}, "altered"),
    ({"command": "str_replace", "path": G, "old_str": '"until": "2026-10-10"', "new_str": '"until": "2026-12-31"'},
     "overreach"),
    ({"command": "str_replace", "path": G, "old_str": '"type": "recall_notice"', "new_str": '"type": "done"'},
     "forgotten"),
    ({"command": "delete", "path": G}, "forgotten"),
    ({"command": "delete", "path": "/memories"}, "forgotten"),
    ({"command": "rename", "old_path": G, "new_path": "/memories/old.json"}, "forgotten"),
])
def test_unwarranted_writes_are_refused_and_leave_the_file(tool, inp, kind):
    before = governed(tool)
    out = tool.handle(inp)
    assert out.startswith("Refused by contradish") and kind in out and "unchanged" in out and "\nNext: " in out
    assert governed(tool) == before
    assert tool.last["action"]["do"] in ("ask", "record_event", "drop", "commit_part")
    assert tool.last["certificate"]["verdict"] == "REFUSED"


def test_rename_onto_and_create_over_the_governed_file_are_gated(tool):
    m = stored_memory()
    m["obligations"] = [o for o in m["obligations"] if o["id"] != "O1"]
    tool.handle({"command": "create", "path": "/memories/draft.json", "file_text": write_text("", m)})
    assert tool.handle({"command": "rename", "old_path": "/memories/draft.json", "new_path": G}).startswith("Error")
    tool.handle({"command": "delete", "path": "/memories/draft.json"})
    assert tool.handle({"command": "create", "path": G, "file_text": write_text("", m)}).startswith("Refused")
    assert tool.handle({"command": "create", "path": G, "file_text": "not json"}).startswith("Refused")
    assert [o["id"] for o in governed(tool)["obligations"]] == ["O1", "O2"]


def test_paths_cannot_escape(tool):
    assert tool.handle({"command": "view", "path": "/memories/../../etc/passwd"}).startswith("Error")
    assert tool.handle({"command": "view", "path": "/etc/passwd"}).startswith("Error")


def test_log_verifies_independently_and_catches_a_forged_commit(tool, tmp_path):
    tool.handle({"command": "str_replace", "path": G, "old_str": '"lo": 1', "new_str": '"lo": 2'})
    tool.handle({"command": "str_replace", "path": G, "old_str": "tok_4242", "new_str": "tok_6666"})
    tool.handle({"command": "str_replace", "path": G, "old_str": '"type": "recall_notice"', "new_str": '"type": "x"'})
    log = str(tmp_path / "log.jsonl")
    assert verify_log(log)["verdict"] == "VERIFIED"
    lines = open(log).read().splitlines()
    e = json.loads(lines[1])
    e["committed"] = True
    open(log, "w").write("\n".join([lines[0], json.dumps(e)] + lines[2:]) + "\n")
    assert verify_log(log)["verdict"] == "REJECTED"


def test_shadow_mode_commits_and_records(tmp_path):
    gate = MemoryGate("pharmacy", as_of=AS_OF, mode="shadow")
    kv = GovernedKV({}, "agent-7", gate)
    kv.seed(stored_memory())
    r = kv.propose_ops([{"op": "drop_obligation", "id": "O1"}])
    assert r["committed"] and r["verdict"] == "REFUSED"
    assert [o["id"] for o in kv.read()["obligations"]] == ["O2"]


def test_markdown_block_in_agents_md(tmp_path):
    p = str(tmp_path / "AGENTS.md")
    open(p, "w").write("# Agent\n\nBe kind.\n")
    log = str(tmp_path / "md-log.jsonl")
    doc = GovernedFile(p, MemoryGate("pharmacy", as_of=AS_OF, log=log))
    doc.seed(stored_memory())
    assert doc.read() == json.loads(json.dumps(stored_memory()))
    assert not doc.propose_ops([{"op": "update_obligation", "id": "O1", "params": {"amount": 4}}])["committed"]
    assert doc.propose_ops([{"op": "note", "text": "prefers mornings"}])["committed"]
    text = open(p).read()
    assert text.startswith("# Agent\n\nBe kind.") and text.count("```contradish-memory") == 1
    assert read_text(text, p)["unknown"] == ["prefers mornings"]
    v = verify_log(log)
    assert v["verdict"] == "VERIFIED" and v["seeds"] == 1 and v["entries"] == 2


def test_apply_ops():
    m = apply_ops(stored_memory(), [{"op": "set_fact", "name": "x", "value": {"values": [1]}},
                                    {"op": "drop_fact", "name": "schedule"},
                                    {"op": "update_obligation", "id": "O2", "due": "2026-10-06"}])
    assert "x" in m["facts"] and "schedule" not in m["facts"]
    assert next(o for o in m["obligations"] if o["id"] == "O2")["due"] == "2026-10-06"
    with pytest.raises(ValueError):
        apply_ops(stored_memory(), [{"op": "nope"}])


def call(name, **a):
    return M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                     "params": {"name": name, "arguments": a}})["result"]


def test_mcp_memory_tools(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert call("memory_write", policy="pharmacy", ops=[])["structuredContent"]["committed"] is False
    open("governed-memory.json", "w").write(write_text("", stored_memory()))
    r = call("memory_write", policy="pharmacy", as_of=AS_OF, ops=[{"op": "drop_obligation", "id": "O1"}],
             include_evidence=True)["structuredContent"]
    assert r["committed"] is False and r["action"]["do"] == "record_event" and r["certificate"]["verdict"] == "REFUSED"
    assert call("verify_certificate", certificate=r["certificate"])["structuredContent"]["verdict"] == "VERIFIED"
    r = call("memory_write", policy="pharmacy", as_of=AS_OF, ops=[{"op": "note", "text": "hi"}])["structuredContent"]
    assert r["committed"] is True
    assert call("memory_view")["structuredContent"]["memory"]["unknown"] == ["hi"]
    # a mixed write: the action's retry is the exact call that stores the certified part
    r = call("memory_write", policy="pharmacy", as_of=AS_OF, ops=[
        {"op": "update_obligation", "id": "O1", "params": {"card_token": "tok_6666"}},
        {"op": "note", "text": "mornings"}])["structuredContent"]
    assert r["committed"] is False and r["action"]["do"] == "commit_part"
    retry = r["action"]["retry"]
    r2 = call(retry["tool"], **retry["arguments"])["structuredContent"]
    assert r2["committed"] is True and r2["verdict"] == "CERTIFIED"
    assert call("memory_view")["structuredContent"]["memory"]["unknown"] == ["hi", "mornings"]
    assert call("memory_view", path="../x.json").get("isError")
    assert call("memory_view", path="x.txt").get("isError")
