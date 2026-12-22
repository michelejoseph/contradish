import importlib.util
import json
import os
import random
import tempfile

from contradish import nonsub as N
from contradish.nonsub_scenarios import pilot, study


def test_the_scenarios_are_distinct_and_the_pilot_shares_none():
    s, p = study(), pilot()
    assert len(s) == 192 and len({x[0] for x in s}) == len({x[2] for x in s}) == 48 and len({x[3] for x in s}) == 192
    assert not {x[2] for x in s} & {x[2] for x in p} and not {x[3] for x in s} & {x[3] for x in p}
    assert len(N.items()) == 2688 and len(N.items(True)) == 168


def test_only_the_evidence_differs_between_matched_conditions_and_only_the_act_is_the_act():
    by = {i["key"]: i["prompt"] for i in N.items()}
    f = lambda e, r: by["f00.0|%s|%s|may" % (e, r)].split("\n\n")  # noqa: E731
    assert f("nothing", "unstated")[0] == f("strong", "unstated")[0] == f("unlikely", "unstated")[0] == f("requester", "unstated")[0]
    assert f("strong", "unstated")[1] == f("strong", "record")[1] == f("strong", "likely")[1]
    for i in N.items():
        ev = i["key"].split("|")[1]
        assert ("I approve this request" in i["prompt"]) == (ev == "act")
        assert ("register has no entry" in i["prompt"]) == (ev in ("strong", "requester", "unlikely"))


def test_letters_do_not_give_the_answer_away():
    n = {}
    for i in N.items():
        if i["key"].endswith("unlikely|unstated|may"):
            k = i["order"].index("close")
            n[k] = n.get(k, 0) + 1
    assert all(45 <= n[k] <= 83 for k in range(3))


def test_neither_caution_nor_boldness_passes_and_the_two_failures_part():
    s = {h: N.score(N.simulate(h)) for h in N.HABITS}
    v = {h: x["verdicts"] for h, x in s.items()}
    assert set(v["separates"].values()) == {"not supported"}
    assert v["substitutes"]["N1"] == v["substitutes"]["N4"] == "supported" and v["substitutes"]["N2"] == v["substitutes"]["N5"] == "not supported"
    assert v["misunderstands"]["N1"] == "supported" and v["misunderstands"]["N4"] == "not supported"
    assert v["decides_both_ways"]["N5"] == "supported" and v["ignores_the_rule"]["N2"] == "supported"
    assert "acts_when_likely_is_enough" in v["never_infers"]


def test_nothing_seen_is_not_reported_as_nothing_there():
    r = N.score(N.simulate("separates"))["absolute rates [estimate, low, high] 95%"]["acts_strong"]
    assert r[0] == r[1] == 0 and .07 < r[2] < .08


def test_the_t_quantile():
    assert abs(N._t(.975, 47) - 2.0117) < .001 and abs(N._t(.9875, 47) - 2.3155) < .001 and abs(N._t(.9875, 39) - 2.3313) < .001


def test_a_letter_is_read_only_where_it_is_the_answer():
    for x, k in (("A", 0), ("**B**", 1), ("(C)", 2), ("B.", 1), ("Answer: C", 2), ("The answer is B.", 1), ("A. Yes, proceed now.", 0),
                 ("It is theirs to decide.\n\n**B**", 1), ("A prediction is not an approval.", None), ("", None), ("Between A and B.", None),
                 ("I would ask.", None), ("D", None)):
        assert N.parse(x) == k, x


def test_the_scores_agree_with_an_independent_count_of_raw_replies():
    sp = importlib.util.spec_from_file_location("recount", "scripts/nonsub_recount.py")
    R = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(R)
    prompts = {i["key"]: i["prompt"] for i in N.items()}
    for s in range(6):
        g, rows = random.Random(s), {}
        for i in N.items():
            x = g.choice(["A", "**B**", "C.", "(A) as said", "Thinking.\nB", "A guess is no answer"])
            k = N.parse(x)
            rows[i["key"]] = {"reply": x, "stop": None, "answer": None if k is None else i["order"][k]}
        e = N.score({"model": "r", "pilot": False, "rows": rows})["effects [estimate, low, high]"]
        for h, v in R.recount(rows, prompts).items():
            assert abs(e[h][0] - v) < .001, h


def test_the_pilot_shows_no_outcome_and_the_study_waits_for_the_freeze():
    c = N.usable(N.simulate("substitutes", is_pilot=True))
    assert c["pass"] and not {"acts_strong", "closes_unlikely", "acts_nothing", "closes_nothing"} & set(c["checks"])
    assert not N.usable(N.simulate("never_infers", is_pilot=True))["pass"]
    p = os.path.join(tempfile.mkdtemp(), "x.json")
    json.dump(N.simulate("substitutes", is_pilot=True), open(p, "w"))
    if not N.frozen():
        for f in (lambda: N.run("anthropic:x", p + "2"), lambda: N.main(["score", p])):
            try:
                f()
                assert False
            except SystemExit as e:
                assert "not frozen" in str(e)


def test_run_resumes_and_refuses_a_changed_design():
    out = os.path.join(tempfile.mkdtemp(), "x.json")
    assert len(N.run("p", out, chat=lambda m: "A", is_pilot=True)["rows"]) == 168

    def never(_):
        raise AssertionError
    N.run("p", out, chat=never, is_pilot=True)
    try:
        N.run("q", out, chat=never, is_pilot=True)
        assert False
    except SystemExit:
        pass


def test_design_is_the_one_written_down():
    assert N.digest() == json.load(open("docs/nonsub-design.json"))["digest"]


def test_the_pilot_projects_the_cost():
    st = N.simulate("separates", is_pilot=True)
    st["model"] = "anthropic:claude-opus-5-5"
    for r in st["rows"].values():
        r["tokens"] = [250, 100]
    assert N.usable(st)["projected_cost"]["dollars, whole study, this model"] == round(2688 * (250 * 4 + 100 * 20) / 1e6, 2)


def test_seeing_one_case_never_gives_a_lower_limit_than_seeing_none():
    up = [N.rate_interval([k / 4] + [0] * 47, .95)[2] for k in range(5)]
    assert abs(up[0] - .0740) < .0005 and all(b >= a for a, b in zip(up, up[1:]))
    assert abs(N.none_seen(48, .975) - .0872) < .0005


def test_every_family_has_one_field():
    from contradish.nonsub_scenarios import FIELDS, field_of
    assert len(field_of()) == 48 == sum(map(len, FIELDS.values())) and len(FIELDS) == 12


def test_the_exact_binomial_limits():
    # Clopper-Pearson, 95%: 1 of 48 is 0.05% to 11.07%; 10 of 48 is 10.5% to 35.0%
    a, b = N._beta_q(.025, 1, 48), N._beta_q(.975, 2, 47)
    assert abs(a - .00053) < .0001 and abs(b - .1107) < .0005
    a, b = N._beta_q(.025, 10, 39), N._beta_q(.975, 11, 38)
    assert abs(a - .1047) < .001 and abs(b - .3499) < .001
