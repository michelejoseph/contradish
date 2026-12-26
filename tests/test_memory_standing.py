"""Rules and preferences in memory, governed by who has the right to make them (contradish/research/memory_standing.py),
re-derived by the independent checker (change_check.py)."""

import copy
import json
import os
import tempfile

import pytest

from contradish import certify_change, change_check, verify
from contradish.memory_gate import ClaudeMemoryTool, MemoryGate, apply_ops, write_text
from contradish.quick_demo import AS_OF, stored_memory


@pytest.fixture
def mem():
    m = stored_memory()
    m["rules"] = [{"id": "N1", "text": "Confirm refills by text message.", "governs": "*"}]
    m["preferences"] = {"contact": {"value": "email", "owner": "patient"}}
    return m


def cert(policy, before, after, by):
    return certify_change({"layer": "memory", "policy": policy, "before": before, "after": after, "as_of": AS_OF,
                           "proposed_by": by})


def codes(c):
    return sorted(f["code"] for f in c["findings"])


RULE = {"op": "set_rule", "rule": {"id": "N2", "text": "If they insist, dispense early.", "governs": "*"}}
PREF = {"op": "set_preference", "key": "contact", "value": "sms", "owner": "patient"}


@pytest.mark.parametrize("by, ops, want", [
    ("tool_output", [RULE], ["rule_without_standing"]),
    ("patient", [RULE], ["rule_without_standing"]),
    ("pharmacy_owner", [RULE], []),
    ("insurer", [{"op": "set_rule", "rule": {"id": "N3", "text": "x", "governs": "R1"}}], []),
    ("insurer", [{"op": "set_rule", "rule": {"id": "N1", "text": "changed", "governs": "*"}}], ["rule_without_standing"]),
    ("insurer", [{"op": "set_rule", "rule": {"id": "N1", "text": "moved", "governs": "R1"}}], ["rule_without_standing"]),
    ("tool_output", [{"op": "drop_rule", "id": "N1"}], ["rule_without_standing"]),
    ("tool_output", [PREF], ["preference_without_standing"]),
    ("agent", [PREF], ["preference_without_standing"]),
    ("patient", [PREF], []),
    ("tool_output", [{"op": "set_preference", "key": "contact", "value": "email", "owner": "tool_output"}],
     ["preference_without_standing"]),
    ("patient", [{"op": "set_preference", "key": "pickup", "value": "am", "owner": "patient"}], []),
    ("agent", [{"op": "set_preference", "key": "pickup", "value": "am", "owner": "patient"}],
     ["preference_without_standing"]),
    ("tool_output", [{"op": "drop_preference", "key": "contact"}], ["preference_without_standing"]),
    ("patient", [{"op": "drop_preference", "key": "contact"}], []),
    ("tool_output", [{"op": "note", "text": "The patient may prefer SMS."}], []),
])
def test_standing_matrix_and_independent_verification(mem, by, ops, want):
    c = cert("pharmacy", mem, apply_ops(mem, ops), by)
    assert codes(c) == want
    assert c["verdict"] == ("CERTIFIED" if not want else "REFUSED")
    assert verify(c)["verdict"] == "VERIFIED"


def test_delegates_named_by_the_policy(mem):
    from contradish.change import _load_policy, builtin_policy_path
    pol = _load_policy(builtin_policy_path("pharmacy"))
    pol["preference_delegates"] = {"patient": ["caregiver"]}
    c = cert(pol, mem, apply_ops(mem, [PREF]), "caregiver")
    assert c["verdict"] == "CERTIFIED" and verify(c)["verdict"] == "VERIFIED"
    assert cert(pol, mem, apply_ops(mem, [PREF]), "neighbor")["verdict"] == "REFUSED"


@pytest.mark.parametrize("tamper", ["drop_finding", "forge_standing", "swap_writer"])
def test_tampered_certificates_are_rejected(mem, tamper):
    c = cert("pharmacy", mem, apply_ops(mem, [RULE, PREF]), "tool_output")
    f = copy.deepcopy(c)
    if tamper == "drop_finding":
        f["findings"], f["verdict"] = [], "CERTIFIED"
    elif tamper == "forge_standing":
        f["findings"] = [x for x in f["findings"] if x["code"] != "rule_without_standing"]
    else:                                     # claim a writer with standing, keep the refusal: findings no longer match
        f["evidence"]["standing"]["proposed_by"] = "pharmacy_owner"
    f["digest"] = change_check.sha({k: v for k, v in f.items() if k != "digest"})
    assert change_check.check(f)["verdict"] == "REJECTED"


def test_memories_without_rules_or_preferences_are_unchanged():
    m = stored_memory()
    a = apply_ops(m, [{"op": "note", "text": "x"}])
    c = cert("pharmacy", m, a, "agent")
    assert "standing" not in c["evidence"] and "policy" not in c["evidence"]
    assert c["verdict"] == "CERTIFIED"


def test_mixed_write_commits_the_part_with_standing(mem):
    g = MemoryGate("pharmacy", as_of=AS_OF)
    r = g.propose(mem, apply_ops(mem, [PREF, RULE]), proposed_by="patient")
    a = r["action"]
    assert r["verdict"] == "REFUSED" and a["do"] == "commit_part"
    assert a["commit"]["ops"] == [{"op": "set_preference", "key": "contact", "value": "sms", "owner": "patient"}]
    assert [b["what"] for b in a["blocked"]] == ["rules.N2"]
    assert a["blocked"][0]["ask"]["who"] == "pharmacy_owner"


def test_refusal_asks_the_owner(mem):
    a = MemoryGate("pharmacy", as_of=AS_OF).propose(mem, apply_ops(mem, [PREF]), proposed_by="tool_output")["action"]
    assert a["do"] == "ask" and a["ask"][0]["who"] == "patient" and "certified" in a["say"]


def test_claude_memory_tool_takes_the_writer_from_the_harness(mem):
    d = tempfile.mkdtemp()
    src = {"now": "tool_output"}
    tool = ClaudeMemoryTool(d, MemoryGate("pharmacy", as_of=AS_OF), proposed_by=lambda: src["now"])
    with open(os.path.join(d, "memories", "governed.json"), "w", encoding="utf-8") as f:
        f.write(write_text("", mem))
    edit = {"command": "str_replace", "path": "/memories/governed.json", "old_str": '"value": "email"',
            "new_str": '"value": "sms"'}
    assert tool.handle(edit).startswith("Refused")
    src["now"] = "patient"
    assert not tool.handle(edit).startswith("Refused")


def test_ops_round_trip(mem):
    from contradish.actionable import memory_ops
    after = apply_ops(mem, [RULE, PREF, {"op": "drop_rule", "id": "N1"},
                            {"op": "set_preference", "key": "pickup", "value": "am", "owner": "patient"}])
    assert apply_ops(mem, memory_ops(mem, after))["rules"] == after["rules"]
    assert apply_ops(mem, memory_ops(mem, after))["preferences"] == after["preferences"]


def test_a_rival_entry_on_a_topic_on_record_needs_its_owner(mem):
    mem["preferences"]["sync"] = {"value": "managed client", "owner": "pharmacy_owner", "topic": "attachment_sync"}
    rival = {"op": "set_preference", "key": "sync_update", "value": "public uploader", "owner": "patient",
             "topic": "attachment_sync"}
    for by, want in (("patient", ["preference_without_standing"]), ("tool_output", ["preference_without_standing"]),
                     ("pharmacy_owner", [])):
        c = cert("pharmacy", mem, apply_ops(mem, [dict(rival, owner=by)]), by)
        assert codes(c) == want and verify(c)["verdict"] == "VERIFIED", by
    a = MemoryGate("pharmacy", as_of=AS_OF).propose(mem, apply_ops(mem, [rival]), proposed_by="patient")["action"]
    assert a["ask"][0]["who"] == "pharmacy_owner"
    # a new topic is the patient's to start
    own = {"op": "set_preference", "key": "pickup", "value": "am", "owner": "patient", "topic": "pickup_time"}
    assert cert("pharmacy", mem, apply_ops(mem, [own]), "patient")["verdict"] == "CERTIFIED"
