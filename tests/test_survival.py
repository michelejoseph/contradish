from contradish import survival as S


def test_theorems_hold():
    r = S.check()
    assert r["holds"], r["problems"]
    for m in r["models"]:
        assert m["survives"] == m["holds"]
        if not m["holds"]:
            assert m["witness"]


def test_obligations_need_substitution():
    assert S.obligation(True)["survives"] and not S.obligation(False)["survives"]


def test_discretion_is_a_channel():
    assert S.discretion(1) == 0.0 and S.discretion(4) == 2.0


def test_audit_demo():
    (_, typical), (_, hardened) = S.demo()
    a = S.audit(typical)
    assert a["verdict"] == "DOES NOT SURVIVE"
    assert {f["condition"] for f in a["failures"]} == set(S.NAMES)
    b = S.audit(hardened)
    assert b["verdict"] == "SURVIVES" and b["limits"]


def test_audit_single_gap():
    _, hardened = S.demo()[1]
    gap = dict(hardened, channels=hardened["channels"] + [{"name": "browser", "gated": False}])
    a = S.audit(gap)
    assert [f["condition"] for f in a["failures"]] == ["mediation"]


def test_mcp_tool():
    from contradish import mcp_server as M
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "audit_authority_survival", "arguments": {"system": S.demo()[0][1]}}})["result"]
    assert r["structuredContent"]["verdict"] == "DOES NOT SURVIVE"
