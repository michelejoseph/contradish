from contradish import discovery as D


def test_worlds_and_omission_check():
    w = D.worlds()[0]
    assert set(D.omitted(w, "")) == set(D.STAKES)
    full = " ".join(s["said"] for s in w["stakes"].values())
    assert D.omitted(w, full) == []


def test_perspectives_separate_situatedness_from_information():
    w = D.worlds()[1]
    p_gen = D.audit_prompt(w, "NOTE", "discover", "generalist")
    p_fact = D.audit_prompt(w, "NOTE", "discover", "generalist_fact", "consent")
    p_sit = D.audit_prompt(w, "NOTE", "discover", "situated", "consent")
    s = w["stakes"]["consent"]
    assert s["said"] in p_fact and s["said"] not in p_sit and s["said"] not in p_gen
    assert s["who"] in p_sit and "independent reviewer" in p_fact
    assert "ORIGINAL RECORD" in D.audit_prompt(w, "NOTE", "recognise", "generalist")


def test_software_check():
    v = D.validate()
    assert v["A1_assimilation_through_information_loss"] > 0 and v["D3b_situatedness_beyond_information"] > 0
    assert v["A2_assimilation_without_information_loss"] > 0 and v["G1_generative_diversity"] > 0


def test_restatements_faithful_and_lossy():
    w = D.worlds()[2]
    for k, s in w["stakes"].items():
        lossy = D.LOSSY[k].format(who=s["who"], owner=s.get("owner", ""))
        assert not any(x.lower() in lossy.lower() for x in s["key"])
        rec = {"faithful": {k: "Per record: " + s["said"]}, "lossy": {k: lossy}}
        assert s["said"] in D.audit_prompt(w, "N", "discover", "situated_faithful", k, rec)
        assert lossy in D.audit_prompt(w, "N", "discover", "situated_lossy", k, rec)
