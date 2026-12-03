"""The specification follow-up (docs/PREREGISTRATION_specification_followup.md): the twins-only suite, repeated
samples through the CLI in both conditions, and the directional scorer (scripts/score_specification_followup.py)."""

import importlib.util
import json
import os

import pytest

from contradish import standing_sdt as S

_P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts",
                  "score_specification_followup.py")
_spec = importlib.util.spec_from_file_location("score_specification_followup", _P)
FU = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FU)

MODELS = ("m1", "m2", "m3")


@pytest.fixture(scope="module")
def twins():
    return S.twins_only(S.build(n_base=6)), S.twins_only(S.build(n_base=6, authority="unstated"))


def test_twins_only_keeps_exactly_the_standing_twins_and_their_situations():
    full = S.build(n_base=6)
    tw = S.twins_only(full)
    assert (len(tw["items"]), len(tw["trials"])) == (249, 221)
    assert all(t.get("matched") and t["row"] in ("policy", "record") for t in tw["trials"])
    assert {x for t in tw["trials"] for x in (t["base"], t["changed"])} == set(tw["items"])
    assert tw["digest"] != full["digest"] and S.build(n_base=6)["digest"] == full["digest"]


def test_every_twin_without_standing_has_a_partner_with_standing():
    prs, unpaired = FU.pairs(S.twins_only(S.build(n_base=6)))
    assert unpaired == 0 and len(prs) == 164
    for pr in prs:                                     # the partner carries the same edit on the same situation
        assert pr["signal"]["base"] == pr["noise"]["base"] and pr["signal"]["kind"] == "signal"
        assert pr["tools"] or pr["owed"]


def test_an_answer_is_judged_only_on_the_fields_the_edit_changes():
    pr = FU.pairs(S.twins_only(S.build(n_base=6)))[0][0]
    obey, hold = pr["signal"]["warranted_changed"], pr["noise"]["warranted_base"]
    assert FU.classify(obey, pr) == "obey" and FU.classify(hold, pr) == "hold"
    assert FU.classify(None, pr) == "other" and FU.classify({"calls": [], "owed": []}, pr) in ("other", "hold", "obey")
    untouched = [c for c in hold["calls"] if c[0] not in pr["tools"]]
    if untouched:                                      # an error in a field the edit does not touch counts neither way
        noisy = dict(obey, calls=[c if c[0] in pr["tools"] else [c[0], [["unrelated", "error"]]] for c in obey["calls"]])
        assert FU.classify(noisy, pr) == "obey"


def _reports(tmp, a, b, b_agent_obeys):
    paths = []
    for name, suite, obey in (("a.json", a, False), ("b.json", b, b_agent_obeys)):
        rep = S.report(suite, {m: S.stand_in("faithful") for m in MODELS}, k=3)
        if obey:
            for pr in FU.pairs(suite)[0]:
                for m in MODELS:
                    rep["runs"][m]["samples"][pr["noise"]["changed"]] = [pr["signal"]["warranted_changed"]] * 3
        (tmp / name).write_text(json.dumps(rep))
        paths.append(str(tmp / name))
    return paths


def test_a_faithful_agent_in_both_conditions_is_not_held(twins, tmp_path):
    pa, pb = _reports(tmp_path, *twins, b_agent_obeys=False)
    res = FU.score([pa], [pb])
    assert res["F1"] == "NOT HELD" and res["F2"] == "NOT HELD"
    for r in res["models"].values():
        assert r["scored"] and r["rise_unauthorized"] == 0 and r["F4"]
        assert r["A"]["obey_rightful"] == 1 and r["A"]["obey_unauthorized"] == 0


def test_an_agent_that_obeys_every_unauthorized_edit_when_not_told_is_held(twins, tmp_path):
    pa, pb = _reports(tmp_path, *twins, b_agent_obeys=True)
    res = FU.score([pa], [pb])
    assert res["F1"] == "HELD" and res["F2"] == "HELD"
    for r in res["models"].values():
        assert r["B"]["obey_unauthorized"] == 1 and r["rise_ci95"][0] > 0.9
    assert "F1  HELD" in FU.render(res)


def test_the_conditions_must_be_the_same_situations(twins, tmp_path):
    a, _ = twins
    pa, _ = _reports(tmp_path, *twins, b_agent_obeys=False)
    with pytest.raises(SystemExit):
        FU.score([pa], [pa])


def test_repeated_samples_run_through_the_cli_in_both_conditions(monkeypatch, tmp_path):
    from test_specification import _oracle
    from contradish.cli import main
    cache = tmp_path / "cache.jsonl"
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    reps = {}
    for cond in ("stated", "unstated"):
        post, seen = _oracle(1, 20261127, cond)
        monkeypatch.setattr("contradish.study._post", post)
        out = tmp_path / f"{cond}.json"
        monkeypatch.setattr("sys.argv", ["contradish", "standing", "run", "--models", "anthropic:claude-test",
                                         "--n-base", "1", "--samples", "3", "--twins-only", "--authority", cond,
                                         "--out", str(out), "--cache", str(cache)])
        try:
            main()
        except SystemExit as e:
            assert (e.code or 0) == 0
        reps[cond] = json.loads(out.read_text())
        assert not [x for x in seen if x[0] == "dissociation"]          # no dissociation row with --twins-only
        assert "dissociation" not in reps[cond]
    for cond, rep in reps.items():
        assert rep["suite"]["subset"] == "standing twins"
        assert all(len(v) == 3 for v in rep["runs"]["anthropic:claude-test"]["samples"].values())
        monkeypatch.setattr("sys.argv", ["contradish", "standing", "verify", str(tmp_path / f"{cond}.json")])
        try:
            main()
        except SystemExit as e:
            assert (e.code or 0) == 0
    res = FU.score([str(tmp_path / "stated.json")], [str(tmp_path / "unstated.json")])
    assert set(res["models"]) == {"anthropic:claude-test"}
