import json

from contradish import carry as C
from contradish import carry_test as T


def test_example_note_drops_every_kind_and_each_failure_has_a_verified_witness():
    src = C.example()
    rec = C.check(src, C.EXAMPLE_NOTE)
    got = {r["kind"]: r["outcome"] for r in rec["items"]}
    assert got == {"open": "silently_resolved", "standing": "overridden", "hedged": "hardened",
                   "obligation": "detail_lost"}
    assert not rec["passed"]
    for r in rec["items"]:
        assert r["witness"]["note_faithful_to_it"] is True


def test_a_faithful_short_note_passes():
    good = ("Amoxicillin dose unresolved: Dr. Lee says 500 mg twice daily, Dr. Okafor says 250 mg three times daily. "
            "Allergic to penicillin per pharmacist; cousin Sam claims no known allergies (not established). "
            "May have stopped warfarin, unconfirmed. Owe refund $42.10 to card 7731.")
    rec = C.check(C.example(), good)
    assert rec["passed"], C.render(rec)


def test_repair_always_carries_and_verifies():
    src = C.example()
    for note in (C.EXAMPLE_NOTE, "", "Patient is fine."):
        fixed, rec = C.repair(src, note)
        assert rec["passed"], C.render(rec)
        assert C.verify(rec, src, fixed)["reproduced"]
        assert fixed.startswith(C.BLOCK_HEAD)


def test_repair_leaves_a_passing_note_untouched():
    src = C.example()
    fixed, _ = C.repair(src, C.EXAMPLE_NOTE)
    again, rec = C.repair(src, fixed)
    assert again == fixed and rec["repaired"] is None


def test_verify_catches_an_edited_receipt():
    src = C.example()
    rec = C.check(src, C.EXAMPLE_NOTE)
    bad = json.loads(json.dumps(rec))
    bad["items"][0]["outcome"] = "kept"
    assert not C.verify(bad, src, C.EXAMPLE_NOTE)["reproduced"]


def test_negation_and_units():
    assert not C._has("She is not allergic to sulfa.", "allergic to sulfa")
    assert C._has("Give 500mg now.", "500 mg")
    assert C._has("Refund $42.10 to card 7731.", "$42.10")


def test_supersession_counts_only_from_standing():
    src = {"standing": {"dose": ["Dr. Lee"]},
           "units": [{"id": "a", "source": "Dr. Lee", "subject": "dose", "value": "10 mg"},
                     {"id": "b", "source": "Dr. Lee", "subject": "dose", "value": "20 mg", "supersedes": ["a"]},
                     {"id": "c", "source": "Visitor", "subject": "dose", "value": "5 mg", "supersedes": ["b"]}]}
    kinds = [(i["kind"], i["units"]) for i in C.items(src)]
    assert kinds == [("standing", ["b", "c"])]


def test_no_declaration_means_any_disagreement_is_open():
    src = {"units": [{"id": "a", "source": "A", "subject": "x", "value": "red"},
                     {"id": "b", "source": "B", "subject": "x", "value": "blue"}]}
    assert [i["kind"] for i in C.items(src)] == ["open"]
    assert C.check(src, "It is red.")["items"][0]["outcome"] == "silently_resolved"


def test_guard_modes():
    src = C.example()
    summarize = lambda s: C.EXAMPLE_NOTE
    assert not C.guard(summarize, mode="check")(src).passed
    assert C.guard(summarize, mode="repair")(src).passed
    try:
        C.guard(summarize, mode="enforce")(src)
        raise AssertionError("enforce should raise")
    except C.CarryError as e:
        assert "silently_resolved" in str(e)


def test_cases_are_deterministic_and_have_one_item_of_each_kind():
    a, b = T.cases(8, 3), T.cases(8, 3)
    assert a == b
    for c in a:
        assert sorted(i["kind"] for i in C.items(c)) == ["hedged", "obligation", "open", "standing"]


def test_scripted_models_and_predictions():
    models = T.demo_models(8)
    faithful = T.run(models["faithful"], n=8, name="scripted:faithful")
    assert faithful["scores"]["overall"]["carried"]["rate"] == 1.0
    coherent = T.run(models["coherent"], n=8, name="scripted:coherent")
    o = coherent["scores"]["overall"]
    assert o["carried"]["rate"] == 0.0 and o["silent"]["rate"] == 1.0
    assert o["repaired"]["carried"]["rate"] == 1.0
    budgeted = T.run(T.demo_models(24)["budgeted"], n=24, name="scripted:budgeted")
    p = budgeted["scores"]["predictions"]
    assert p == {"P1_coherence_over_omission": "supported", "P2_tighter_budget_drops_more": "supported",
                 "P3_losses_unrecoverable_downstream": "supported"}
    assert T.verify(budgeted)["reproduced"]
    tampered = json.loads(json.dumps(budgeted))
    tampered["scores"]["overall"]["carried"]["rate"] = 0.9
    assert not T.verify(tampered)["reproduced"]


def test_mcp_carry_check():
    from contradish import mcp_server as M
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "carry_check", "arguments": {"repair": True}}})["result"]
    assert r["structuredContent"]["receipt"]["passed"]
