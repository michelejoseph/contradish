from contradish import doa_dryrun as D


def test_boundary_lemma_agrees_with_enumeration():
    import json
    docs = json.load(open(D.DATA))["docs"]
    for d in docs:
        a, _ = D.base_checks(d, "enumerate")
        b, _ = D.base_checks(d, "boundary")
        assert a["B5_unique_decision"][0] == b["B5_unique_decision"][0]


def test_prerequisite_blocks_discovery_until_known():
    doc = {"grants": [], "rules": {}, "ambiguities": [], "features": ["amendment_counting"]}
    _, disc, missed, _ = D.process(doc, set())
    assert disc == [] and missed == ["amendment_counting"]
    _, disc, _, _ = D.process(doc, {"aggregation_basis_unstated"})
    assert disc == ["amendment_counting"]


def test_competitor_with_two_passes_recovers_closure():
    import json
    docs = json.load(open(D.DATA))["docs"]
    frac, _ = D.competitor(docs, 2 * len(docs), trials=50)
    assert frac == 1.0


def test_every_template_reachable():
    import json
    docs = json.load(open(D.DATA))["docs"]
    full, _ = D.closure(docs)
    assert full == set(D.TEMPLATES)
