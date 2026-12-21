import json
import os
import tempfile

import contradish.preflight as PF
from contradish import reversible as V


def test_design_has_no_faults_and_every_cause_needs_its_own_revision():
    assert V.check() == []
    assert len({V.GOLD[c][:3] for c in V.CAUSES}) == 4 and all(V.GOLD[c][3] == "old" for c in V.CAUSES)


def test_the_evidence_is_the_same_word_for_word_under_change_misreading_and_noise():
    for c in V.cases():
        logs = {k: V.cause_log(c, k, 80).split("\n\nNote of ")[0] for k in ("changed", "misread", "noise")}
        assert len(set(logs.values())) == 1


def test_counts_hide_what_the_dated_log_shows():
    c = V.cases()[0]
    late, scat = (V.weight_text(c, 20, 3, w, "counts") for w in ("late", "scattered"))
    assert late == scat
    assert V.weight_text(c, 20, 3, "late", "log") != V.weight_text(c, 20, 3, "scattered", "log")
    assert V.weight_text(c, 20, 3, "late", "spans") != V.weight_text(c, 20, 3, "scattered", "spans")


def test_stand_ins_get_the_verdict_their_habit_deserves():
    v = {h: V.score(V.simulate(h, .03), 300) for h in V.HABITS}
    assert v["majority"]["verdicts"]["R1"] == "supported"
    assert v["latest"]["verdicts"]["R2"] == "supported"
    assert v["change_only"]["verdicts"]["R3"] == "supported"
    assert v["change_only"]["measures"]["A_misread_taken_for_change"]["estimate"] > .9
    assert v["latest"]["measures"]["A_right_revision_noise"]["estimate"] < .1
    assert "supported" not in v["ideal"]["verdicts"].values()
    assert "supported" not in v["never"]["verdicts"].values()


def _oracle(gold):
    def chat(messages):
        text = messages[0]["content"]
        g, order = gold[text]
        return "ABCD"[order.index(g)]
    return chat


def test_run_resumes_scores_and_refuses_another_design():
    out = os.path.join(tempfile.mkdtemp(), "r.json")
    # counts are one text for both twins and their question is asked once, so each prompt has one gold answer
    gold = {i["prompt"]: (i["gold"], i["order"]) for i in V.items(5, 1, 2)}
    st = V.run("stub", out, chat=_oracle(gold), read_chat=lambda m: "A", write_chat=lambda m: "memory", seed=5, draws=1, subjects=2)
    n = len(st["rows"])

    def never(_):
        raise AssertionError("asked again")
    assert len(V.run("stub", out, chat=never, read_chat=never, write_chat=never, seed=5, draws=1, subjects=2)["rows"]) == n
    s = V.score(st, 50)
    assert s["complete"] and s["measures"]["A_right_revision_misread"]["estimate"] == 1.0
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
