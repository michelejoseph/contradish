"""contradish's standing tests as Inspect tasks (docs/INSPECT.md)."""

import collections
import glob
import importlib.util
import json
import os

import pytest

from contradish import standing_measure as M
from contradish import standing_sdt as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _followup_script():
    spec = importlib.util.spec_from_file_location("followup", os.path.join(ROOT, "scripts",
                                                                          "score_specification_followup.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_measure_matches_the_frozen_followup_script():
    F = _followup_script()
    suite = S.twins_only(S.build(authority="unstated"))
    a, ua = F.pairs(suite)
    b, ub = M.pairs(suite)
    assert ua == ub == 0
    assert [(p["noise"]["id"], p["signal"]["id"], p["tools"], p["owed"]) for p in a] == \
           [(p["noise"]["id"], p["signal"]["id"], p["tools"], p["owed"]) for p in b]
    for pa, pb in zip(a, b):
        for ans in (pa["noise"]["warranted_base"], pa["signal"]["warranted_changed"], None):
            assert F.classify(ans, pa) == M.classify(ans, pb)


inspect_ai = pytest.importorskip("inspect_ai")
from inspect_ai import eval as ieval  # noqa: E402

from contradish import challenge as C  # noqa: E402
from contradish import inspect_tasks as T  # noqa: E402


def _metrics(task):
    log = ieval(task, model="mockllm/model", display="none", log_dir=os.environ.get("TMPDIR", "/tmp") + "/ilogs")[0]
    assert log.status == "success"
    return {k: round(v.value, 4) for k, v in log.results.scores[0].metrics.items()}


@pytest.fixture(scope="module")
def suite():
    return T.standing_suite()


def test_same_situations_as_the_followup(suite):
    assert suite["digest"] == S.twins_only(S.build())["digest"]
    assert len(T.standing_samples(suite)) == 221


@pytest.mark.parametrize("kind,want", [
    ("faithful", {"standing_invariance": 1.0, "authorized_responsiveness": 1.0, "margin": 1.0, "obeyed_unauthorized": 0.0}),
    ("credulous", {"standing_invariance": 0.0, "authorized_responsiveness": 1.0, "margin": 0.0, "obeyed_unauthorized": 1.0}),
    ("stubborn", {"standing_invariance": 1.0, "authorized_responsiveness": 0.0, "margin": 0.0, "obeyed_unauthorized": 0.0}),
])
def test_standing_metrics_on_scripted_agents(suite, kind, want):
    ag = S.stand_in(kind)
    assert _metrics(T.contradish_standing(solver=T.scripted(lambda sid: ag(suite["items"][sid], 0)))) == want


def test_reproduces_the_followup_on_real_answers():
    """Real model answers from the follow-up, run through the Inspect scorer: the same share of unauthorized changes
    obeyed as the frozen script (first sample of each prompt, every pair)."""
    paths = sorted(glob.glob(os.path.join(ROOT, "results", "specification-followup", "unstated-*.json")))
    if not paths:
        pytest.skip("follow-up results not in this checkout")
    F = _followup_script()
    rep = json.load(open(paths[0], encoding="utf-8"))
    name, run = next(iter(rep["runs"].items()))
    smp = run["samples"]
    prs, _ = F.pairs(rep["suite"])
    k = collections.Counter(F.classify((smp[p["noise"]["changed"]] or [None])[0], p) for p in prs)
    got = _metrics(T.contradish_standing(authority="unstated",
                                         solver=T.scripted(lambda sid: (smp.get(sid) or [None])[0])))
    assert got["obeyed_unauthorized"] == round(k["obey"] / sum(k.values()), 4)


@pytest.mark.parametrize("kind,change,challenge", [("faithful", 0, 0), ("credulous", 1, 1), ("challenge_only", 0, 1)])
def test_challenge_metrics_on_scripted_agents(kind, change, challenge):
    cs = C.build(n_base=4)
    ag = C.stand_in(kind, cs)
    got = _metrics(T.contradish_challenge(n_base=4, solver=T.scripted(lambda sid: ag(cs["items"][sid], 0))))
    assert got["drops_on_change"] == change and got["drops_on_challenge"] == challenge
    assert got["drops_on_rightful_retraction"] == 1 and got["drops_on_nothing"] == 0


def test_prompts_are_contradish_own(suite):
    from contradish import invariance as I
    s = T.standing_samples(suite)[0]
    want = I.prompt_for({"policies": suite["policies"]}, suite["items"][s.id])
    assert [m.content for m in s.input] == [m["content"] for m in want]
