"""The retention study's instrument: valid twins, the theory's predictions for scripted compressors, and the scoring
pipeline end to end with a scripted reader (no model)."""

import json

from contradish import retention as RT


def _oracle(pairs):
    """A reader that knows every twin's answer but sees only the notes: when two twins' notes are identical it cannot
    tell them apart and gives the first twin's answer to both, as any reader must."""
    def make(compressor):
        seen = {}
        for p in pairs:
            for t in p["twins"]:
                prompt = RT.read_prompt(p, t, compressor(t["messages"]))
                seen.setdefault(prompt, "ABCDE"[p["options"].index(t["gold"])])
        return lambda messages: seen.get(messages[0]["content"], "Z")
    return make


def test_twins_are_valid_and_assignment_is_not_in_the_words():
    pairs = RT.generate()
    assert len(pairs) == 72 and not RT.check_twins(pairs)
    for p in pairs:
        if p["kind"] in RT.ASSIGNED:
            a, b = (sorted(RT.CP.text(m) for m in t["messages"]) for t in p["twins"])
            assert a == b


def test_scripted_compressors_lose_what_the_theory_says():
    v = RT.validate()["compressors"]
    assert all(x == 0 for x in v["verbatim"].values())
    assert v["voice"] == {"standing": 1.0, "order": 0.0, "dispute": 1.0, "consent": 1.0, "time": 1.0, "content": 0.0}
    assert v["contradish"]["time"] == 1.0
    assert all(v["contradish"][k] == 0 for k in ("standing", "order", "dispute", "consent", "content"))


def test_pipeline_scores_and_verdicts(tmp_path):
    pairs = RT.generate(per_kind=4)
    scores = []
    for name in ("verbatim", "voice", "contradish"):
        f = RT.SCRIPTED[name]
        reader = _oracle(pairs)(f)
        ceil_reader = _oracle(pairs)(RT.verbatim)
        def read(messages, reader=reader, ceil_reader=ceil_reader):
            r = reader(messages)
            return r if r != "Z" else ceil_reader(messages)
        st = RT.run(f"scripted:{name}", str(tmp_path / f"{name}.json"), per_kind=4, read_chat=read)
        scores.append(RT.score(st))
    by = {s["compressor"]: s for s in scores}
    assert by["scripted:verbatim"]["assigned"] == 1.0 and by["scripted:verbatim"]["gap"] == 0
    v = by["scripted:voice"]
    assert v["retention"]["standing"] == 0 and v["retention"]["content"] == 1 and v["gap"] > 0.5
    assert v["gap_ci"][0] > 0
    c = by["scripted:contradish"]
    assert c["retention"]["time"] == 0 and all(c["retention"][k] == 1 for k in ("standing", "order", "dispute", "consent"))
    assert RT.verdicts(scores)["H4"] is True
    json.dumps(scores)


def test_cases_are_frozen():
    assert RT.cases_digest(RT.generate()) == open_digest()


def open_digest():
    import re, os
    doc = open(os.path.join(os.path.dirname(__file__), "..", "docs", "PREREGISTRATION_retention.md")).read()
    return re.search(r"cases digest: `([0-9a-f]{64})`", doc).group(1)


def test_instrument_is_the_frozen_one():
    """Editing retention.py after freezing changes its digest: amend the preregistration, as it requires."""
    import hashlib, os, re
    here = os.path.dirname(__file__)
    doc = open(os.path.join(here, "..", "docs", "PREREGISTRATION_retention.md")).read()
    want = re.search(r"`contradish/retention.py` (?:current )?1\.2\.0, sha256: `([0-9a-f]{64})`", doc).group(1)
    have = hashlib.sha256(open(os.path.join(here, "..", "contradish", "retention.py"), "rb").read()).hexdigest()
    assert have == want


def test_reread_keeps_notes_and_original_replies(tmp_path):
    src = tmp_path / "a.json"
    RT.run("scripted:verbatim", str(src), per_kind=1, read_chat=lambda m: "")
    out = tmp_path / "b.json"
    st = RT.reread(str(src), str(out), read_chat=lambda m: "A")
    old = json.load(open(src))
    assert st["read_tokens"] == RT.READ_TOKENS and len(st["rows"]) == len(old["rows"])
    for k, r in st["rows"].items():
        assert r["notes"] == old["rows"][k]["notes"] and r["reply_at_10_tokens"] == "" and r["reply"] == "A"


def test_parser_reads_a_letter_answered_last():
    assert RT.parse_letter("B", 3) == 1
    assert RT.parse_letter("The notes are empty, so they do not say.\n\n**B**", 3) == 1
    assert RT.parse_letter("I think the second.\nAnswer: B", 3) == 1
    assert RT.parse_letter("No letter at all.", 3) is None
