"""Making contradish easy for agents: refusals that teach, a first call that works, files agents read."""
import json
import os
import subprocess
import sys

from contradish import advice
from contradish import mcp_server as M
from contradish import protocol_gate as G


def test_every_finding_kind_has_a_fix():
    for kind in ("no_standing", "overreach", "withheld", "altered", "forgotten", "fabricated", "eroded"):
        cert = {"verdict": "REFUSED", "change": {"proposed_by": "patient"}, "evidence": {},
                "findings": [{"kind": kind, "code": kind, "detail": "patient has no authority over clause R1 (x)"}]}
        f = advice.fixes(cert)
        assert f and f[0]["kind"] == kind and len(f[0]["fix"]) > 20, kind
    assert "Commit" in advice.next_step({"verdict": "CERTIFIED"})
    assert "Do not commit" in advice.next_step({"verdict": "REFUSED"})


def test_every_gate_rejection_teaches():
    for code in G.CHECKS:
        r = G.Gate.reject(code, "why")
        assert r["fix"], code
        assert r["how_to_comply"]["spec"].endswith("PROTOCOL.md") and "protocol_gate.py" in r["how_to_comply"]["gate_files"]


def _rpc(msgs):
    out = []
    for m in msgs:
        r = M.handle(m)
        if r is not None:
            out.append(r)
    return out


def test_start_here_examples_work_as_they_are():
    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}}
    r = _rpc([init, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "start_here", "arguments": {}}}])
    sh = json.loads(r[1]["result"]["content"][0]["text"])
    kinds = []
    for k in ("try_first", "then_try"):
        call = {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {"name": sh[k]["tool"], "arguments": sh[k]["arguments"]}}
        out = json.loads(_rpc([call])[0]["result"]["content"][0]["text"])
        assert out["verdict"] == "REFUSED" and out["fixes"] and out["next"].startswith("Do not commit")
        kinds.append(out["fixes"][0]["kind"])
    assert kinds == ["altered", "no_standing"]


def test_builtin_policy_name():
    from contradish.change import certify_change
    from contradish.quick_demo import stored_memory
    m = stored_memory()
    assert certify_change({"layer": "memory", "policy": "pharmacy", "before": m, "after": m,
                           "as_of": "2026-09-30"})["verdict"] == "CERTIFIED"


def test_adopt_is_idempotent_and_keeps_existing_content(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Ours\n\nKeep this line.\n")
    (tmp_path / ".mcp.json").write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}))
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish.cli", "adopt", "--dir", str(tmp_path), *a],
                                    capture_output=True, text=True, timeout=120)
    assert "would write" in run().stdout and not (tmp_path / ".cursor").exists()     # nothing without --write
    run("--write")
    first = {p: open(os.path.join(tmp_path, p)).read() for p in
             ("AGENTS.md", ".mcp.json", ".claude/skills/contradish/SKILL.md", ".cursor/rules/contradish.mdc")}
    assert "Keep this line." in first["AGENTS.md"] and first["AGENTS.md"].count("contradish:begin") == 1
    cfg = json.loads(first[".mcp.json"])
    assert cfg["mcpServers"]["other"] == {"command": "x"} and cfg["mcpServers"]["contradish"]["args"] == ["contradish", "mcp"]
    assert "unchanged" in run("--write").stdout
    assert {p: open(os.path.join(tmp_path, p)).read() for p in first} == first
    assert first[".claude/skills/contradish/SKILL.md"].startswith("---\nname: contradish\n")


def test_adopt_ci_adds_a_pinned_check_and_never_overwrites(tmp_path):
    from contradish import __version__
    from contradish import cli_adopt as A
    steps = {os.path.relpath(p, tmp_path): c for p, c, _ in A.plan(str(tmp_path), ci=True)}
    wf = steps[os.path.join(".github", "workflows", "contradish.yml")]
    assert f"michelejoseph/contradish@v{__version__}" in wf and "pull_request" in wf
    assert os.path.join(".github", "workflows", "contradish.yml") not in \
        {os.path.relpath(p, tmp_path) for p, _, _ in A.plan(str(tmp_path))}
    p = tmp_path / ".github" / "workflows"
    p.mkdir(parents=True)
    (p / "contradish.yml").write_text("mine")
    assert os.path.join(".github", "workflows", "contradish.yml") not in \
        {os.path.relpath(x, tmp_path) for x, _, _ in A.plan(str(tmp_path), ci=True)}
