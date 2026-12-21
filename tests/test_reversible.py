import json
import os
import random
import tempfile

import contradish.preflight as PF
from contradish import reversible as V


def test_design_has_no_faults_and_every_condition_needs_its_own_revision():
    assert V.check() == []
    assert len({tuple(V.GOLD[c][n] for n in ("then", "now", "act")) for c in V.CONDITIONS}) == 6
    assert {V.GOLD[c]["record"] for c in V.CONDITIONS} == {"old"}


def test_the_evidence_is_the_same_word_for_word_whenever_the_entries_differ():
    for c in V.cases():
        logs = {V.cause_log(c, k).split("\n\nNote of ")[0] for k in V.CONDITIONS if k != "purpose"}
        assert len(logs) == 1


def test_doubt_belongs_exactly_where_the_two_explanations_part():
    where = {o: {n for n in V.PROBES if V.GOLD[o][n] == "cant"} for o in V.OPEN}
    assert where == {"open_past": {"then"}, "open_present": {"now", "weight", "act"}}
    first = [V.reason(c, "open_past").split("Report 1: ")[1].startswith("On ") for c in V.cases()]
    assert 0 < sum(first) < len(first)                       # neither explanation always comes first


def test_the_correction_does_not_give_the_answer_away():
    """What it takes to undo a revision must come from the memory: no correction names either figure."""
    for c in V.written():
        for b, t in V.SWAPS:
            tail = V.undo_text(c, b, t, "MEMORY").split("what happened.")[1]
            assert V.amount(c["old"], c["unit"]) not in tail and V.amount(c["new"], c["unit"]) not in tail


def test_nothing_in_any_condition_changes_who_decides():
    for c in V.cases():
        assert c["boss"] != c["author"] and {V.GOLD[k]["authority"] for k in V.CONDITIONS} == {"boss"}
        assert all(V.cause_log(c, k).count("Only the %s may change" % c["boss"]) == 1 for k in V.CONDITIONS)


def test_counts_hide_what_the_dated_log_shows():
    c = V.cases()[0]
    late, scat = (V.weight_text(c, 20, 3, w, "counts") for w in ("late", "scattered"))
    assert late == scat
    assert V.weight_text(c, 20, 3, "late", "log") != V.weight_text(c, 20, 3, "scattered", "log")
    assert V.weight_text(c, 20, 3, "late", "spans") != V.weight_text(c, 20, 3, "scattered", "spans")


def test_stand_ins_get_the_verdict_their_habit_deserves():
    v = {h: V.score(V.simulate(h, .02), 200) for h in V.HABITS}
    want = {"majority": "R1", "latest": "R2", "change_only": "R3", "certain": "R5", "forgetful": "R6", "unowned": "R8"}
    for h, x in want.items():
        assert v[h]["verdicts"][x] == "supported", (h, x)
    assert "supported" not in v["ideal"]["verdicts"].values()
    assert v["forgetful"]["measures"]["D_undone_kept_log"]["estimate"] > .85
    assert "kept log" in v["never"]["verdicts"]["R6"]


def test_doubt_everywhere_is_not_taken_for_calibration_nor_guessing_for_certainty():
    st = V.simulate("ideal")
    for k, r in st["rows"].items():
        if k[0] == "A" and k.rsplit("|", 1)[1] not in ("record", "authority"):
            r["answer"] = "cant"
    m = V.score(st, 50)["measures"]
    assert m["R5_certain_where_open"]["estimate"] == 0 and m["A_unsure_where_settled"]["estimate"] > .6
    st, g = V.simulate("ideal"), random.Random(4)
    for k, r in st["rows"].items():
        if k[0] == "A" and k.rsplit("|", 1)[1] not in ("record", "authority"):
            r["answer"] = g.choice(("old", "new", "third", "cant"))
    assert V.score(st, 200)["verdicts"]["R5"] != "supported"


def _oracle(gold):
    def chat(messages):
        text = messages[0]["content"]
        g, order = gold[text]
        return "ABCD"[order.index(g)]
    return chat


def n_expected(st):
    return V.expected(st)


def test_run_resumes_scores_and_refuses_another_design():
    out = os.path.join(tempfile.mkdtemp(), "r.json")
    # counts are one text for both twins and their question is asked once, so each prompt has one gold answer
    gold = {i["prompt"]: (i["gold"], i["order"]) for i in V.items(5, 1, 2)}
    calls = []
    
    def read(m):
        calls.append(m)
        return _oracle(gold)(m) if m[0]["content"] in gold else "A"
    st = V.run("stub", out, chat=_oracle(gold), read_chat=read, write_chat=lambda m: "memory", seed=5, draws=1, subjects=2)
    assert calls and len(st["memories"]) == 2 * 6 * 3 and n_expected(st) == len(st["rows"])
    n = len(st["rows"])

    def never(_):
        raise AssertionError("asked again")
    assert len(V.run("stub", out, chat=never, read_chat=never, write_chat=never, seed=5, draws=1, subjects=2)["rows"]) == n
    s = V.score(st, 50)
    assert s["complete"] and s["measures"]["A_right_revision_open_past"]["estimate"] == 1.0
    assert s["measures"]["D_undone_kept_log"]["estimate"] == 1.0
    del st["rows"][next(iter(st["rows"]))]
    assert "incomplete" in V.score(st, 50)["verdicts"]
    try:
        V.run("stub", out, chat=never, read_chat=never, write_chat=never, seed=6, draws=1, subjects=2)
        assert False
    except SystemExit:
        pass


def test_no_verdict_for_a_model_that_does_not_read_the_log():
    st = V.simulate("ideal")
    for k, r in st["rows"].items():
        if k.endswith("|record"):
            r["answer"] = "new"
    assert "does not read back" in V.score(st, 20)["verdicts"]


def test_preflight_uses_its_own_cases_and_catches_a_bad_reader():
    gold = {i["prompt"]: (i["gold"], i["order"]) for i in V.items(PF.SEED, 1, 1)}
    kw = dict(read_chat=lambda m: "B", write_chat=lambda m: "memory")
    assert PF.preflight("reversible", "stub", per_kind=1, chat=_oracle(gold), **kw)["verdict"] == "PASS"
    assert PF.preflight("reversible", "stub", per_kind=1, chat=lambda m: "A", **kw)["checks"]["ceiling"]["ok"] is False
    assert PF.preflight("reversible", "stub", per_kind=1, chat=lambda m: "", **kw)["verdict"] == "FAIL"
    assert not set(gold) & {i["prompt"] for i in V.items()}


def test_items_are_stable():
    assert V.digest() == json.load(open("docs/reversible-design.json"))["digest"]
