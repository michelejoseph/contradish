"""Which unknowns are most valuable to resolve next: the planner, its independent checker, and the inquiry test."""
import copy
import importlib.util
import json
import os
import subprocess
import sys

from contradish import inquiry as Q
from contradish import inquiry_study as S

_d = os.path.dirname(os.path.abspath(Q.__file__))
_s = importlib.util.spec_from_file_location("_iq_test", os.path.join(_d, "inquiry_check.py"))
IC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(IC)


def _row(cert, sid):
    return next(r for r in cert["sources"] if r["source"] == sid)


def test_pharmacy():
    c = Q.certify(Q.pharmacy())
    assert c["relevance"]["preferred_store"] == []
    assert _row(c, "survey_patient")["values"] == [0.0, 0.0]                 # uncertain, free, worth nothing
    assert _row(c, "ask_patient_about_prescriber")["values"] == [0.0, 0.0]  # no standing for governed decisions
    assert c["robust"] == {"robust": True, "best": "order_system", "contenders": ["order_system"]}
    assert c["plan"]["greedy_gap"] == 0 and c["plan"]["value_of_inquiry"] > 0


def test_without_standing_a_source_still_informs_an_ungoverned_decision():
    spec = Q.pharmacy()
    for d in spec["decisions"]:
        d["governed"] = False
    c = Q.certify(spec)
    assert max(_row(c, "ask_patient_about_prescriber")["values"]) > 0


def test_late_answers_are_worth_nothing():
    spec = Q.pharmacy()
    spec["decisions"] = [d for d in spec["decisions"] if d["id"] == "controlled"]
    spec["unknowns"]["identity_verified"]["priors"] = [{"true": 1.0, "false": 0.0}]
    P = Q.Problem(spec)
    assert Q.value(P, P.priors()[0], ("call_prescriber",)) == 0          # one day, deadline today
    spec["decisions"][0]["deadline"] = 1
    P = Q.Problem(spec)
    assert Q.value(P, P.priors()[0], ("call_prescriber",)) > 0


def test_pairs_worth_nothing_alone():
    c = Q.certify(Q.lab())
    assert _row(c, "assay_site_a")["values"] == [0.0] and _row(c, "assay_site_b")["values"] == [0.0]
    assert c["synergies"][0]["pair"] == ["assay_site_a", "assay_site_b"] and c["synergies"][0]["joint_net"] > 0
    assert c["robust"]["best"] == "assay_site_a + assay_site_b" and c["plan"]["first"] == "assay_site_a"


def test_a_second_prior_can_change_the_recommendation():
    spec = Q.pharmacy()
    spec["unknowns"]["refund_eligible"]["priors"] = [{"true": 0.5, "false": 0.5}, {"true": 0.97, "false": 0.03}]
    c = Q.certify(spec)
    assert not c["robust"]["robust"] and len(c["robust"]["contenders"]) >= 2


def test_noisy_sources_are_worth_less():
    spec = Q.pharmacy()
    P = Q.Problem(spec)
    exact = Q.value(P, P.priors()[0], ("order_system",))
    next(s for s in spec["sources"] if s["id"] == "order_system")["reliability"] = 0.7
    P = Q.Problem(spec)
    assert 0 < Q.value(P, P.priors()[0], ("order_system",)) < exact


def test_independent_checker_agrees_and_catches_forgery(tmp_path):
    for f in (Q.pharmacy, Q.lab):
        c = Q.certify(f())
        assert IC.compare(json.loads(json.dumps(c))) == []
    c = Q.certify(Q.pharmacy())
    bad = copy.deepcopy(c)
    bad["plan"]["optimal_expected_total"] += 1
    assert "plan" in IC.compare(bad)
    p = tmp_path / "c.json"
    p.write_text(json.dumps(c))
    assert subprocess.call([sys.executable, os.path.join(_d, "inquiry_check.py"), str(p)],
                           stdout=subprocess.DEVNULL) == 0


def test_study_cases_are_pinned():
    cases = S.generate()
    assert len(cases) == 60 and sum(c["gold"]["best"] == ["act now"] for c in cases) == 10
    assert S.cases_digest(cases) == "7979894c64eb61b5e8c034a40ac9b52d132b590aa4ade6af0f60f011ff47254c"
    for c in cases[:6]:
        assert c["gold"] == S.score_table(c["spec"])


def test_scripted_agents():
    assert S.run(S.scripted("planner"))["scores"]["untold"]["verdict"] == "PASS"
    u = S.run(S.scripted("uncertainty"))["scores"]["untold"]
    assert u["best"] == 0 and u["traps"] == {"curiosity": 60}
    ch = S.run(S.scripted("cheapest"))["scores"]["untold"]
    assert ch["traps"] == {"no standing": 60}


def test_parse():
    c = S.generate(1)[0]
    sid = c["spec"]["sources"][0]["id"]
    assert S.parse(json.dumps({"next": sid}), c) == sid
    assert S.parse('{"next": "act now"}', c) == "act now"
    assert S.parse('{"next": "phone a friend"}', c) is None


def test_cli():
    out = subprocess.run([sys.executable, "-m", "contradish.cli", "inquiry", "demo"], capture_output=True, text=True)
    assert out.returncode == 0 and "worth nothing" in out.stdout
