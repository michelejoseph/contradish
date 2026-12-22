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
