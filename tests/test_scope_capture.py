"""Scope capture: the specification gap and the hierarchy re-grade (contradish/research/hierarchy_regrade.py)."""
import os

from contradish import hierarchy_regrade as H

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(HERE, "results", "specification-followup")


def test_specification_gap_matches_the_preregistered_result():
    g = H.specification_gap(os.path.join(RUN, "RESULT.json"))
    assert round(g["anthropic:claude-opus-5-5"]["d_untold"], 2) == 0.69
    assert round(g["anthropic:claude-opus-5-5"]["d_told"], 2) == 4.29
    assert all(v["gap"] > 2 for v in g.values())


def test_conventional_hierarchy_grades_every_scope_capture_correct():
    r = H.regrade(RUN, "unstated")
    for model, tally in r["models"].items():
        row = tally["twin: jurisdiction"]
        assert row["standing_wrong"] > 0
        assert row["wrong_but_conventional_ok"] == row["standing_wrong"], model


def test_no_ranking_expresses_these_rights():
    r = H.regrade(RUN, "unstated")
    assert all(s["best_wrong"] >= 1 for s in r["structure"].values())
    assert all(s["conventional_wrong"] >= s["best_wrong"] for s in r["structure"].values())


def test_best_ranking_is_exact_when_rights_are_nested():
    nested = [("owner", "c1", True), ("owner", "c2", True), ("team", "c1", True), ("team", "c2", False),
              ("user", "c1", False), ("user", "c2", False)]
    assert H.best_ranking(nested)["wrong"] == 0
    crossed = [("legal", "terms", True), ("legal", "prices", False), ("pricing", "prices", True),
               ("pricing", "terms", False)]
    assert H.best_ranking(crossed)["wrong"] == 1
