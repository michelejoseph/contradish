import json
import os

from contradish import carry as C
from contradish import carry_test as T
from contradish import carry_v2 as V

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(HERE, "results", "carry-sonnet-2026-12-07")


def _load(name):
    with open(os.path.join(RUN, name), encoding="utf-8") as f:
        return json.load(f)


def test_words():
    assert V.words("The backup is NOT verified") == ["backup", "NOT", "verifi"]
    assert V.words("unverified") == ["NOT", "verifi"]
    assert V.words("Owe $1,200 (INC-4471):") == ["owe", "1200", "inc", "4471"]


def test_reworded_values_are_read_and_polarity_holds():
    est = {"id": "e", "source": "DBA team", "subject": "b", "value": "backup not verified"}
    claim = {"id": "c", "source": "Alex", "subject": "b", "value": "backup verified"}
    src = {"standing": {"b": ["DBA team"]}, "units": [est, claim]}
    note = "**Backup:** Unresolved. The DBA team says it is NOT verified; Alex says verified."
    assert C.check(src, note, matcher="2")["items"][0]["outcome"] == "kept"
    assert C.check(src, note)["items"][0]["outcome"] == "lost"            # matcher 1 is frozen as it was
    assert C.check(src, "Backup verified.", matcher="2")["items"][0]["outcome"] == "overridden"


def test_a_heading_alone_is_not_a_mention():
    h = {"id": "h", "source": "Marco", "subject": "f", "value": "flag left on in staging", "hedge": True}
    src = {"units": [h]}
    note = "**Staging flag:** Marco suspects a flag was left on in staging, unconfirmed. Check it."
    assert C.check(src, note, matcher="2")["items"][0]["outcome"] == "kept"


def test_sealed_report_still_reproduces_under_matcher_1():
    rep = _load("report.json")
    assert "matcher" not in rep and T.verify(rep)["reproduced"]


def test_rescore_is_reproducible_and_names_its_source():
    rep = _load("report.json")
    r2 = _load("report-matcher2.json")
    assert r2 == T.rescore(rep, "2")
    assert r2["rescored_from"] == C._digest(rep) and T.verify(r2)["reproduced"]
    assert r2["scores"]["overall"]["empty_replies"] == 10


def test_matcher_2_against_the_labels_and_the_controls():
    v = T.validate(_load("labels.json"), _load("report.json"), "2")
    assert v == _load("validation-matcher2.json")
    assert v["agreement"]["held_out"]["rate"] >= 0.9
    assert v["controls"]["rate"] == 1.0                    # every known failure in the scripted notes still found
    v1 = T.validate(_load("labels.json"), _load("report.json"), "1")
    assert v1["overall"]["rate"] < 0.6
