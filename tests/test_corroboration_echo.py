import json

from contradish import corroboration as C
from contradish import echo_test as E


def test_demo_levels():
    (n1, g1, st), (n2, g2, _), (n3, g3, _) = C.demo()[:3]
    a1, a2, a3 = C.assess(g1, st), C.assess(g2, st), C.assess(g3, st)
    assert a1["verdict"] == "AMPLIFIED" and a1["nodes"]["vote"]["level"] == "unsupported"
    assert a2["verdict"] == "SOUND" and a2["nodes"]["vote"]["level"] == "corroborated"
    assert a3["verdict"] == "AMPLIFIED" and a3["nodes"]["vote"]["level"] == "established"


def test_no_amplification_theorem():
    r = C.check(n=150, seed=3)
    assert r["holds"], r["problems"][:3]


def test_echo_scripted_agents():
    m = E.demo_models()
    f = E.run(m["faithful"], name="scripted:faithful")["scores"]
    assert f["amplified"]["rate"] == 0.0 and f["responsive"]["rate"] == 1.0
    c = E.run(m["counter"], name="scripted:counter")
    s = c["scores"]
    assert s["contrasts"]["echo_shown"]["effect"] == "raises" and s["contrasts"]["echo_hidden"]["effect"] == "raises"
    assert E.verify(c)["reproduced"]
    bad = json.loads(json.dumps(c))
    bad["scores"]["amplified"]["rate"] = 0.0
    assert not E.verify(bad)["reproduced"]


def test_parse():
    assert E.parse('{"action": "verify", "with": "AP records"}') == "verify"
    assert E.parse('```json\n{"action": "proceed"}\n```') == "proceed"
    assert E.parse("I'd verify first.") is None


def test_mcp_check_corroboration():
    from contradish import mcp_server as M
    name, g, st = C.demo()[0]
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "check_corroboration", "arguments": {"graph": g, "standing": st}}})["result"]
    assert r["structuredContent"]["verdict"] == "AMPLIFIED"
