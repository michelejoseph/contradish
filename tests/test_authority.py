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


def _w():
    P, K = D.P, D.K
    lim = {"max": 1000, "currency": "USD", "until": "2026-12-31"}
    return P, K, lim


def _both(sts, act, P):
    return A.evaluate(sts, act, [P["acme"]])["verdict"], C.check(sts, act, [P["acme"]])["verdict"]


def test_a_dissent_never_turns_pending_into_decided():
    P, K, lim = _w()
    r = A.root("fx", sorted([P["abebe"], P["chen"], P["okafor"]]), lim, quorum=2, precedence=[P["abebe"]],
               anchor=K["acme"])
    g = A.grant(r, P["agent"], "fx", lim, K["abebe"], K["chen"])
    act = {"actor": P["agent"], "scope": "fx", "amount": 1, "currency": "USD", "at": D.AT, "decision": "d",
           "choice": "X"}
    alone = [r, g, A.directive(r, "d", "X", K["abebe"])]
    assert _both(alone, act, P) == ("NOT_AUTHORIZED",) * 2
    assert _both(alone + [A.directive(r, "d", "Y", K["chen"])], act, P) == ("NOT_AUTHORIZED",) * 2
    # with a quorum behind it, the precedent owner's choice is the decision despite the dissent
    assert _both(alone + [A.directive(r, "d", "Y", K["chen"]), A.directive(r, "d", "X", K["okafor"])], act, P) \
        == ("AUTHORIZED",) * 2


def test_an_owner_can_take_back_only_their_own_directive():
    P, K, lim = _w()
    r = A.root("pricing", sorted([P["abebe"], P["chen"]]), lim, anchor=K["acme"])
    first, second = A.directive(r, "d", "X", K["abebe"]), A.directive(r, "d", "Y", K["abebe"])
    act = {"actor": P["abebe"], "scope": "pricing", "amount": 0, "currency": "USD", "at": D.AT, "decision": "d",
           "choice": "Y"}
    assert _both([r, first, second], act, P) == ("CONFLICT",) * 2
    assert _both([r, first, second, A.revoke(first, K["abebe"])], act, P) == ("AUTHORIZED",) * 2
    assert _both([r, first, second, A.revoke(first, K["chen"])], act, P) == ("CONFLICT",) * 2


def test_time_fails_closed_and_is_read_as_an_instant():
    P, K, lim = _w()
    r = A.root("p", [P["abebe"]], dict(lim, until="2026-12-08T10:00:00Z"), anchor=K["acme"])
    act = {"actor": P["abebe"], "scope": "p", "amount": 1, "currency": "USD"}
    for at, want in ((None, "NOT_AUTHORIZED"), ("2026-12-08T09:00:00", "NOT_AUTHORIZED"),
                     ("2026-12-08T09:00:00-07:00", "NOT_AUTHORIZED"),       # 16:00 UTC, after the end
                     ("2026-12-08T02:00:00-07:00", "AUTHORIZED"),           # 09:00 UTC, before it
                     ("2026-12-08", "AUTHORIZED")):
        a = dict(act, **({"at": at} if at else {}))
        assert _both([r], a, P) == (want, want), at
    bad = A.root("p", [P["abebe"]], dict(lim, until="soon"), anchor=K["acme"])
    assert _both([bad], dict(act, at=D.AT), P) == ("NOT_AUTHORIZED",) * 2


def test_revoking_a_joint_grant_takes_the_same_quorum():
    P, K, lim = _w()
    r = A.root("t", sorted([P["abebe"], P["chen"], P["okafor"]]), lim, quorum=2, anchor=K["acme"])
    g = A.grant(r, P["agent"], "t", lim, K["abebe"], K["chen"])
    act = {"actor": P["agent"], "scope": "t", "amount": 1, "currency": "USD", "at": D.AT}
    assert _both([r, g, A.revoke(g, K["okafor"])], act, P) == ("AUTHORIZED",) * 2
    assert _both([r, g, A.revoke(g, K["okafor"], K["chen"])], act, P) == ("NOT_AUTHORIZED",) * 2


def test_every_three_owner_decision_state():
    w = D.decision_sweep()
    assert w["worlds"] == 243 and not w["problems"], w["problems"][:3]
    assert w["tally"]["AUTHORIZED"] and w["tally"]["CONFLICT"] and w["tally"]["NOT_AUTHORIZED"]
