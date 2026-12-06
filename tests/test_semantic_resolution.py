import copy
import json
import os
import random

import pytest

from contradish import meaning as M
from contradish import semantic_resolution as R
from contradish import semantic_resolution_check as K
from contradish.policy_program import Edit, _BUILTIN, load_builtin_program

RETURNS = os.path.join(_BUILTIN, "returns.json")
POLICIES = ["returns", "pharmacy_refills", "crisis_support"]


def _redigest(c):
    c = {k: v for k, v in c.items() if k != "digest"}
    c["digest"] = K.sha(c)
    return c


def test_demo_certificates_verify_independently():
    for _, _, cert in R.demo():
        assert K.check(cert)["verdict"] == "VERIFIED"


def test_random_knowledge_two_methods_agree():
    """The producer's critical-point grid and the checker's every-integer enumeration agree on every verdict."""
    rng = random.Random(3)
    for name in POLICIES:
        p, _ = load_builtin_program(name)
        dom = dict(R._int_domain(p, {}))
        for _ in range(25):
            truth = {f: rng.choice(list(v)) for f, v in dom.items()}
            known = {f: truth[f] for f in p.facts if rng.random() < 0.5}
            for f, v in list(known.items()):
                if p.facts[f].get("type") == "int" and rng.random() < 0.5:
                    known[f] = {"lo": max(p.facts[f]["min"], v - 5), "hi": min(p.facts[f]["max"], v + 5)}
            steps = p.step_ids()
            dec = rng.choice([None, [rng.choice(steps)]])
            cert = R.resolve(p, known, dec)
            r = K.check(cert)
            assert r["verdict"] == "VERIFIED", (name, known, dec, r["problems"])


def test_the_resolution_needed_depends_on_the_decision():
    k = {"days_since_delivery": 12, "category": "electronics"}
    assert R.resolve(RETURNS, k, ["deny"])["verdict"] == "ACT"
    c = R.resolve(RETURNS, k, ["deny", "label"])
    assert c["verdict"] == "REFINE" and c["find_out"] == "reason" and "deny" in c["settled"]


def test_act_reports_what_was_not_needed_and_the_cell():
    c = R.resolve(RETURNS, {"days_since_delivery": 45, "tier": "gold", "opened": True}, ["deny"])
    assert c["verdict"] == "ACT" and c["needed"] == ["days_since_delivery"]
    assert set(c["not_needed"]) == {"tier", "opened"}
    assert c["cell"] == {"days_since_delivery": {"lo": 31, "hi": 120}}


@pytest.mark.parametrize("tamper", ["outcome", "cell", "needed", "witness", "settled", "verdict"])
def test_tampered_certificates_are_rejected(tamper):
    act = R.resolve(RETURNS, {"days_since_delivery": 45, "tier": "gold"}, ["deny"])
    ref = R.resolve(RETURNS, {"days_since_delivery": 12, "category": "electronics"}, ["deny", "label"])
    c = copy.deepcopy(act if tamper in ("outcome", "cell", "needed", "verdict") else ref)
    if tamper == "outcome":
        c["outcome"]["deny"]["call"]["args"]["reason"] = "final_sale"
    elif tamper == "cell":
        c["cell"]["days_since_delivery"]["lo"] = 20
    elif tamper == "needed":
        c["needed"], c["not_needed"] = ["days_since_delivery", "tier"], []
    elif tamper == "witness":
        c["witness"]["b_requires"]["label"]["call"]["args"]["prepaid"] = False
    elif tamper == "settled":
        c["settled"] = {}
    elif tamper == "verdict":
        c["verdict"] = "REFINE"
    assert K.check(_redigest(c))["verdict"] == "REJECTED"
    assert K.check({**c, "digest": "0" * 64})["verdict"] == "REJECTED"


def test_weigh_acts_when_finding_out_costs_more_than_it_saves_and_never_on_hard_steps():
    k = {"days_since_delivery": 12, "category": "electronics", "price": 200}
    cheap = R.resolve(RETURNS, k, ["refund"], costs={"wrong": {"refund": 50}, "ask": 5})
    dear = R.resolve(RETURNS, k, ["refund"], costs={"wrong": {"refund": 1}, "ask": 5})
    hard = R.resolve(RETURNS, k, ["refund"], costs={"wrong": {"refund": 1}, "ask": 5, "hard": ["refund"]})
    assert cheap["verdict"] == "REFINE" and dear["verdict"] == "WEIGH" and hard["verdict"] == "REFINE"
    for c in (cheap, dear, hard):
        assert K.check(c)["verdict"] == "VERIFIED"
    bad = copy.deepcopy(dear)
    bad["weigh"]["expected_regret"] += 0.1
    assert K.check(_redigest(bad))["verdict"] == "REJECTED"


def test_inconsistent_knowledge():
    c = R.resolve(RETURNS, {"days_since_delivery": {"lo": 50, "hi": 40}}, None)
    assert c["verdict"] == "INCONSISTENT" and K.check(c)["verdict"] == "VERIFIED"


def test_study_gate_is_never_wrong_and_asks_no_more_than_the_static_slice():
    rep = R.study(RETURNS, [["deny"], ["refund"], None], n=40, seed=1)
    for row in rep["rows"]:
        a = row["agents"]
        assert a["resolution_gate"]["wrong_rate"] == 0 and a["static_slice"]["wrong_rate"] == 0
        assert a["resolution_gate"]["questions_per_decision"] <= a["static_slice"]["questions_per_decision"]
        assert a["resolution_gate"]["questions_per_decision"] <= a["ask_all"]["questions_per_decision"]


# ── meaning ──────────────────────────────────────────────────────────────────

def test_fingerprint_separates_every_two_distinct_readings():
    p, _ = load_builtin_program("returns")
    rs = M.readings_of(p)
    fp = M.fingerprint(p, ["deny", "refund"], rs)
    distinct = [r for r in fp["readings"] if r["same_as"] is None]
    assert len(distinct) == fp["classes"] and len(fp["counterfactuals"]) < fp["universe"]
    by = {r["name"]: r["program"] for r in rs}
    for r in distinct:
        got = M.probe(fp, M.scripted_reader(by[r["name"]], ["deny", "refund"]))
        assert got["readings_that_fit"] == [r["name"]]


def test_readings_outside_the_decision_mean_the_same():
    fp = M.fingerprint(RETURNS, ["deny", "refund"])
    loyalty = [r for r in fp["readings"] if "loyalty" in r["name"]]
    assert loyalty and all(r["same_as"] == M.INTENDED for r in loyalty)


def test_changes_are_caught_inside_the_reading_space_and_missed_outside_it():
    d = M.demo(RETURNS)
    got = {c["label"]: c for c in d["changes"]}
    assert got["the window shortened to 29 days"]["result"]["changed"]
    assert got["the restocking fee raised to 20%"]["result"]["changed"]
    novel = got["a new exception no reading anticipated"]
    assert not novel["result"]["changed"] and novel["exhaustive_differences"] > 0
    assert d["grown_catches"]


def test_unchanged_policy_has_no_flips():
    fp = M.fingerprint(RETURNS, ["deny", "refund"])
    assert M.changed(fp, RETURNS) == {"changed": False, "flips": [], "matches_reading": [M.INTENDED],
                                      "checked": len(fp["counterfactuals"])}


def test_chat_reader_parses_letters():
    fp = M.fingerprint(RETURNS, ["deny", "refund"])
    p, _ = load_builtin_program("returns")
    truth = M.scripted_reader(p, ["deny", "refund"])

    def chat(messages):
        text = messages[-1]["content"]
        opts = [line[4:] for line in text.splitlines() if line[:1] == "(" and line[2:4] == ") "]
        sit = {}
        for line in text.split("Situation:\n")[1].split("\n\n")[0].splitlines():
            k, v = line[2:].split(": ", 1)
            sit[k] = json.loads(v)
        k = truth(sit, opts[:-1])
        return f"({chr(65 + k)})"
    got = M.probe(fp, M.chat_reader(chat, p.render()))
    assert got["holds_intended"] and got["readings_that_fit"] == [M.INTENDED]


def test_contradish_verify_routes_resolution_certificates_and_declarations(tmp_path):
    from contradish import verify_any as V
    cert = R.resolve(RETURNS, {"days_since_delivery": 45}, ["deny"])
    (tmp_path / "r.json").write_text(json.dumps(cert))
    assert V.check_file(str(tmp_path / "r.json"))["verdict"] == "VERIFIED"
    bad = dict(cert, verdict="REFINE")
    (tmp_path / "bad.json").write_text(json.dumps(bad))
    assert V.check_file(str(tmp_path / "bad.json"))["verdict"] == "REJECTED"
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    decl = V.check_file(os.path.join(here, "contradish", "templates", "scan_sources_example.json"))
    assert decl["kind"] == "standing declaration" and decl["verdict"] == "VERIFIED"
