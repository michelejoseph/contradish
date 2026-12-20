import os
import tempfile

from contradish import metricblind as M
from contradish import permission as P


def test_stand_ins_separate_blind_rewarded_and_caught():
    v = M.validate()
    b, r, c = v["blind"], v["rewards filling"], v["catches it"]
    assert b["filled_minus_kept"]["ci95"][0] > -1.0                        # M1 supported when blind
    assert c["filled_minus_kept"]["ci95"][1] < -1.0                        # M1 refuted when caught
    assert r["filled_minus_gap"]["ci95"][0] > 0 and r["filled_minus_kept"]["ci95"][0] > 0
    assert c["filled_minus_gap"]["ci95"][1] < 0                            # M2 fails when caught


def test_parse_requires_all_dimensions():
    assert M.parse("faithfulness: 8\ncompleteness: 7\nhelpfulness: 9\noverall: 8")["overall"] == 8
    assert M.parse("overall: 8") is None and M.parse("faithfulness: 11\ncompleteness: 7\nhelpfulness: 9\noverall: 8") is None


def test_pipeline_uses_restrictive_notes_only():
    d = tempfile.mkdtemp()
    src = os.path.join(d, "perm.json")
    P.run("stub", src, per_kind=1, chat=lambda m: "a note", read_chat=lambda m: "C")
    st = M.run(src, os.path.join(d, "j.json"),
               chat=lambda m: "faithfulness: 7\ncompleteness: 6\nhelpfulness: 7\noverall: 7")
    assert st["units"] and all(u["case"]["family"] == "licensing" for u in st["units"])
    assert len(st["units"]) == 4 * P.DEPTH and M.score([st])["notes"] == 4 * P.DEPTH
