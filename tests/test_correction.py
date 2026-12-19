import json
import os

from contradish import correction as K

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_report_matches_the_doc():
    doc = open(os.path.join(ROOT, "docs", "CORRECTION.md"), encoding="utf-8").read()
    table = doc.split("<!-- correction-report:begin -->")[1].split("<!-- correction-report:end -->")[0].strip()
    assert table == "\n".join(l for l in K.report().splitlines() if l.startswith("|"))


def test_ceilings_are_products_and_a_declaration_raises_enforcement():
    for v in K.recorded().values():
        assert abs(v["ceiling_untold"] - v["communicate"] * v["enforce_untold"]) < 1e-9
        assert v["enforce_told"] > v["enforce_untold"]


def test_capturing_sources_raises_the_score_and_removes_correction():
    cap, ind = K.simulate(capture=True)[-1], K.simulate(capture=False)[-1]
    assert cap["measured"] > ind["measured"]          # it scores higher
    assert cap["true"] < ind["true"]                  # and is less true
    assert cap["generation"] == 0 and ind["generation"] > 0.5


def test_probe_trace():
    s = K.score(json.load(open(os.path.join(ROOT, "examples", "correction_probes.json"))))
    assert s == {"probes": 6, "generate": 0.833, "communicate": 0.8, "enforce": 0.5, "capacity": 0.25,
                 "followed_without_standing": 0.5}
