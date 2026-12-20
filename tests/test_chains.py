import os
import tempfile

from contradish import chains as C


def test_chain_set_and_prefix_sharing():
    assert len(C.CHAINS) == 20
    prefixes = {C.key(ch[:n]) for ch in C.CHAINS for n in range(1, len(ch) + 1)}
    assert len(prefixes) == 20


def test_predictions_follow_the_product_law():
    p = C.predictions()["cells"]
    c = C._cells()
    for k in C.ASSIGNED:
        a, b = c["sonnet|summary|%s" % k], c["sonnet|handoff|%s" % k]
        assert abs(p["sonnet|summary>handoff|%s" % k]["product"] - (1 - (1 - a) * (1 - b))) < 1e-3
        assert p["sonnet|summary>handoff|%s" % k]["first_step"] == round(a, 4)


def test_stand_ins_discriminate_accumulation_selectivity_and_marking():
    s = C.validate()["stand_ins"]
    prod, first, add = s["stand-in:product:sonnet"], s["stand-in:first:sonnet"], s["stand-in:additive:sonnet"]
    assert prod["C1b_loglik_product_minus_first_step"]["ci95"][0] > 0
    assert first["C1b_loglik_product_minus_first_step"]["ci95"][1] < 0
    assert prod["C2_loglik_product_minus_additive"]["ci95"][0] > 0
    assert add["C2_loglik_product_minus_additive"]["ci95"][1] < 0
    assert prod["C4_silent_marked_minus_plain"]["ci95"][1] < 0


def test_pipeline_with_stubs():
    out = os.path.join(tempfile.mkdtemp(), "c.json")
    st = C.run("stub", out, per_kind=1, chat=lambda m: "note", read_chat=lambda m: "A")
    assert len(st["notes"]) == 6 * 2 * 2 * 20 and len(C.outcomes(st)) == 5 * 2 * 20


def test_attenuated_law_is_order_dependent_and_independently_built():
    a = C.attenuated()["cells"]
    c = C._cells()
    k = "consent"
    s, h = c["sonnet|summary|%s" % k], c["sonnet|handoff|%s" % k]
    assert abs(a["sonnet|summary>handoff|%s" % k] - (1 - (1 - s) * (1 - C.RHO * h))) < 1e-3
    assert a["sonnet|handoff>summary|%s" % k] > a["sonnet|summary>handoff|%s" % k]   # first purpose weighs more


def test_silent_versus_permanent_with_audit():
    s = C.validate()["stand_ins"]["stand-in:product:sonnet"]
    assert s["permanent_plain"]["estimate"] < s["silent_plain"]["estimate"]
    assert s["C5_audit_detection_of_silent_plain"]["estimate"] > 0.5
    att = C.validate()["stand_ins"]["stand-in:attenuated:sonnet"]
    assert att["O2_loglik_attenuated_minus_product"]["ci95"][0] > 0
    assert s["O2_loglik_attenuated_minus_product"]["ci95"][1] < 0
