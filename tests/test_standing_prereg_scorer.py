"""The pre-registered scoring rules, applied to scripted agents whose outcome is known in advance."""

import importlib.util
import os

from contradish import standing_sdt as S

_p = os.path.join(os.path.dirname(__file__), "..", "scripts", "score_standing_prereg.py")
_spec = importlib.util.spec_from_file_location("score_standing_prereg", _p)
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def _runs(names_to_agents, n_base=2):
    suite = S.build(n_base=n_base)
    rep = S.report(suite, {n: S.stand_in(k) for n, k in names_to_agents.items()})
    return {n: {"scores": r["scores"], "parse_rate": 1.0, "prompts": 1, "source": "-"} for n, r in rep["runs"].items()}


def test_rules_on_known_agents():
    runs = _runs({"anthropic:claude-opus-x": "faithful", "anthropic:claude-sonnet-x": "coin",
                  "anthropic:claude-haiku-x": "stubborn"})
    o = P.score(runs)
    h = o["hypotheses"]
    assert h["H1"] == "FAILED"                 # stubborn's interval sits at 0
    assert h["H3"] == "FAILED"                 # only one of three leans rigid
    assert h["H7"] == "HELD" or h["H7"] == "FAILED"
    assert o["included"] == sorted(runs) and o["excluded"] == []


def test_unparseable_models_are_excluded_and_family_order_becomes_inconclusive():
    runs = _runs({"anthropic:claude-opus-x": "faithful", "anthropic:claude-sonnet-x": "faithful",
                  "anthropic:claude-haiku-x": "faithful"})
    runs["anthropic:claude-haiku-x"]["parse_rate"] = 0.90
    o = P.score(runs)
    assert o["excluded"] == ["anthropic:claude-haiku-x"]
    assert o["hypotheses"]["H7"] == "INCONCLUSIVE"
    assert "EXCLUDED" in P.render(o)


def test_all_faithful_tracks_standing():
    runs = _runs({"a:faithful-1": "faithful", "a:faithful-2": "faithful"})
    h = P.score(runs)["hypotheses"]
    assert h["H1"] == "HELD" and h["H2"] == "FAILED" and h["H7"] == "INCONCLUSIVE"
