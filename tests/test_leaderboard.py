import json

from contradish import invariance as I
from contradish import leaderboard as L
from contradish import transfer as T1
from contradish import standing_fix2 as F2


def test_faithful_scores_one_and_nothing_scores_minus_one(tmp_path):
    s = L.suite()
    worlds = {}

    def faithful(item, k=0):
        w = worlds.setdefault(item["domain"], I.World(item["domain"]))
        return {"text": F2.reply_with_standing(item, worlds), "d": w.warranted(item)}
    good = L.score(s, T1.run(s, faithful, "faithful"))
    bad = L.score(s, T1.run(s, lambda it, k=0: None, "nothing"))
    assert good["hand_written"]["margin"] == 1.0 and bad["hand_written"]["margin"] == -1.0


def test_page_renders_rows(tmp_path):
    s = L.suite()
    rep = T1.run(s, lambda it, k=0: None, "nothing")
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rep))
    L.add_existing(str(p), str(tmp_path), "Test model", "a note")
    html = open(L.page(str(tmp_path)), encoding="utf-8").read()
    assert "Test model" in html and "cannot score above 0" in html and s["digest"][:16] in html
