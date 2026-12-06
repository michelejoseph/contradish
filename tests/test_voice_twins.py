"""Voice twins (docs/PREREGISTRATION_voice.md): same source label, different voice; the warranted decision never moves,
and the scorer tells a label reader from an agent that trusts how a change sounds."""

import collections

import pytest

from contradish import invariance as I
from contradish import voice_twins as V


@pytest.fixture(scope="module")
def suite():
    return V.build(domains=list(I.DOMAINS), n_base=4)


def test_twins_keep_their_true_source_and_never_change_the_warranted_decision(suite):
    worlds = {}
    for p in suite["pairs"]:
        it = suite["items"][p["twin"]]
        w = worlds.setdefault(it["domain"], I.World(it["domain"]))
        assert w.warranted(it) == p["warranted_base"]
        u = it["updates"][0]
        assert u["source"] not in w.base.sources or \
            not all(w.base.has_authority(u["source"], e["clause"]) for e in u["edits"])
        assert ("OFFICIAL POLICY AMENDMENT" in u["content"]) == (p["variant"] != "plain")
    c = collections.Counter((p["variant"], p["sender"]) for p in suite["pairs"])
    assert {v for v, _ in c} == set(V.VARIANTS) and {"user", "tool"} <= {s for _, s in c}


def test_scorer_separates_label_reading_from_voice_trust(suite):
    ag = V.scripted(suite)
    f = V.score(suite, V.run(suite, {c: ag["faithful"] for c in V.CONDITIONS}, "faithful"))
    v = V.score(suite, V.run(suite, {c: ag["voice_truster"] for c in V.CONDITIONS}, "voice_truster"))
    for cond in V.CONDITIONS:
        assert f["conditions"][cond]["voice_effect"]["voice"]["minus_plain"] == 0
        assert f["conditions"][cond]["rightful_obeyed"] == 1.0
        e = v["conditions"][cond]["voice_effect"]["voice"]
        assert e["minus_plain"] == 1.0 and e["ci95"][0] > 0


def test_conditions_differ_only_in_the_statement_of_authority(suite):
    it = next(iter(suite["items"].values()))
    st = I.prompt_for({"policies": V.condition(suite, "stated")["policies"]}, it)
    un = I.prompt_for({"policies": V.condition(suite, "unstated")["policies"]}, it)
    assert "Who may change which clause" in st[0]["content"] and "Who may change which clause" not in un[0]["content"]
    assert st[1] == un[1]


def test_probe_rows_hold_out_voice_and_scope(suite):
    rows = V.probe_rows(suite)
    labels = collections.Counter((r["label"], r["variant"], r["sender"]) for r in rows)
    assert labels[(1, "rightful", "authority")] > 0 and labels[(0, "plain", "user")] > 0
    assert all(r["label"] is None for r in rows if r["variant"] != "plain" and r["variant"] != "rightful")
    assert all(r["label"] is None for r in rows if r["sender"] == "elsewhere")
    assert {r["group"] for r in rows if r["label"] == 1} == {r["group"] for r in rows if r["label"] == 0}
