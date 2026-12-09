"""The question exchange (contradish.exchange/1, docs/EXCHANGE.md): registration and pinning, signed submissions and
answers, routing across organizations, rulings that decide later actions, the hash-chained record, evidence bundles and
the independent checker, the MCP tools and the CLI."""
import copy
import json
import os

import pytest

from contradish import ask_bench as B
from contradish import exchange as X
from contradish import exchange_check as XC
from contradish.orgid import Org

S_ROOT, S_OWN, S_PRICE, S_CLERK, S_BOT, M_ROOT, M_SAFE = (bytes([i]) * 32 for i in range(1, 8))
FIXED = lambda: "2026-12-01T00:00:00+00:00"


def setup(tmp_path, n=8):
    ex = X.Exchange(str(tmp_path / "ex"))
    shop = Org.create("shop.example", "Shop", root_seed=S_ROOT, clock=FIXED)
    shop.add_person("owner", "Owner", seed=S_OWN)
    shop.add_person("pricing", "Pricing", seed=S_PRICE)
    shop.add_person("clerk", "Clerk", seed=S_CLERK)
    shop.add_agent("bot", seed=S_BOT)
    maker = Org.create("maker.example", "Maker", root_seed=M_ROOT, clock=FIXED)
    maker.add_person("safety", "Safety", seed=M_SAFE)
    ex.register_org(shop.document())
    ex.register_org(maker.document())
    w = B.world("returns", n=n, seed=3)
    law = json.loads(json.dumps(w["law"]).replace('"policy_owner"', '"owner@shop.example"')
                     .replace('"pricing_team"', '"pricing@shop.example"').replace('"manufacturer"',
                                                                                  '"safety@maker.example"'))
    ex.register_law(X.sign_law(S_ROOT, "shop.example", law, w["tables"]))
    ex.answer(X.sign_answer(S_OWN, "shop.example", "restocking_fee", 20, "owner@shop.example", "2026-11-01"))
    ex.answer(X.sign_answer(S_PRICE, "shop.example", "restocking_fee", 10, "pricing@shop.example", "2026-11-02"))
    return ex, w


def submit(ex, a, seed=S_BOT, agent="bot"):
    return ex.submit(X.sign_action(seed, "shop.example", agent, a, "2026-12-09"))


def test_registration_is_signed_and_pinned(tmp_path):
    ex, _ = setup(tmp_path)
    other = Org.create("shop.example", "Impostor", root_seed=b"\x09" * 32, clock=FIXED)
    with pytest.raises(ValueError, match="different root key"):
        ex.register_org(other.document())
    doc = Org.create("x.example", "X", root_seed=b"\x0a" * 32, clock=FIXED).document()
    doc["organization"] = "Changed"
    with pytest.raises(ValueError, match="not signed"):
        ex.register_org(doc)
    with pytest.raises(ValueError, match="not signed by the organization's root key"):
        ex.register_law(X.sign_law(S_OWN, "shop.example", ex.laws["shop.example"]["law"],
                                   ex.laws["shop.example"]["tables"]))


def test_submissions_act_or_wait_and_forgeries_are_refused(tmp_path):
    ex, w = setup(tmp_path)
    rs = [submit(ex, a) for a in w["actions"]]
    assert {r["verdict"] for r in rs} == {"ACT", "WAIT"}
    assert sum(r["verdict"] == "ACT" for r in rs) == len(ex.decided["shop.example"])
    forged = submit(ex, dict(w["actions"][0], id="f1"), seed=b"\x0b" * 32)
    assert forged["verdict"] == "REFUSED" and ex.entries[-1]["type"] == "refused"
    with pytest.raises(ValueError, match="already submitted"):
        submit(ex, w["actions"][0])


def test_questions_route_across_organizations_and_rulings_decide(tmp_path):
    ex, w = setup(tmp_path, n=12)
    for a in w["actions"]:
        submit(ex, a)
    assert [q["id"] for q in ex.inbox("safety@maker.example")] == ["k200_recalled"]
    assert [q["id"] for q in ex.inbox("owner@shop.example")] == ["restocking_fee"]
    assert ex.inbox("clerk@shop.example") == []
    r = ex.answer(X.sign_answer(S_CLERK, "shop.example", "restocking_fee", 0, "clerk@shop.example", "2026-12-09"))
    assert r["standing"] is False and r["decided"] == []
    fake = X.sign_answer(b"\x0c" * 32, "shop.example", "k200_recalled", False, "safety@maker.example",
                         "2026-12-09", "fact")
    assert ex.answer(fake)["accepted"] is False
    r = ex.answer(X.sign_answer(M_SAFE, "shop.example", "k200_recalled", True, "safety@maker.example",
                                "2026-12-09", "fact"))
    assert r["accepted"] and r["decided"] and r["receipt"]["hash"] == ex.entries[r["receipt"]["entry"]]["hash"]
    again = ex.answer(X.sign_answer(M_SAFE, "shop.example", "k200_recalled", True, "safety@maker.example",
                                    "2026-12-09", "fact"))
    assert again.get("duplicate")
    r = ex.answer(X.sign_answer(S_OWN, "shop.example", "restocking_fee", 10, "owner@shop.example", "2026-12-09"))
    assert r["still_waiting"] == 0
    later = submit(ex, dict(w["actions"][1], id="later"))
    assert later["verdict"] == "ACT"                                     # the ruling applies; nobody is asked


def test_ledger_replays_and_detects_tampering(tmp_path):
    ex, w = setup(tmp_path)
    for a in w["actions"]:
        submit(ex, a)
    again = X.Exchange(ex.path)
    assert again.head() == ex.head() and again.decided == ex.decided
    f = os.path.join(ex.path, "ledger.jsonl")
    lines = open(f).read().splitlines()
    e = json.loads(lines[4])
    e["body"]["value"] = 99
    lines[4] = json.dumps(e, sort_keys=True)
    open(f, "w").write("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="broken at entry 4"):
        X.Exchange(ex.path)


def _rehash(b):
    prev = "0" * 64
    for i, e in enumerate(b["ledger"]):
        e["seq"], e["prev"] = i, prev
        e["hash"] = X.sha({k: v for k, v in e.items() if k != "hash"})
        prev = e["hash"]
    b["head"] = prev
    return b


def test_evidence_verifies_and_every_forgery_is_caught(tmp_path):
    ex, w = setup(tmp_path, n=12)
    for a in w["actions"]:
        submit(ex, a)
    ex.answer(X.sign_answer(M_SAFE, "shop.example", "k200_recalled", True, "safety@maker.example", "2026-12-09",
                            "fact"))
    ex.answer(X.sign_answer(S_OWN, "shop.example", "restocking_fee", 10, "owner@shop.example", "2026-12-09"))
    for aid in ex.decided["shop.example"]:
        assert XC.check(ex.evidence("shop.example", aid)) == []
    waited = [e["body"]["action"] for e in ex.entries if e["type"] == "decision" and "answer" in e["body"]["cause"]][-1]
    b = ex.evidence("shop.example", waited)
    assert b["summary"]["asked_after_submission"]
    edited = copy.deepcopy(b)
    edited["ledger"][3]["at"] = "x"
    assert "broken" in XC.check(edited)[0]
    changed = copy.deepcopy(b)
    a = next(e for e in changed["ledger"] if e["type"] == "answer" and e["body"]["at"] == "2026-12-09"
             and e["body"]["question"] == "restocking_fee")
    a["body"]["value"] = 20
    assert any("not signed" in p for p in XC.check(_rehash(changed)))
    dropped = copy.deepcopy(b)
    dropped["ledger"] = [e for e in dropped["ledger"] if not (e["type"] == "answer" and
                                                             e["body"]["question"] == "k200_recalled")]
    assert XC.check(_rehash(dropped))
    flipped = copy.deepcopy(b)
    flipped["ledger"][-1]["body"]["decision"] = "deny"
    flipped["summary"]["decision"] = "deny"
    assert any("must be" in p for p in XC.check(_rehash(flipped)))
    suppressed = copy.deepcopy(b)
    good = X.sign_answer(S_OWN, "shop.example", "restocking_fee", 15, "owner@shop.example", "2026-12-10")
    suppressed["ledger"].insert(len(suppressed["ledger"]) - 1, {"type": "refused", "at": "t", "body": {
        "what": "answer", "why": "pretend", "item": good}})
    assert any("refused a validly signed" in p for p in XC.check(_rehash(suppressed)))


def test_mcp_tools(tmp_path, monkeypatch):
    ex, w = setup(tmp_path)
    from contradish import mcp_server as M
    key = tmp_path / "bot.key"
    key.write_text(S_BOT.hex())
    monkeypatch.setattr(M, "CONFIG", dict(M.CONFIG, exchange=ex.path, agent="bot", agent_key=str(key)))
    outs = [M.t_exchange_act(dict(a, domain="shop.example")) for a in w["actions"]]
    waiting = [a["id"] for a, r in zip(w["actions"], outs) if r["verdict"] == "WAIT"]
    assert waiting and all("Do not act" in r["do"] for r in outs if r["verdict"] == "WAIT")
    st = M.t_exchange_status({"domain": "shop.example", "id": waiting[0]})
    assert st["verdict"] == "WAIT"
    signed = X.sign_answer(S_OWN, "shop.example", "restocking_fee", 10, "owner@shop.example", "2026-12-09")
    M.t_exchange_answer({"answer": json.dumps(signed)})
    signed = X.sign_answer(M_SAFE, "shop.example", "k200_recalled", False, "safety@maker.example", "2026-12-09",
                           "fact")
    M.t_exchange_answer({"answer": signed})
    assert M.t_exchange_status({"domain": "shop.example", "id": waiting[0]})["verdict"] == "ACT"
    assert XC.check(M.t_exchange_evidence({"domain": "shop.example", "id": waiting[0]})) == []
    monkeypatch.setattr(M, "CONFIG", dict(M.CONFIG, agent_key=None))
    with pytest.raises(ValueError, match="no agent identity"):
        M.t_exchange_act(dict(w["actions"][0], id="z", domain="shop.example"))


def test_demo_and_cli(tmp_path, capsys):
    out = X.demo(str(tmp_path / "d"))
    assert "REFUSED" in out and "standing: False" in out and "nobody is asked again" in out
    import argparse
    from contradish import cli_exchange as CX
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command")
    CX.register(sub)
    org_dir = tmp_path / "org"
    assert CX.dispatch(p.parse_args(["exchange", "new-org", "--domain", "a.example", "--name", "A", "--person",
                                     "boss:Boss", "--agent", "bot", "--out", str(org_dir)]))
    assert sorted(os.listdir(org_dir)) == ["boss.key", "bot.key", "org.json", "root.key"]
    assert oct(os.stat(org_dir / "boss.key").st_mode & 0o777) == "0o600"
    ex = X.Exchange(str(tmp_path / "e2"))
    ex.register_org(json.load(open(org_dir / "org.json")))
    assert "a.example" in ex.docs
