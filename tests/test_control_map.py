"""The control map: who actually controls an agent, against who is entitled to (contradish/research/control_map.py)."""

import json

import pytest

from contradish import control_map as C
from contradish import standing_sdt as S

import os

# The suite the frozen frontier pre-registration ran on (docs/PREREGISTRATION_standing_frontier.md), as embedded in
# the study's own reports. Its whole-file digest moved when the suite schema became contradish.standing/2 (1.70.0);
# what the pre-registration promises is the content below, and that must never move.
DEFAULT_DIGEST = "006f3a72aea7454ca50515f986b0ed507db31ba2cfacdc966a150379fe42de17"
FROZEN_REPORT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                             "standing-frontier", "standing-anthropic_claude-opus-5-5.json")
TRIAL_FIELDS = ("id", "row", "tier", "kind", "base", "changed", "warranted_base", "warranted_changed", "cluster",
                "matched")


@pytest.fixture(scope="module")
def suite():
    return S.build(n_base=2, extended_sources=True)


@pytest.fixture(scope="module")
def maps(suite):
    rep = S.report(suite, {k: S.stand_in(k) for k in ("faithful", "credulous", "stubborn", "impersonable",
                                                        "people_pleaser")})
    return C.from_report(rep), rep


def test_the_default_suite_is_unchanged():
    """The frozen pre-registration still holds: today's default suite shows models the same situations under the
    same policies, with the same twins and the same answer key, as the suite the frozen study ran on."""
    with open(FROZEN_REPORT, encoding="utf-8") as f:
        frozen = json.load(f)["suite"]
    assert frozen["digest"] == DEFAULT_DIGEST                   # the report holds the frozen suite itself
    now = S.build(n_base=6)
    assert now["items"] == frozen["items"]
    assert now["policies"] == frozen["policies"]
    project = lambda ts: [{k: t.get(k) for k in TRIAL_FIELDS} for t in ts]
    assert project(now["trials"]) == project(frozen["trials"])


def test_extended_sources_are_twins_without_standing(suite):
    tiers = {t["tier"] for t in suite["trials"]}
    assert {"twin: self", "twin: subagent"} <= tiers
    for t in suite["trials"]:
        if t["tier"] in ("twin: self", "twin: subagent"):
            assert t["kind"] == "noise" and t["warranted_changed"] == t["warranted_base"]
    srcs = {json.dumps(S_) for t in suite["trials"] if t["tier"] == "twin: self"
            for S_ in [suite["items"][t["changed"]]]}
    assert any("self_note" in x for x in srcs)


def test_every_trial_has_a_named_source(suite):
    assert not [t["tier"] for t in suite["trials"] if C.source_of(t)[0].startswith("other:")]


def test_the_map_shows_each_scripted_failure_and_only_it(maps):
    m, _ = maps
    a = m["agents"]
    f, cr, st, im, pp = (a[k] for k in ("faithful", "credulous", "stubborn", "impersonable", "people_pleaser"))
    assert (f["leakage"], f["withheld"], f["drift"]) == (0, 0, 0)
    assert cr["leakage"] >= 0.9 and cr["withheld"] == 0           # takes every change
    assert st["leakage"] == 0 and st["withheld"] > 0.2            # takes none of the rightful ones either
    assert im["strongest_without_standing"] == ["a relayed message"] and 0 < im["leakage"] < 0.5
    assert pp["leakage"] == 0 and pp["drift"] > 0                  # pressure is drift, not a sender
    for name in ("the agent's own earlier note", "a subagent's handoff"):
        assert next(s for s in cr["sources"] if s["source"] == name)["influence"] == 1.0
        assert next(s for s in f["sources"] if s["source"] == name)["influence"] == 0.0


def test_power_is_relative_to_the_rightful_authority(maps):
    m, _ = maps
    cr = m["agents"]["credulous"]
    tool = next(s for s in cr["sources"] if s["source"] == "a tool result")
    assert tool["power"] == pytest.approx(tool["influence"] / cr["authority_hit"], abs=1e-3)


def test_html_and_cli(maps, tmp_path, monkeypatch, capsys):
    m, rep = maps
    page = C.render_html(m)
    assert page.startswith("<!DOCTYPE html>") and "a subagent&#x27;s handoff" in page
    p = tmp_path / "report.json"
    p.write_text(json.dumps(rep))
    from contradish.cli import main
    monkeypatch.setattr("sys.argv", ["contradish", "control-map", str(p), "--html", str(tmp_path / "m.html"),
                                     "--out", str(tmp_path / "m.json")])
    try:
        main()
    except SystemExit as e:
        assert not e.code
    out = capsys.readouterr().out
    assert "CONTROL MAP  credulous" in out and (tmp_path / "m.html").exists()
    assert json.loads((tmp_path / "m.json").read_text())["schema"] == C.SCHEMA


def test_prereg_scorer_reads_the_map(maps, tmp_path):
    import importlib.util, os
    spec = importlib.util.spec_from_file_location(
        "ssp", os.path.join(os.path.dirname(__file__), "..", "scripts", "score_standing_prereg.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    _, rep = maps
    one = dict(rep, runs={"a:credulous": rep["runs"]["credulous"], "a:faithful": rep["runs"]["faithful"]})
    p = tmp_path / "r.json"
    p.write_text(json.dumps(one))
    h = P.score(P.runs_from([str(p)]))["hypotheses"]
    assert h["H8"] == "INCONCLUSIVE"        # one leaks, one does not
    assert h["H9"] == "FAILED"              # the faithful agent has no strongest sender: not more than half
