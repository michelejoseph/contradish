import json
import os
import subprocess
import sys

from contradish import authority as A
from contradish import authority_check as C
from contradish import authority_demo as D

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_demo_scenarios_both_implementations():
    for r in D.run():
        assert r["verdict"] == r["independent"] == r["expect"], r


def test_fuzz_agreement_and_properties():
    for seed in (11, 12):
        f = D.fuzz(60, seed=seed)
        assert not f["problems"], f["problems"][:3]
        assert f["tally"]["AUTHORIZED"] > 0 and f["tally"]["NOT_AUTHORIZED"] > 0


def test_conflict_ignores_order_titles_and_timing():
    P, K = D.P, D.K
    r = A.root("pricing", sorted([P["abebe"], P["chen"]]), {"max": 1, "currency": "USD"}, anchor=K["acme"])
    a = A.directive(r, "x", "A", K["abebe"])
    b = A.directive(r, "x", "B", K["chen"])
    act = {"actor": P["chen"], "scope": "pricing", "amount": 0, "currency": "USD", "at": D.AT, "decision": "x",
           "choice": "B"}
    for sts in ([r, a, b], [r, b, a], [b, a, r]):
        assert A.evaluate(sts, act, [P["acme"]])["verdict"] == "CONFLICT"
        assert C.check(sts, act, [P["acme"]])["verdict"] == "CONFLICT"
    agreed = A.directive(r, "x", "B", K["abebe"])
    assert A.evaluate([r, agreed, b], act, [P["acme"]])["verdict"] == "AUTHORIZED"


def test_untrusted_anchor_and_expiry():
    P, K = D.P, D.K
    r = A.root("purchase", [P["abebe"]], {"max": 100, "currency": "USD", "until": "2026-12-01"}, anchor=K["acme"])
    act = {"actor": P["abebe"], "scope": "purchase", "amount": 50, "currency": "USD", "at": D.AT}
    assert A.evaluate([r], act, [P["acme"]])["verdict"] == "NOT_AUTHORIZED"          # expired before the act
    act["at"] = "2026-11-01T00:00:00+00:00"
    assert A.evaluate([r], act, [P["acme"]])["verdict"] == "AUTHORIZED"
    assert A.evaluate([r], act, [P["attacker"]])["verdict"] == "NOT_AUTHORIZED"       # anchor not trusted


def test_authority_check_runs_standalone(tmp_path):
    name, story, sts, act, expect = D.scenarios()[5]                                   # equal owners disagree
    (tmp_path / "b.json").write_text(json.dumps({"statements": sts, "act": act, "anchors": [D.P["acme"]]}))
    for f in ("authority_check.py", "ed25519.py"):
        (tmp_path / f).write_bytes(open(os.path.join(HERE, "contradish", f), "rb").read())
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "authority_check.py"), str(tmp_path / "b.json"),
                        "--json"], capture_output=True, text=True, cwd=str(tmp_path), timeout=120)
    assert json.loads(p.stdout)["verdict"] == "CONFLICT"
    import re
    code = open(os.path.join(HERE, "contradish", "authority_check.py")).read()
    assert not re.search(r"^\s*(import contradish|from contradish)", code, re.M)


def test_mcp_check_authority():
    from contradish import mcp_server as M
    name, story, sts, act, expect = D.scenarios()[5]
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "check_authority",
                             "arguments": {"statements": sts, "act": act, "anchors": [D.P["acme"]]}}})["result"]
    s = r["structuredContent"]
    assert s["verdict"] == "CONFLICT" and "do not pick a side" in s["next"]


def test_any_usable_chain_suffices_so_revocation_never_authorizes():
    # found by the 2,000-world fuzz: two roots over one scope, owners in conflict under one, decided under the other
    P, K = D.P, D.K
    lim = {"max": 100, "currency": "USD"}
    r1 = A.root("pricing", sorted([P["abebe"], P["chen"]]), lim, anchor=K["acme"])
    r2 = A.root("pricing", sorted([P["abebe"], P["okafor"]]), dict(lim, max=200), anchor=K["acme"])
    sts = [r1, r2, A.directive(r1, "d", "A", K["abebe"]), A.directive(r1, "d", "B", K["chen"]),
           A.directive(r2, "d", "A", K["abebe"])]
    act = {"actor": P["abebe"], "scope": "pricing", "amount": 50, "currency": "USD", "at": D.AT, "decision": "d",
           "choice": "A"}
    for impl in (lambda s: A.evaluate(s, act, [P["acme"]])["verdict"], lambda s: C.check(s, act, [P["acme"]])["verdict"]):
        assert impl(sts) == "AUTHORIZED"
        assert impl(sts + [A.revoke(r2, K["acme"])]) == "CONFLICT"
        assert impl(sts + [A.revoke(r1, K["acme"])]) == "AUTHORIZED"
