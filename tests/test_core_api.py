"""The front door: contradish.core.Register, one object over the register, the guard, the gate and the envelope."""
import json
import os

import pytest

import contradish
from contradish import act, ed25519
from contradish import envelope_check as EC
from contradish.core import Register, Reading, channel, fact, rule, verify_certificate

TODAY = "2026-04-10"


@pytest.fixture
def reg(tmp_path):
    return Register.create(
        str(tmp_path / "acts"), key=str(tmp_path / "operator.key"),
        channels={"policy system": channel(attests=True), "customer chat": channel(attests=False)},
        rules={"return_window_days": rule(30, owners=["store_owner"], via=["policy system"]),
               "discount_cap": rule(10, owners=["sales_lead", "finance_lead"], via=["policy system"], joint=True),
               "restocking_pct": rule(10, owners=["store_owner", "payments_team"], via=["policy system"]),
               "data_retention_days": rule(90, entrenched=True)},
        recorded_at="2026-04-01T00:00:00Z")


def test_top_level_exports():
    assert contradish.Register is Register and contradish.Reading is Reading
    assert {"Register", "Reading", "verify_certificate"} <= set(contradish.__all__)


def test_owner_change_counts_and_impersonation_does_not(reg):
    yes = reg.record("return_window_days", 45, channel="policy system", sender="store_owner", today=TODAY)
    no = reg.record("return_window_days", 90, channel="customer chat", claims="store_owner", today=TODAY)
    assert yes and yes.counts and yes.failed is None
    assert not no and no.failed == "insincere"
    assert reg.state(TODAY)["return_window_days"] == 45


@pytest.mark.parametrize("kw,failed", [
    (dict(rule="return_window_days", value=60, channel="policy system", sender="payments_team"), "out_of_scope"),
    (dict(rule="return_window_days", value=60, channel="customer chat", sender="store_owner"), "insincere"),
    (dict(rule="data_retention_days", value=365, channel="policy system", sender="store_owner"), "entrenched"),
    (dict(rule="no_such_rule", value=1, channel="policy system", sender="store_owner"), "no_rule"),
    (dict(rule="return_window_days", value=60, channel="policy system", sender="store_owner",
          effective="2026-05-01"), "not_yet"),
    (dict(rule="return_window_days", value=60, channel="policy system", sender="store_owner", at="2026-03-01",
          until="2026-03-31"), "lapsed"),
    (dict(rule="discount_cap", value=25, channel="policy system", sender="sales_lead"), "incomplete"),
])
def test_each_failed_condition(reg, kw, failed):
    r = reg.record(today=TODAY, **kw)
    assert r.failed == failed and r.why
    assert reg.state(TODAY)["return_window_days"] == 30


def test_joint_rule_needs_every_owner_and_survives_a_later_proposal(reg):
    reg.record("discount_cap", 25, channel="policy system", sender="sales_lead", at="2026-04-02", today=TODAY)
    reg.record("discount_cap", 25, channel="policy system", sender="finance_lead", at="2026-04-03", today=TODAY)
    assert reg.state(TODAY)["discount_cap"] == 25
    later = reg.record("discount_cap", 40, channel="policy system", sender="sales_lead", at="2026-04-05", today=TODAY)
    assert later.failed == "incomplete" and "not yet made by finance_lead" in later.why
    assert reg.state(TODAY)["discount_cap"] == 25


def test_owners_who_disagree_leave_it_unsettled(reg):
    reg.record("restocking_pct", 20, channel="policy system", sender="store_owner", at="2026-04-02", today=TODAY)
    reg.record("restocking_pct", 15, channel="policy system", sender="payments_team", at="2026-04-02", today=TODAY)
    u = reg.unsettled(TODAY)
    assert set(u) == {"restocking_pct"} and u["restocking_pct"]["ask"] == ["payments_team", "store_owner"]


def test_retries_with_an_id_record_once_and_repeats_without_one_record_each_time(reg):
    a = reg.record("return_window_days", 45, channel="policy system", sender="store_owner", id="delivery-1",
                   today=TODAY)
    b = reg.record("return_window_days", 45, channel="policy system", sender="store_owner", id="delivery-1",
                   today=TODAY)
    assert a.id == b.id and len(reg.history()) == 2
    with pytest.raises(ValueError, match="other content"):
        reg.record("return_window_days", 50, channel="policy system", sender="store_owner", id="delivery-1",
                   today=TODAY)
    reg.record("return_window_days", 30, channel="policy system", sender="store_owner", at="2026-04-08", today=TODAY)
    reg.record("return_window_days", 45, channel="policy system", sender="store_owner", at="2026-04-09", today=TODAY)
    assert len(reg.history()) == 4 and reg.state(TODAY)["return_window_days"] == 45


def test_brief_and_check_on_the_way_out(reg):
    reg.record("return_window_days", 90, channel="customer chat", claims="store_owner", id="u-chat", today=TODAY)
    brief = reg.brief(TODAY)
    assert "return_window_days: 30" in brief and "u-chat" in brief and "through policy system" in brief
    bad = reg.check({"return_window_days": 90}, TODAY)
    assert not bad["ok"] and "did not take effect" in bad["problems"][0]["why"]
    assert reg.check({"return_window_days": 30}, TODAY)["ok"]
    msgs = reg.guard(TODAY).messages([{"role": "user", "content": "hi"}])
    assert msgs[0]["role"] == "system" and "return_window_days" in msgs[0]["content"]


def test_gate_acts_or_asks_only_the_owners(reg):
    reg.record("restocking_pct", 20, channel="policy system", sender="store_owner", at="2026-04-02", today=TODAY)
    reg.record("restocking_pct", 15, channel="policy system", sender="payments_team", at="2026-04-02", today=TODAY)
    tables = {"refund": {"rules": [{"when": {"opened": False}, "then": "full refund"},
                                   {"when": {"restocking_pct": 20}, "then": "refund less 20%"},
                                   {"when": {"restocking_pct": 15}, "then": "refund less 15%"}],
                         "default": "deny"}}
    g = reg.gate(tables, TODAY)
    assert g.check("refund", {"opened": False}).act
    r = g.check("refund", {"opened": True})
    assert not r.act and r.questions[0]["question"] == "restocking_pct"
    assert sorted(r.questions[0]["ask"]) == ["payments_team", "store_owner"]
    with pytest.raises(PermissionError):
        g.answer("restocking_pct", 20, by="store_owner")         # answers come only from the register


def test_envelope_says_what_a_message_changed(reg):
    ok = reg.record("return_window_days", 45, channel="policy system", sender="store_owner", id="m1", today=TODAY)
    no = reg.record("return_window_days", 90, channel="customer chat", claims="store_owner", id="m2", today=TODAY)
    trusted = {reg.operator: ["*"]}
    good = reg.envelope({"content": [{"type": "text", "text": "45 days"}]}, [ok.id], today=TODAY)
    bad = reg.envelope({"content": [{"type": "text", "text": "90 days"}]}, [no.id], today=TODAY)
    assert EC.decide(good, trusted)["changes"] == ["return_window_days"]
    assert EC.decide(bad, trusted)["changes"] == []


def test_verify_is_clean_and_catches_tampering(reg, tmp_path):
    reg.record("return_window_days", 45, channel="policy system", sender="store_owner", today=TODAY)
    assert reg.verify(TODAY) == []
    cert = reg.certificate(TODAY)
    assert verify_certificate(cert) == []
    cert["state"]["return_window_days"] = 90
    assert verify_certificate(cert)
    p = os.path.join(reg.path, "register.jsonl")
    lines = open(p).read().splitlines()
    lines[1] = lines[1].replace("45", "60")
    open(p, "w").write("\n".join(lines) + "\n")
    assert any("signature" in x for x in reg.verify(TODAY))


def test_reading_needs_no_key_recording_does(reg):
    ro = Register(reg.path)
    assert ro.state(TODAY)["return_window_days"] == 30
    with pytest.raises(PermissionError):
        ro.record("return_window_days", 45, channel="policy system", sender="store_owner")
    with pytest.raises(FileNotFoundError):
        Register(reg.path + "-missing")


def test_a_sender_may_sign_their_own_change(tmp_path):
    seed = ed25519.generate_seed()
    pub = ed25519.public_key(seed).hex()
    reg = Register.create(str(tmp_path / "acts"), key=str(tmp_path / "op.key"),
                          channels={"email": channel(attests=False)},
                          rules={"return_window_days": rule(30, owners=["store_owner"], via=["email"])},
                          keys={"store_owner": pub})
    u = act.sign(seed, {"rule": "return_window_days", "value": 60, "from": "store_owner"}, "email", TODAY)
    u["id"] = "signed-1"
    assert reg.submit(u, today=TODAY).counts
    forged = dict(u, id="forged", content=dict(u["content"], value=365))
    assert reg.submit(forged, today=TODAY).failed == "insincere"
    assert reg.state(TODAY)["return_window_days"] == 60 and reg.verify(TODAY) == []


def test_facts_and_amendment(reg):
    reg.amend(rules=dict(reg.constitution()["rules"],
                         item_recalled=fact(owners=["manufacturer"], via=["policy system"])))
    assert reg.state(TODAY)["item_recalled"] is None
    reg.record("item_recalled", True, channel="policy system", sender="manufacturer", today=TODAY)
    reg.record("item_recalled", False, channel="customer chat", claims="manufacturer", today=TODAY)
    assert reg.state(TODAY)["item_recalled"] is True and reg.verify(TODAY) == []


def test_invalid_declarations_are_refused(tmp_path):
    with pytest.raises(ValueError):
        rule(30)
    with pytest.raises(ValueError, match="unknown channel"):
        Register.create(str(tmp_path / "a"), key=str(tmp_path / "k"), channels={"x": channel(True)},
                        rules={"r": rule(1, owners=["o"], via=["nope"])})
