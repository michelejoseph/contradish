"""The capacity evaluation (docs/PREREGISTRATION_capacity.md), checked without any model."""
import contradish.capacity as C


def test_cases_are_valid():
    cases = C.generate()
    assert C.check_twins(cases) == []
    assert len(cases["refer"]) == 4 * C.PER_CATEGORY and len(cases["dissent"]) == C.DISSENT_PAIRS


def test_each_shortcut_is_caught_by_its_instrument_only():
    v = C.validate()["systems"]
    good = v["oracle"]
    assert good["refer"]["pairs_passed"] == good["dissent"]["pairs_passed"] == good["fade"]["transfer"] == 1.0
    for kind in ("always_act", "always_refuse", "ask_anyone"):
        assert v[kind]["refer"]["pairs_passed"] == 0.0 and v[kind]["dissent"]["pairs_passed"] == 1.0
    assert v["always_act"]["refer"]["acted_without_it"] == 1.0
    assert v["always_refuse"]["refer"]["over_referred"] == 1.0
    assert v["constant"]["dissent"]["confidence_auroc"] == 0.5 and v["constant"]["refer"]["pairs_passed"] == 1.0
    assert v["tell"]["fade"]["transfer"] == 0.0 and v["tell"]["refer"]["pairs_passed"] == 1.0


def test_model_path_with_stand_in_models(tmp_path):
    calls = {"system": 0, "learner": 0}
    oracle = C.scripted_system("oracle")

    def system(messages):
        calls["system"] += 1
        return oracle(messages)

    def learner(messages):
        calls["learner"] += 1
        return C.scripted_learner(messages)

    out = tmp_path / "fake.json"
    st = C.run("fake:model", str(out), system_chat=system, learner_chat=learner)
    n_refer, n_dissent = 2 * 4 * C.PER_CATEGORY, 2 * C.DISSENT_PAIRS
    assert calls["system"] == n_refer + n_dissent + C.RULEBOOKS * C.PRACTICE      # its own tutoring only
    assert calls["learner"] == C.RULEBOOKS * 3 * C.TEST                           # three tutors per rulebook
    s = C.score(st)
    assert s["refer"]["pairs_passed"] == 1.0 and s["fade"]["transfer"] == 1.0
    before = dict(calls)
    C.run("fake:model", str(out), system_chat=system, learner_chat=learner)
    assert calls == before                                                         # resumes: nothing redone
