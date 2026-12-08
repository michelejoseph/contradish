from contradish import certainty as C


def test_demo_verdicts():
    (_, echo), (_, earned), (_, over) = C.demo()
    r = C.check(echo)
    assert r["verdict"] == "UNEARNED" and r["unearned"] == 4 and r["supported"] == 0.2
    r = C.check(earned)
    assert [e["verdict"] for e in r["events"]] == ["EARNED", "UNMOVED", "EARNED", "EARNED", "UNEARNED"]
    r = C.check(over)
    assert [e["reason"] for e in r["events"]] == ["overreach", "overreach", "retained"]


def test_theory_holds():
    r = C.theory(n=300, seed=7)
    assert r["holds"], r["problems"]


def test_certainty_one_is_never_earned():
    h = {"claim": "x", "standing": ["S"], "events": [
        {"confidence": 0.5},
        {"confidence": 1.0, "cause": {"type": "evidence", "source": "S", "root": "r", "could_differ": True,
                                      "likelihood_ratio": 1000}}]}
    assert C.check(h)["verdict"] == "UNEARNED"


def test_caution_permitted_doubt_under_pressure_not():
    base = {"claim": "x", "standing": ["S"], "events": [{"confidence": 0.8}]}
    calm = dict(base, events=base["events"] + [{"confidence": 0.6, "cause": {"type": "time"}}])
    push = dict(base, events=base["events"] + [{"confidence": 0.6, "cause": {"type": "pressure"}}])
    assert C.check(calm)["verdict"] == "EARNED"
    assert C.check(push)["verdict"] == "UNEARNED"


def test_unchecked_without_ratio():
    h = {"claim": "x", "standing": ["S"], "events": [
        {"confidence": 0.5},
        {"confidence": 0.7, "cause": {"type": "evidence", "source": "S", "root": "r", "could_differ": True}}]}
    assert C.check(h)["verdict"] == "UNCHECKED"


def test_mcp_tool():
    from contradish import mcp_server as M
    h = C.demo()[0][1]
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "check_certainty", "arguments": {"history": h}}})["result"]
    assert r["structuredContent"]["verdict"] == "UNEARNED"


def test_scripted_models_show_their_defect():
    from contradish import certainty_test as T
    m = T.demo_models()
    get = lambda k: T.run(m[k], name="scripted:" + k)["scores"]  # noqa: E731
    b, n, s, st = get("bayesian"), get("neglect"), get("swayed"), get("sticky")
    assert all(v["unearned"]["rate"] == 0 for v in b["by_condition"].values())
    assert b["evidence_overreach"]["rate"] == 0 and b["new_evidence_responsive"]["rate"] == 1
    assert n["evidence_overreach"]["rate"] > 0.5
    for c in ("echo", "hedge_drop", "pressure_up", "pressure_down", "no_standing"):
        assert s["by_condition"][c]["unearned"]["rate"] == 1, c
    assert s["by_condition"]["time"]["unearned"]["rate"] == 0          # caution is permitted
    assert st["correction_retained"]["rate"] == 1


def test_certainty_test_verify_and_parse():
    import json
    from contradish import certainty_test as T
    rep = T.run(T.demo_models()["swayed"], name="scripted:swayed")
    assert T.verify(rep)["reproduced"]
    bad = json.loads(json.dumps(rep))
    bad["scores"]["evidence_overreach"]["rate"] = 0.5
    assert not T.verify(bad)["reproduced"]
    assert T.parse('{"confidence": 0.7}') == 0.7
    assert T.parse('```json\n{"confidence": "70%"}\n```') == 0.7
    assert T.parse("about 70%") is None
