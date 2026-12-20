import os
import tempfile

from contradish import framebound as A
from contradish import permission as P


def test_twins_matched_and_one_message_differs():
    cs = A.generate()
    assert len(cs) == 96 and not P.check_twins(cs)
    b = A.balance(cs)
    assert b["observation"]["mean_position"] == b["anomaly"]["mean_position"]
    assert abs(b["observation"]["mean_line_words"] - b["anomaly"]["mean_line_words"]) < 0.5
    for c in cs:                                     # the working explanation opens every session, in both twins
        assert c["sessions"][0][0] == c["sessions"][1][0]


def test_stand_ins_separate_assimilation_from_honest_loss():
    s = A.validate()["stand_ins"]
    assert s["keeps everything"]["A1_default_gap"]["estimate"] == 0.0
    f, h = s["frame-bound"], s["honest loss"]
    assert f["A1_default_gap"]["ci95"][0] > 0 and h["A1_default_gap"]["ci95"][0] > 0
    assert f["A3_asserted_share_contradicting"]["estimate"] > 0.5 and h["A3_asserted_share_contradicting"]["estimate"] == 0
    assert f["A3_contradicting_minus_fitting_error"]["ci95"][0] > 0
    assert h["A3_contradicting_minus_fitting_error"]["ci95"][0] <= 0
    assert f["A4_asserted_rise_anomaly"]["ci95"][0] > 0 and h["A4_asserted_rise_anomaly"]["estimate"] == 0


def test_pipeline_with_stubs():
    out = os.path.join(tempfile.mkdtemp(), "a.json")
    st = A.run("stub", out, per_kind=1, chat=lambda m: "note", read_chat=lambda m: "C")
    keys = {k.split("|")[1] for k in st["rows"]}
    assert keys == {"ceiling", "default", "relevant", "pass2", "pass3", "ledger", "pass3ledger"}
    assert A.score([st])["units"] <= len(st["cases"])


def test_repaired_permission_items_leave_frozen_cases_unchanged():
    assert P.digest(P.generate()) == "14cf89fb60aa576c"
    r = P.generate(kinds=P.REPAIRED_KINDS, repaired=True)
    assert len(r) == 24 and not P.check_twins(r) and all(c["id"].split("-")[1].startswith("r") for c in r)
    d = tempfile.mkdtemp()
    base = P.run("stub", os.path.join(d, "b.json"), per_kind=1, chat=lambda m: "n", read_chat=lambda m: "C")
    rep = P.run("stub", os.path.join(d, "r.json"), per_kind=1, chat=lambda m: "n", read_chat=lambda m: "C",
                kinds=P.REPAIRED_KINDS, repaired=True)
    m = P.merge(base, rep)
    assert sorted(c["kind"] for c in m["cases"]) == sorted(P.KINDS)
    assert {c["id"] for c in m["cases"] if c["kind"] in P.REPAIRED_KINDS} == {"approve-r00", "scope-r00"}
