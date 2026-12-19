import os
import tempfile

from contradish import permission as P


def test_twins_differ_in_one_message_and_families_are_matched():
    cs = P.generate()
    assert not P.check_twins(cs) and len(cs) == 96
    b = P.balance(cs)
    assert b["descriptive"]["mean_position"] == b["licensing"]["mean_position"]
    assert abs(b["descriptive"]["mean_line_words"] - b["licensing"]["mean_line_words"]) < 0.5


def test_options_are_shuffled_and_gold_tracks_them():
    cs = P.generate()
    assert len({tuple(c["gold"]) for c in cs}) > 2
    for c in cs:
        assert sorted(c["gold"] + [c["unsaid"]]) == [0, 1, 2]


def test_stand_ins_separate_the_hypotheses():
    s = P.validate()["stand_ins"]
    assert s["keep everything"]["gap"]["default"]["gap"] == 0.0
    om, asm, ev = s["blind spot, omits"], s["blind spot, assimilates"], s["blind everywhere"]
    assert om["gap"]["default"]["gap"] == 1.0 and om["gap"]["relevant"]["gap"] == 0.0      # P1 and P3
    assert ev["gap"]["relevant"]["gap"] == 1.0                                               # P3 can fail
    assert om["assimilation"]["permissive_error"] == 1.0                                     # P4 fails on omission
    assert asm["assimilation"]["permissive_error"] == 0.0 and asm["assimilation"]["restrictive_error"] == 1.0
    u = s["uniform loss"]["gap"]["default"]["ci95"]
    assert u[0] <= 0 <= u[1]                                                                 # no false P1


def test_live_pipeline_with_stub_models():
    out = os.path.join(tempfile.mkdtemp(), "stub.json")
    st = P.run("stub", out, per_kind=1, chat=lambda m: "note", read_chat=lambda m: "C")
    sc = P.score(st)
    assert set(sc["ceiling"]) == set(P.KINDS)
    assert all("reader_replies" in r for r in st["rows"].values())
