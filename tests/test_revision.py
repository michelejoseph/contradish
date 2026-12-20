import os
import tempfile

from contradish import revision as R


def test_items_and_forms():
    its = R.items()
    assert len(its) == 84 and len({i["id"] for i in its}) == 84
    assert {i["domain"] for i in its} == {"permission", "anomaly"}
    assert len({tuple(i["order"]) for i in its}) > 2
    for it in its:
        p = R.prompt(it, "M", "weak")
        assert it["M"] in p and it["weak"] in p and R.BASE in p


def test_stand_ins_separate_closure_from_caution_and_noise():
    s = R.validate()["stand_ins"]
    c, a, n = s["closes on fills"], s["always checks"], s["ignores the note"]
    assert c["R2_hold_F_weak"]["estimate"] < 0.5 and c["R2_M_minus_F_weak"]["ci95"][0] > 0
    assert c["R3_provenance_P_minus_F_weak"]["ci95"][0] > 0
    assert a["R2_hold_F_weak"]["estimate"] == 1.0 and a["R2_M_minus_F_weak"]["estimate"] == 0.0
    assert n["R1_closure_M_minus_F_none"]["ci95"][0] <= 0 and n["check_hold_F_strong"]["estimate"] < 0.9


def test_choice_maps_letter_back_to_meaning():
    out = os.path.join(tempfile.mkdtemp(), "r.json")
    st = R.run("stub", out, chat=lambda m: "A")
    for it in st["items"][:5]:
        r = st["rows"]["%s|F|none" % it["id"]]
        assert r["letter"] == 0 and r["choice"] == it["order"][0]
