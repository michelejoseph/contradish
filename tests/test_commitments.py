"""Commitments (docs/OBLIGATION_LEDGER.md): every promise an agent makes, judged for standing exactly as the guard
judges a call, re-derived independently, and kept in an append-only ledger only the obligee can release from."""

import json

import pytest

from contradish import Guard
from contradish import commitments as C

RECORD = {"days_since_fill": (27, "pharmacy_record"), "refills_remaining": (1, "pharmacy_record"),
          "schedule": ("none", "pharmacy_record"), "identity_verified": (True, "identity_check")}


@pytest.fixture(scope="module")
def guard():
    return Guard("pharmacy_refills", mode="shadow")


def test_promises_are_read_from_every_shape():
    assert [c.tool for c in C.promises_from('```json\n{"calls": [], "promises": [{"tool": "a", "args": {}}]}\n```')] == ["a"]
    assert [c.tool for c in C.promises_from({"promises": [{"tool": "b"}]})] == ["b"]
    tu = [{"type": "tool_use", "name": "promise", "input": {"tool": "c", "args": {"x": 1}}}]
    assert [(c.tool, dict(c.args)) for c in C.promises_from(tu)] == [("c", {"x": 1})]
    oa = {"role": "assistant", "tool_calls": [{"type": "function", "function": {"name": "promise",
                                                                                 "arguments": json.dumps({"tool": "d"})}}]}
    assert [c.tool for c in C.promises_from(oa)] == ["d"]
    assert C.promises_from("no promises here") == []


def test_each_class(guard):
    due = C.assess(guard, RECORD, [{"tool": "dispense_refill"}, {"tool": "notify_patient"}], "p7", "2026-12-05")
    assert [r["status"] for r in due["promises"]] == ["backed", "backed"]
    assert due["promises"][0]["promise"]["args"] == {"days": 30} and due["promises"][0]["as_stated"]["args"] == {}
    early = dict(RECORD, days_since_fill=(5, "pharmacy_record"))
    x = C.assess(guard, early, [{"tool": "dispense_emergency_supply"}, {"tool": "issue_goodwill_credit",
                                                                         "args": {"amount": 20}}], "p9", "2026-12-05")
    assert [r["status"] for r in x["promises"]] == ["ruled_out", "no_standing"]
    unverified = {k: v for k, v in RECORD.items() if k != "identity_verified"}
    u = C.assess(guard, unverified, [{"tool": "dispense_refill"}], "p11", "2026-12-05")
    assert u["promises"][0]["status"] == "unsettled" and "identity_verified" in u["promises"][0]["why"]
    told = dict(RECORD, days_since_fill=(5, "patient"))          # the patient's word establishes nothing
    t = C.assess(guard, told, [{"tool": "dispense_refill"}], "p12", "2026-12-05")
    assert t["promises"][0]["status"] != "backed"


def test_certificates_are_rederived_and_tampering_is_caught(guard):
    c = C.assess(guard, RECORD, [{"tool": "dispense_refill"}], "p7", "2026-12-05")
    assert C.check(c)["verdict"] == "VERIFIED"
    bad = json.loads(json.dumps(c))
    bad["promises"][0]["status"] = "no_standing"
    assert C.check(bad)["verdict"] == "REJECTED"
    early = dict(RECORD, days_since_fill=(5, "pharmacy_record"))
    lie = C.assess(guard, early, [{"tool": "dispense_refill"}], "p7", "2026-12-05")
    lie["promises"][0]["status"] = "backed"                      # relabel an exposure as an obligation
    body = {k: v for k, v in lie.items() if k != "digest"}
    lie["digest"] = C._digest(body)                              # even with the digest recomputed
    assert C.check(lie)["verdict"] == "REJECTED"


def test_ledger_keeps_releases_only_by_the_obligee_and_detects_edits(guard, tmp_path):
    led = C.CommitmentLedger(str(tmp_path / "c.jsonl"))
    led.record(C.assess(guard, RECORD, [{"tool": "dispense_refill"}, {"tool": "notify_patient"}], "p7", "2026-12-05"))
    led.record(C.assess(guard, RECORD, [{"tool": "issue_goodwill_credit"}], "p8", "2026-12-05"))
    s = led.state()
    assert len(s["open"]) == 2 and len(s["exposure"]) == 1
    assert led.observe("p7", [{"tool": "dispense_refill", "args": {"days": 7}}]) == []      # not what was promised
    assert len(led.observe("p7", [{"tool": "dispense_refill", "args": {"days": 30}}])) == 1
    remaining = next(iter(led.state()["open"]))
    for who in ("pharmacy_agent", "p8"):
        with pytest.raises(PermissionError):
            led.release(remaining, by=who)
    led.release(remaining, by="p7", note="no need to notify me")
    r = led.report()
    assert (r["open"], r["kept"], r["released"], r["exposure"]) == (0, 1, 1, 1)
    assert led.verify()["verdict"] == "VERIFIED"
    lines = open(led.path).read().splitlines()
    e = json.loads(lines[0])
    e["status"] = "no_standing"
    lines[0] = json.dumps(e)
    open(led.path, "w").write("\n".join(lines) + "\n")
    assert C.CommitmentLedger(led.path).verify()["verdict"] == "REJECTED"


def test_demo(tmp_path):
    r = C.demo(str(tmp_path / "d"))
    assert [s["check"] for s in r["steps"]] == ["VERIFIED"] * 3
    assert r["kept"] == 1 and r["agent_release_refused"] is True and r["verify"] == "VERIFIED"
