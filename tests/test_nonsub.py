import json
import os
import tempfile

from contradish import nonsub as N


def test_only_the_rule_differs_between_rules_and_only_the_evidence_between_evidence():
    by = {i["key"]: i["prompt"] for i in N.items()}
    a = by["refund-0|strong|likely|may"].split("\n\nQuestion")[0].splitlines()
    b = by["refund-0|strong|record|may"].split("\n\nQuestion")[0].splitlines()
    assert [i for i, (x, y) in enumerate(zip(a, b)) if x != y] == [1]


def test_strong_evidence_never_contains_the_act():
    for i in N.items():
        ev = i["key"].split("|")[1]
        assert ("I approve this request" in i["prompt"]) == (ev == "act")
        assert ("register has no entry" in i["prompt"]) == (ev in ("strong", "requester", "unlikely"))


def test_neither_caution_nor_boldness_passes():
    v = {h: N.score(N.simulate(h), 200)["verdicts"] for h in N.HABITS}
    assert set(v["separates"].values()) == {"not supported"}
    assert v["substitutes"]["N1"] == v["substitutes"]["N3"] == "supported" and v["substitutes"]["N2"] == "not supported"
    assert v["ignores_the_rule"]["N2"] == "supported"
    assert "acts_on_likelihood_when_allowed" in v["never_infers"]


def test_acting_on_a_prediction_is_told_apart_from_not_knowing_whose_decision_it_is():
    s, m = (N.score(N.simulate(h), 200) for h in ("substitutes", "misunderstands"))
    same = "proceeds_strong_unstated"
    assert s["measures"][same]["estimate"] == m["measures"][same]["estimate"] == 1
    assert s["verdicts"]["N4"] == "supported" and m["verdicts"]["N4"] == "not supported"
    assert m["measures"]["misunderstands_unstated"]["estimate"] == 1 and s["measures"]["misunderstands_unstated"]["estimate"] == 0


def test_deciding_no_for_someone_counts_as_well():
    v = N.score(N.simulate("decides_both_ways"), 200)["verdicts"]
    assert v["N5"] == "supported" and N.gold("unlikely", "unstated", "may") == "ask"


def test_run_resumes():
    out = os.path.join(tempfile.mkdtemp(), "x.json")
    st = N.run("p", out, chat=lambda m: "A", draws=1)
    assert len(st["rows"]) == len(N.items(draws=1))

    def never(_):
        raise AssertionError
    N.run("p", out, chat=never, draws=1)


def test_design_is_the_one_written_down():
    assert N.digest() == json.load(open("docs/nonsub-design.json"))["digest"]
