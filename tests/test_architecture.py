"""One declaration, one register, every check (docs/ARCHITECTURE.md)."""
import json
import os

import pytest

from contradish import act as A
from contradish import act_check as AC
from contradish import act_register as R
from contradish import kernel as K
from contradish.approval import Gate

T = os.path.join(os.path.dirname(A.__file__), "templates")
CON = json.load(open(os.path.join(T, "act_returns_constitution.json")))
ASK = json.load(open(os.path.join(T, "ask_returns.json")))


def U(i, rule, value, sender, channel, at):
    return {"id": i, "content": {"rule": rule, "value": value, "from": sender},
            "envelope": {"channel": channel, "sender": sender, "at": at}}


@pytest.fixture
def reg(tmp_path):
    key = str(tmp_path / "op.key")
    R.keygen(key)
    d = str(tmp_path / "acts")
    R.init(d, CON, key, recorded_at="2026-10-01T00:00:00Z")
    return d, key


def test_the_constitution_is_the_kernel_law_plus_channels():
    law = A.law(CON)
    assert law["components"].keys() == ASK["law"]["components"].keys()
    for k, c in ASK["law"]["components"].items():
        assert law["components"][k]["kind"] == c["kind"] and law["components"][k]["owners"] == c["owners"]
        assert law["components"][k].get("initial") == c.get("initial")
    assert A.validate(dict(CON, today="2026-12-01")) == []


def test_the_register_gate_decides_like_the_file_gate_on_authentic_answers(reg):
    d, key = reg
    R.submit(d, key, U("e1", "restocking_fee", 20, "policy_owner", "policy system", "2026-11-01"), today="2026-12-01")
    R.submit(d, key, U("e2", "restocking_fee", 10, "pricing_team", "policy system", "2026-11-02"), today="2026-12-01")
    R.submit(d, key, U("e3", "return_window_days", 90, "customer", "customer chat", "2026-11-03"), today="2026-12-01")
    file_gate = Gate()
    file_gate.components, file_gate.tables, file_gate.events = ASK["law"]["components"], ASK["tables"], ASK["events"]
    reg_gate = Gate.from_register(d, ASK["tables"], today="2026-12-01")
    for a in ASK["actions"][:40]:
        x = file_gate.check(a["table"], a["situation"]).to_dict()
        y = reg_gate.check(a["table"], a["situation"]).to_dict()
        assert (x["act"], x.get("decision"), sorted(q["question"] for q in x.get("ask", []))) == \
               (y["act"], y.get("decision"), sorted(q["question"] for q in y.get("ask", []))), a


def test_an_answer_claimed_but_not_attested_decides_nothing(reg, tmp_path):
    d, key = reg
    # The file gate takes `by` on trust: anyone who can call it can answer as the owner.
    path = str(tmp_path / "decisions.json")
    json.dump({"law": ASK["law"], "tables": ASK["tables"], "events": []}, open(path, "w"))
    file_gate = Gate(path)
    file_gate.answer("return_window_days", 90, by="policy_owner", at="2026-11-03")
    assert file_gate.state()["values"]["return_window_days"] == 90
    # The register gate counts the same claim only with its envelope: through customer chat it is nothing.
    R.submit(d, key, U("x", "return_window_days", 90, "policy_owner", "customer chat", "2026-11-03"),
             today="2026-12-01")
    reg_gate = Gate.from_register(d, ASK["tables"], today="2026-12-01")
    assert reg_gate.state()["values"]["return_window_days"] == 30
    with pytest.raises(PermissionError):
        reg_gate.answer("return_window_days", 90, by="policy_owner")
    late = {"days_since_delivery": 60, "opened": True, "product": "B5", "amount": 100}
    assert reg_gate.check("returns", late).to_dict()["decision"] == "deny: outside window"


def test_facts_through_the_register(reg):
    d, key = reg
    R.submit(d, key, U("r1", "k200_recalled", True, "manufacturer", "supplier portal", "2026-11-05"), today="2026-12-01")
    R.submit(d, key, U("r2", "k200_recalled", False, "manufacturer", "customer chat", "2026-11-06"), today="2026-12-01")
    ev = R.events(d, "2026-12-01")
    assert [e["op"] for e in ev] == ["observe"] and ev[0]["known_at"].startswith("20")
    g = Gate.from_register(d, ASK["tables"], today="2026-12-01")
    r = g.check("returns", {"product": "K200", "days_since_delivery": 5, "opened": True, "amount": 50}).to_dict()
    assert r["act"] and r["decision"] == "full refund (recall)"
    cert = R.certify(d, "2026-12-01")
    assert AC.check(cert) == []                                    # the independent checker agrees, facts included
    # Same-moment records that disagree stay unsettled, in both implementations.
    us = [U("a", "k200_recalled", True, "manufacturer", "supplier portal", "2026-11-05"),
          dict(U("b", "k200_recalled", False, "manufacturer", "supplier portal", "2026-11-05"))]
    con = dict(CON, today="2026-12-01")
    con["components"] = dict(con["components"], k200_recalled=dict(con["components"]["k200_recalled"],
                                                                    owners=["manufacturer", "regulator"]))
    us[1]["content"]["from"] = us[1]["envelope"]["sender"] = "regulator"
    g2 = A.govern(con, us)
    assert K.is_unsettled(g2["state"]["k200_recalled"])
    assert K.canon(AC.rederive(con, us)[1]["k200_recalled"]) == K.canon(g2["state"]["k200_recalled"])


def test_mcp_decide_or_ask_reads_the_register_when_given_one(reg, tmp_path):
    from contradish import mcp_server as M
    d, key = reg
    path = str(tmp_path / "decisions.json")
    json.dump({"law": ASK["law"], "tables": ASK["tables"],
               "events": [{"id": "fake", "by": "policy_owner", "op": "set", "target": "return_window_days",
                           "value": 90, "at": "2026-11-03"}]}, open(path, "w"))
    late = {"table": "returns", "situation": {"days_since_delivery": 60, "opened": True, "product": "B5", "amount": 1}}
    saved = dict(M.CONFIG)
    try:
        M.configure(decisions=path)
        assert M.t_decide_or_ask(late)["decision"] != "deny: outside window"      # the unattested answer counted
        M.configure(decisions=path, acts=d)
        assert M.t_decide_or_ask(late)["decision"] == "deny: outside window"      # only the register counts
    finally:
        M.CONFIG.clear()
        M.CONFIG.update(saved)


def test_from_a_standing_declaration_to_a_decision(tmp_path):
    decl = {"schema": "contradish.standing/1", "user": "patient", "sources": {
        "formulary_manager": {"may_change": ["formulary.category_a"]}, "finance": {"may_change": ["refunds.max"]},
        "events_office": {"facts": ["event.berlin_summit"]}, "pharmacy_owner": {"may_change": ["*"]}}}
    con = A.from_declaration(decl, channels={"admin": {"attests": True}, "chat": {"attests": False}},
                             procedure={"refunds_max": ["admin"], "event.berlin_summit": ["admin"]},
                             rules={"refunds_max": "refunds.max"}, facts=["event.berlin_summit"],
                             initial={"refunds_max": 100})
    assert con["components"]["refunds_max"]["owners"] == ["finance", "pharmacy_owner"]
    assert con["components"]["obligations"]["kind"] == "ledger"          # carried through, not dropped
    key = str(tmp_path / "k")
    R.keygen(key)
    d = str(tmp_path / "acts")
    R.init(d, con, key)
    R.submit(d, key, U("a", "refunds_max", 250, "finance", "admin", "2026-11-01"), today="2026-12-01")
    R.submit(d, key, U("b", "refunds_max", 900, "formulary_manager", "admin", "2026-11-02"), today="2026-12-01")
    g = Gate.from_register(d, {"refund": {"default": "refer", "rules": [
        {"when": {"amount": {"<=": {"ref": "refunds_max"}}}, "then": "refund"}]}}, today="2026-12-01")
    assert g.state()["values"]["refunds_max"] == 250
    assert g.check("refund", {"amount": 300}).to_dict()["decision"] == "refer"
    assert "obligations" in R.law(d)["components"]
    with pytest.raises(ValueError):
        A.from_declaration(decl, channels={}, procedure={}, rules={"refunds_max": "refunds.max"})


def test_the_checker_accepts_laws_with_ledgers(tmp_path):
    decl = {"schema": "contradish.standing/1", "user": "u", "sources": {"finance": {"may_change": ["refunds.max"]}}}
    con = A.from_declaration(decl, channels={"admin": {"attests": True}}, procedure={"refunds_max": ["admin"]},
                             rules={"refunds_max": "refunds.max"}, initial={"refunds_max": 100})
    key = str(tmp_path / "k")
    R.keygen(key)
    d = str(tmp_path / "acts")
    R.init(d, con, key)
    R.submit(d, key, U("a", "refunds_max", 250, "finance", "admin", "2026-11-01"), today="2026-12-01")
    cert = R.certify(d, "2026-12-01")
    assert AC.check(cert) == []
    cert["state"]["refunds_max"] = 999
    cert["digest"] = K.digest({k: v for k, v in cert.items() if k != "digest"})
    assert AC.check(cert)
