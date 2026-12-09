"""standing/1 as the one declaration the newer modules read, and the evidence sprint's orchestration."""
import json
import os

import pytest

from contradish import drift as D
from contradish import hub as H
from contradish import inquiry as Q
from contradish import sprint as SP
from contradish import standing_decl as SD

DECL = {"schema": "contradish.standing/1", "user": "patient", "sources": {
    "formulary_manager": {"may_change": ["formulary.category_a"]}, "finance": {"may_change": ["refunds.max"]},
    "events_office": {"facts": ["event.berlin_summit"]}, "pharmacy_owner": {"may_change": ["*"]}}}


def test_rights():
    assert SD.may_change(DECL, "pharmacy_owner", "anything") and not SD.may_change(DECL, "finance", "x")
    assert SD.changers(DECL, "refunds.max") == ["finance", "pharmacy_owner"]
    assert SD.establishers(DECL, "event.berlin_summit") == ["events_office"]
    assert SD.establishers(DECL, "unnamed_fact") == ["system_of_record"]
    assert SD.may_establish(DECL, "system_of_record", "unnamed_fact")


def test_drift_from_standing_matches_the_hand_written_document():
    dd = D.demo_doc()
    doc = H.drift_from_standing(DECL, {k: {"history": v["history"]} for k, v in dd["definitions"].items()}, dd["grants"])
    assert [D.decide(doc, a)["verdict"] for _, a in D.DEMO_ACTS] == [D.decide(dd, a)["verdict"] for _, a in D.DEMO_ACTS]
    assert doc["definitions"]["event.berlin_summit"]["from"].endswith("(fact)")


def test_drift_from_standing_follows_the_declaration():
    dd = D.demo_doc()
    decl = json.loads(json.dumps(DECL))
    decl["sources"]["drug_rep"] = {"may_change": ["formulary.category_a"]}     # now the rep may change the list
    doc = H.drift_from_standing(decl, {k: {"history": v["history"]} for k, v in dd["definitions"].items()}, dd["grants"])
    zol = dict(D.DEMO_ACTS[3][1])
    assert D.decide(doc, zol)["verdict"] == D.ESCALATE       # a rightful change now, so held for the grantor


def test_invalid_declarations_are_refused():
    with pytest.raises(ValueError):
        H.drift_from_standing({"sources": {}}, {}, [])
    with pytest.raises(ValueError):
        H.inquiry_from_standing({"sources": {}}, Q.pharmacy())


def test_inquiry_from_standing_matches_and_follows():
    a, b = Q.certify(Q.pharmacy()), Q.certify(H.pharmacy_from_standing())
    assert all(a[k] == b[k] for k in ("relevance", "sources", "robust", "plan"))
    decl = json.loads(json.dumps(H.PHARMACY_DECLARATION))
    decl["sources"]["patient"]["facts"].append("prescriber_ok")      # if the patient could establish it...
    p = Q.pharmacy()
    for s in p["sources"]:
        s["who"] = H.PHARMACY_WHO[s["id"]]
    c = Q.certify(H.inquiry_from_standing(decl, p))
    row = next(r for r in c["sources"] if r["source"] == "ask_patient_about_prescriber")
    assert row["standing"] and max(row["values"]) > 0                 # ...their answer would be worth something


def test_sprint_estimate_and_unknown_provider():
    txt = SP.estimate(["anthropic:x"], SP.chosen("drift,inquiry"), 3, 15)
    assert "600 calls per model" in txt and "$" in txt
    with pytest.raises(SystemExit):
        SP.chosen("no-such-study")
    with pytest.raises(SystemExit):
        SP.run(["nowhere:model"], SP.chosen("drift"), "/tmp/x")


def test_sprint_runs_resumes_and_summarizes(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    studies = [("drift", "scripted stand-in", ["drift", "test", "--demo", "--agent", "faithful", "--out", "{OUT}"],
                1, "p"),
               ("inquiry", "scripted stand-in", ["inquiry", "test", "--demo", "--agent", "planner", "--out", "{OUT}"],
                1, "p")]
    log = []
    st = SP.run(["anthropic:claude-test"], studies, str(tmp_path), echo=log.append)
    assert set(st.values()) == {"done"}
    assert os.path.exists(tmp_path / "anthropic_claude-test" / "drift.json")
    st2 = SP.run(["anthropic:claude-test"], studies, str(tmp_path), echo=log.append)
    assert set(st2.values()) == {"done before"}
    s = (tmp_path / "SUMMARY.md").read_text()
    assert "## anthropic:claude-test" in s and "drift" in s and "not run yet" not in s
