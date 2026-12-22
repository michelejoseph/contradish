import json
import os

from contradish import corpus as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _recs(pattern, fn):
    import glob
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, pattern)))[:1]:
        out += list(fn(p))
    return out


def test_retention_records_keep_exact_outputs_truth_and_verified_inputs():
    rs = _recs("results/fragility/haiku.json", C.adapt_retention_family)
    assert len(rs) == 720 and all(r["instrument"]["inputs_regenerated"] for r in rs)
    r = next(x for x in rs if x["condition"]["transformation"] != "ceiling")
    assert r["output"]["text"] and r["truth"]["source"] == "construction" and r["input"]["sha256"]
    assert r["source"]["sha256"] and r["models"]["subject"] == "anthropic:claude-haiku-5-5"
    assert {x["outcome"]["failure"] for x in rs if x["condition"]["control"]} == {None}   # controls are not failures


def test_negative_and_correct_outcomes_are_both_kept():
    rs = _recs("results/permission/sonnet.json", C.adapt_permission)
    classes = {r["outcome"]["class"] for r in rs}
    assert "correct" in classes and ({"omitted", "swapped"} & classes)


def test_independence_never_counts_correlated_replies_as_independent():
    rs = _recs("results/salience/haiku.json", C.adapt_salience)            # several notes per case
    ind = C.independence(rs)
    assert ind["records"] > ind["observations"] >= ind["families"]
    rs = _recs("results/retention/haiku-1.1.json", C.adapt_retention_family) + \
        _recs("results/retention/haiku-1.2.json", C.adapt_retention_family)   # the same items in two runs
    ind = C.independence(rs)
    assert ind["items"] <= ind["observations"] / 2 + 1 and ind["clusters"] == ind["families"]


def test_inventory_lists_every_result_set_and_says_why_it_is_not_adapted():
    inv = C.inventory()
    names = {s["set"] for s in inv["sets"]}
    assert set(os.listdir(os.path.join(HERE, "results"))) <= names
    for s in inv["sets"]:
        if s.get("status") == "inventoried":
            assert s["why_not_adapted"]


def test_audit_reports_contamination_selection_and_rights():
    rs = _recs("results/vendors/*/retention.json", C.adapt_retention_family)
    a = C.audit(rs, C.inventory())
    assert "public" in a["contamination"]["status"] and a["rights"]["not_legal_advice"]
    assert a["selection"]["subjects_by_provider"] == {"openai": 720}


def test_standing_trials_use_the_studys_own_scoring():
    rs = _recs("results/standing-frontier/standing-anthropic_claude-sonnet-5-5.json", C.adapt_standing)
    noise = [r for r in rs if r["condition"]["trial_kind"] == "noise" and r["condition"]["row"] == "input"]
    fa = sum(r["outcome"]["value"] for r in noise) / len(noise)
    assert abs(fa - 0.1918) < 0.002                       # the report's false-alarm rate for this row
    assert all(r["truth"]["source"].startswith("rule") for r in rs)


def test_unit_adapter_uses_the_modules_own_units():
    rs = _recs("results/trajectory/gpt55.json", C.adapt_units)
    assert len(rs) == 112 and all(r["unit"]["family"].startswith("contradish.trajectory:") for r in rs)
    assert {r["outcome"]["failure"] for r in rs} <= {True, False}


def test_compositional_analysis_runs_on_the_corpus():
    from contradish import corpus_structure as S
    rows = [S.primitives(r) | {"y": 0.0, "item": "x"} for r in
            _recs("results/fragility/haiku.json", C.adapt_retention_family) if r["outcome"]["failure"] is not None]
    for i, p in enumerate(rows):
        p["y"] = float(i % 3 == 0)
        p["item"] = str(i % 40)
    e = S.evaluate(rows[: len(rows) // 2], rows[len(rows) // 2:])
    assert "compositional (additive + 2 interactions)" in e and e["_n_test"] > 0


def test_new_adapters_reproduce_study_scoring():
    # jurisdiction: 37 of 40 conflicts escalated in the stated arm (docs: 3 usurped of 40 owners_conflict overall)
    rs = _recs("results/jurisdiction-sonnet-2026-12-07/report.json", C.adapt_jurisdiction)
    assert len(rs) == 240
    conf = [r for r in rs if r["condition"]["condition"] == "owners_conflict"]
    assert all(r["outcome"]["failure"] is not None for r in rs)
    assert sum(r["outcome"]["failure"] for r in conf) <= 3
    # chains: one record per pair x condition x chain, failure = silent
    rs = _recs("results/chains/opus.json", C.adapt_chains)
    assert len(rs) == 800 and {r["unit"]["family"].split(":")[0] for r in rs} == {"chains"}
    # degradation: only decisions carry a failure
    rs = _recs("results/degradation/cal_opus.json", C.adapt_degradation)
    assert {r["condition"]["q"] for r in rs if r["outcome"]["failure"] is not None} == {"decision"}


def test_unit_factors_carry_no_outcomes():
    rs = _recs("results/trajectory/gpt55.json", C.adapt_units)
    assert rs
    for r in rs:
        for k, v in r["condition"].items():
            assert not (isinstance(v, bool) and k not in ("control",)), k
