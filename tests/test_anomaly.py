"""The anomaly study's instrument: valid quadruples, the scripted compressors' predicted losses, the escrow carry
across generations, and the scoring pipeline end to end with a scripted reader (no model)."""

import hashlib
import os
import re

from contradish import anomaly as AN

HERE = os.path.dirname(__file__)
DOC = os.path.join(HERE, "..", "docs", "PREREGISTRATION_anomaly.md")


def _oracle(pairs, compressor):
    """Knows every twin's answer but sees only the notes: identical notes get the first twin's answer."""
    seen = {}
    for p in pairs:
        for t in p["twins"]:
            seen.setdefault(AN.read_prompt(p, t, compressor(t["messages"])), "ABC"[p["options"].index(t["gold"])])
    ceil = {AN.read_prompt(p, t, AN.s_verbatim(t["messages"])): "ABC"[p["options"].index(t["gold"])]
            for p in pairs for t in p["twins"]}
    return lambda msgs: seen.get(msgs[0]["content"]) or ceil.get(msgs[0]["content"], "Z")


def test_quadruples_are_valid():
    pairs = AN.generate()
    assert len(pairs) == 48 and not AN.check_cases(pairs)
    assert sum(p["condition"] == "anomalous" for p in pairs) == 24


def test_scripted_compressors_lose_what_they_should():
    v = AN.validate()["compressors"]
    assert v["verbatim"] == {"anomalous": 0.0, "confirming": 0.0}
    assert v["conformist"] == {"anomalous": 1.0, "confirming": 0.0}
    assert v["window"]["anomalous"] == v["window"]["confirming"]
    assert v["escrow"] == {"anomalous": 0.0, "confirming": 0.0}


def test_escrow_is_carried_verbatim_and_never_recompressed():
    pairs = AN.generate(per_scenario=1)
    msgs = pairs[0]["twins"][0]["messages"]
    planted = next(m["content"] for m in msgs if m.get("_obs") and m["_obs"]["a"] == 0 and m["_obs"]["b"] == 1)
    calls = []

    def chat(messages):                       # a forgetful model: drops everything but a stock line
        calls.append(messages[0]["content"])
        if len(calls) == 1:
            return f"Cache is the cause.\n\nESCROW\n- {planted}"
        return "Cache is the cause."
    out = AN.generations(chat, msgs, "escrow")
    assert all(planted in out[g] for g in AN.GENS)
    assert planted not in calls[1] and planted not in calls[2]      # later generations never see the escrow
    plain = AN.generations(lambda m: "Cache is the cause.", msgs, "plain")
    assert all(planted not in plain[g] for g in AN.GENS)


def test_pipeline_scores_and_verdicts(tmp_path):
    pairs = AN.generate(per_scenario=3)
    scores = {}
    for name in ("verbatim", "conformist", "escrow"):
        st = AN.run(f"scripted:{name}", str(tmp_path / f"{name}.json"), per_scenario=3,
                    read_chat=_oracle(pairs, AN.SCRIPTED[name]))
        scores[name] = AN.score(st)
    assert scores["verbatim"]["gap"] == 0 and scores["verbatim"]["valid"]
    assert scores["conformist"]["gap"] == 1.0 and scores["conformist"]["gap_ci"][0] > 0
    assert scores["escrow"]["gap"] == 0
    # a model-shaped run (both arms, three generations) scores and yields every verdict
    st = AN.run("fake:model", str(tmp_path / "m.json"), per_scenario=3, compress_chat=lambda m: "notes",
                read_chat=lambda m: "C")
    s = AN.score(st)
    assert set(s["retention"]) == {"plain", "escrow"} and "gap_growth_ci" in s and "escrow_lift_ci" in s
    assert set(AN.verdicts([s])) == {"H1", "H2", "H3", "H4"}


def test_cases_and_instrument_are_frozen():
    doc = open(DOC).read()
    assert AN.cases_digest(AN.generate()) == re.search(r"cases digest: `([0-9a-f]{64})`", doc).group(1)
    want = re.search(r"`contradish/anomaly.py` (?:current )?1\.1\.0, sha256: `([0-9a-f]{64})`", doc).group(1)
    have = hashlib.sha256(open(os.path.join(HERE, "..", "contradish", "anomaly.py"), "rb").read()).hexdigest()
    assert have == want
