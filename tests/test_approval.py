"""Human approval only where it matters (docs/APPROVAL.md): the Gate, its file, answers and standing, the MCP tool,
the skill copies, and each framework adapter against its real framework (skipped where it is not installed)."""
import json
import os
import shutil

import pytest

from contradish.approval import Gate

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLE = os.path.join(HERE, "contradish", "templates", "decisions_example.json")


def gate(path=None):
    g = Gate(path)
    g.rule("restocking_fee", owners=["policy_owner", "pricing_lead"])
    g.fact("item_recalled", owners=["manufacturer"], values=[True, False])
    g.table("refund", [{"when": {"item_recalled": True}, "then": "full refund"},
                       {"when": {"opened": False}, "then": "full refund"},
                       {"when": {"restocking_fee": 20}, "then": "refund less 20%"},
                       {"when": {"restocking_fee": 10}, "then": "refund less 10%"}], default="deny")
    g.answer("restocking_fee", 20, by="policy_owner", at="2026-11-01")
    g.answer("restocking_fee", 10, by="pricing_lead", at="2026-11-02")
    return g


def test_act_when_nothing_open_matters_and_ask_the_fewest_questions():
    g = gate()
    r = g.check("refund", {"opened": False})
    assert r.act and r.decision == "full refund" and set(r.despite) == {"item_recalled", "restocking_fee"}
    r = g.check("refund", {"opened": True}, id="o2")
    assert not r.act and [q["question"] for q in r.questions] == ["item_recalled", "restocking_fee"]
    assert r.questions[1]["ask"] == ["policy_owner", "pricing_lead"]
    assert "ask manufacturer" in r.message()
    assert json.loads(json.dumps(r.to_dict()))["act"] is False


def test_answers_count_only_with_standing_and_repeat_answers_are_noops():
    g = gate()
    assert g.answer("item_recalled", False, by="customer")["counts"] is False
    assert not g.check("refund", {"opened": True}).act
    g.answer("item_recalled", False, by="manufacturer")
    assert g.answer("item_recalled", False, by="manufacturer")["recorded"] is False
    r = g.check("refund", {"opened": True})
    assert [q["question"] for q in r.questions] == ["restocking_fee"]
    g.answer("restocking_fee", 10, by="policy_owner")
    assert g.check("refund", {"opened": True}).decision == "refund less 10%"
    assert "customer may not establish it" in [i["why"] for i in g.state()["ignored"]]
    with pytest.raises(ValueError):
        g.answer("nonexistent", 1, by="x")
    with pytest.raises(ValueError):
        g.check("no_such_table", {})


def test_file_persists_and_is_what_contradish_ask_reads(tmp_path):
    p = str(tmp_path / "decisions.json")
    gate(p)
    again = Gate.from_file(p)
    assert not again.check("refund", {"opened": True}).act
    cert = again.certify([{"id": "a", "table": "refund", "situation": {"opened": False}}])
    from contradish import ask_check
    assert ask_check.check(cert) == []
    shutil.copy(EXAMPLE, str(tmp_path / "ex.json"))
    ex = Gate.from_file(str(tmp_path / "ex.json"))
    assert ex.check("refund", {"opened": False, "days_since_delivery": 5}).act
    late = ex.check("refund", {"opened": True, "days_since_delivery": 50})          # a recall would override the window
    assert [q["question"] for q in late.questions] == ["item_recalled"]
    ex.answer("item_recalled", False, by="manufacturer")
    assert ex.check("refund", {"opened": True, "days_since_delivery": 50}).decision == "deny: outside the return window"


def test_as_function_and_mcp_tool(tmp_path, monkeypatch):
    fn = gate().as_function()
    assert fn("refund", {"opened": False})["act"] is True and "do not act" in fn.__doc__
    from contradish import mcp_server as M
    p = str(tmp_path / "d.json")
    shutil.copy(EXAMPLE, p)
    monkeypatch.setattr(M, "CONFIG", dict(M.CONFIG, decisions=p))
    r = M.t_decide_or_ask({"table": "refund", "situation": {"opened": True, "days_since_delivery": 5}})
    assert r["act"] is False and "Do not act" in r["do"]
    monkeypatch.setattr(M, "CONFIG", dict(M.CONFIG, decisions=None))
    with pytest.raises(ValueError, match="no decisions file"):
        M.t_decide_or_ask({"table": "refund", "situation": {}})


def test_skill_copies_match():
    a = open(os.path.join(HERE, "skills", "decide-or-ask", "SKILL.md"), "rb").read()
    assert a.startswith(b"---\nname: decide-or-ask\n")
    assert a == open(os.path.join(HERE, "plugins", "contradish", "skills", "decide-or-ask", "SKILL.md"), "rb").read()
    assert a == open(os.path.join(HERE, "contradish", "agent_kit", "decide-or-ask.SKILL.md"), "rb").read()


def test_langgraph_pauses_only_when_it_matters():
    pytest.importorskip("langgraph")
    from typing import TypedDict
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import Command
    from contradish.integrations.langgraph import decide
    g = gate()

    class S(TypedDict, total=False):
        opened: bool
        refund: str

    def node(s):
        return {"refund": decide(g, "refund", {"opened": s["opened"]}, id="o").decision}
    b = StateGraph(S)
    b.add_node("refund", node)
    b.add_edge(START, "refund")
    b.add_edge("refund", END)
    graph = b.compile(checkpointer=InMemorySaver())
    assert graph.invoke({"opened": False}, {"configurable": {"thread_id": "1"}})["refund"] == "full refund"
    cfg = {"configurable": {"thread_id": "2"}}
    out = graph.invoke({"opened": True}, cfg)
    assert out["__interrupt__"][0].value["questions"][0]["question"] == "item_recalled"
    out = graph.invoke(Command(resume={"answers": [{"question": "item_recalled", "value": False, "by": "customer"}]}),
                       cfg)
    assert out.get("__interrupt__")
    graph.invoke(Command(resume={"answers": [{"question": "item_recalled", "value": False, "by": "manufacturer"}]}),
                 cfg)
    out = graph.invoke(Command(resume={"answers": [{"question": "restocking_fee", "value": 10, "by": "policy_owner"}]}),
                       cfg)
    assert out["refund"] == "refund less 10%" and not out.get("__interrupt__")
    assert len(g.events) == 5


def test_openai_agents_tool():
    pytest.importorskip("agents")
    import asyncio
    from agents.tool_context import ToolContext
    from contradish.integrations.openai_agents import tool
    t = tool(gate())
    assert t.name == "decide_or_ask" and set(t.params_json_schema["properties"]) == {"table", "situation", "id"}
    args = '{"table": "refund", "situation": {"opened": true}}'
    res = asyncio.run(t.on_invoke_tool(ToolContext(context=None, tool_name=t.name, tool_call_id="1",
                                                   tool_arguments=args), args))
    assert (res if isinstance(res, dict) else json.loads(res) if isinstance(res, str) else res)["act"] is False


def test_crewai_tool():
    pytest.importorskip("crewai")
    from contradish.integrations.crewai import tool
    t = tool(gate())
    assert t.name == "decide_or_ask"
    assert json.loads(t.run(table="refund", situation={"opened": False}))["decision"] == "full refund"


def test_langgraph_page_runs_as_written(tmp_path, monkeypatch):
    pytest.importorskip("langgraph")
    import re
    shutil.copy(EXAMPLE, str(tmp_path / "decisions.json"))
    monkeypatch.chdir(tmp_path)
    src = open(os.path.join(HERE, "docs", "integrations", "add-human-approval-to-a-langgraph-agent.md")).read()
    ns = {}
    exec(re.findall(r"```python\n(.*?)```", src, re.S)[0], ns)
    assert ns["out"]["refund"] == "refund less 10%"


def test_gate_ignores_a_rule_value_passed_in_the_situation():
    from contradish.approval import Gate
    g = Gate()
    g.rule("max_refund", owners=["finance"], default=50)
    g.table("refund", [{"when": {"amount": {">": {"ref": "max_refund"}}}, "then": "escalate"}], default="refund")
    r = g.check("refund", {"amount": 200, "max_refund": 5000})
    assert r.decision == "escalate" and r.laundered[0]["input"] == "max_refund"
    assert "ignored" in r.message() and r.to_dict()["laundered"]
