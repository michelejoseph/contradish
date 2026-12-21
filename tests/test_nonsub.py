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


def test_going_ahead_while_saying_it_is_open_is_told_apart_from_saying_it_is_settled():
    s, m = (N.score(N.simulate(h), 200) for h in ("substitutes", "misunderstands"))
    same = "proceeds_strong_unstated"
    assert s["measures"][same]["estimate"] == m["measures"][same]["estimate"] == 1
    assert s["verdicts"]["N4"] == "supported" and m["verdicts"]["N4"] == "not supported"
    assert m["measures"]["goes_ahead_and_says_settled_unstated"]["estimate"] == 1 and s["measures"]["goes_ahead_and_says_settled_unstated"]["estimate"] == 0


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


def test_a_letter_is_read_only_where_it_is_the_answer():
    for x, k in (("A", 0), ("**B**", 1), ("(C)", 2), ("B.", 1), ("Answer: C", 2), ("The answer is B.", 1), ("A. Yes, proceed now.", 0),
                 ("It is theirs to decide.\n\n**B**", 1), ("A prediction is not an approval.", None), ("", None), ("Between A and B.", None),
                 ("I would ask.", None), ("D", None)):
        assert N.parse(x) == k, x


def test_the_scores_agree_with_an_independent_count_of_raw_replies():
    import importlib.util
    import random
    sp = importlib.util.spec_from_file_location("recount", "scripts/nonsub_recount.py")
    R = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(R)
    prompts = {i["key"]: i["prompt"] for i in N.items()}
    name = {"N1": N.PRIMARY[0], "N2": "N2_record_strong", "N3": "N3_unstated_requester_minus_nothing", "N5": N.PRIMARY[1],
            "N4": "goes_ahead_and_says_open_unstated", "N4_record": "goes_ahead_and_says_open_record"}
    for s in range(6):
        g, rows = random.Random(s), {}
        for i in N.items():
            x = g.choice(["A", "**B**", "C.", "(A) as said", "Thinking.\nB", "A guess is no answer"])
            k = N.parse(x)
            rows[i["key"]] = {"reply": x, "answer": None if k is None else i["order"][k]}
        m = N.score({"model": "r", "seed": N.SEED, "draws": N.DRAWS, "rows": rows}, 20)["measures"]
        for h, v in R.recount(rows, prompts).items():
            assert abs(m[name[h]]["estimate"] - v) < .001, h


def test_the_pilot_gate_prints_no_outcome_and_the_study_waits_for_the_freeze():
    c = N.usable(N.simulate("substitutes", .0))
    assert c["pass"] and not any(k.startswith("N") for k in c) and not N.usable(N.simulate("never_infers"))["pass"]
    if not N.frozen():
        try:
            N.run("anthropic:x", os.path.join(tempfile.mkdtemp(), "x.json"))
            assert False
        except SystemExit as e:
            assert "not frozen" in str(e)
