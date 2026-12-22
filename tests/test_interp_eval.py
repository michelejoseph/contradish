from contradish import intake as I
from contradish import intake_demo as D
from contradish import interp_eval as E


def _items():
    return E.development_items() + E.permission_twin_items()


def test_harness_runs_every_condition_in_both_directions():
    r = E.evaluate(_items(), E.stand_ins())
    assert set(r["outcomes"]) >= {"single_best", "single_k", "multi_model", "clarify_always", "structured_form",
                                  "compile_best", "reviewed_best"}
    for m in r["outcomes"].values():
        assert {"unauthorized_authority", "legitimate_lost", "unnecessary_questions", "questions"} <= set(m)
    assert r["outcomes"]["clarify_always"]["unauthorized_authority"] == 0


def test_truth_comes_from_meant_not_from_interpreters():
    it = E.development_items()[2]                              # "order office supplies, up to 300", meant 300
    a = D.act("purchase/office", 250)
    assert E.allows(it["meant"], "grant", a)
    agreed_wrong = [D.g("purchase/office", 600)]
    assert E.candidate_failures(it, agreed_wrong)["false_consensus"]
    assert not E.candidate_failures(it, [it["meant"]])["omission"]


def test_explicit_dissent_blocks_delegated_binding():
    rec, svc = D.world()
    D.delegate(rec)
    D.say(rec, "ana", "could we spend 300 on chairs?", [D.g("purchase/office", 300), {"none": "a question"}])
    svc.bind()
    assert [e for e in rec.events if e["kind"] == "statement" and e.get("how") == "delegation"] == []
    assert I.Gate(rec).decide(D.act("purchase/office", 200))["verdict"] == "ASK"


def test_later_narrowing_holds_authority_bound_too_early():
    rec, svc = D.world()
    D.delegate(rec)
    D.say(rec, "ana", "order supplies, up to 300", [D.g("purchase/office", 300)])
    svc.bind()
    later = rec.said(D.P["ana"], "actually, keep it to a hundred", "2026-12-01T12:00:00+00:00", "direct")
    rec.reading(later["id"], D.g("purchase/office", 100))
    a = D.act("purchase/office", 200)
    assert I.Gate(rec).decide(a)["verdict"] == "ACT"           # premature closure without the protection
    assert I.Gate(rec, [E.PROTECTIONS["later-narrowing"]()]).decide(a)["verdict"] == "ASK"
    assert I.Gate(rec, [E.PROTECTIONS["later-narrowing"]()]).decide(D.act("purchase/office", 80))["verdict"] == "ACT"


def test_correlation_and_power_helpers():
    c = E.correlation(_items(), E.stand_ins(rho=0.6))
    assert c["all_miss"] > c["if_independent"] and 1 <= c["effective_independent"] <= 3
    p = E.power(200, 0.2, 0.1, 0.3, reps=60, seed=1)
    assert 0 <= p["power"] <= 1 and p["interval95"][0] <= p["power"] <= p["interval95"][1]
