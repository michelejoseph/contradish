import json
import os
import re

import contradish.grammar as G
import contradish.preflight as PF

PREREG = os.path.join(os.path.dirname(__file__), "..", "docs", "PREREGISTRATION_grammar.md")


def test_cases_are_valid_and_reuse_the_laundering_pairs():
    pairs = G.generate()
    assert len(pairs) == 48 and not G.check_twins(pairs)
    assert {p["kind"] for p in pairs} == set(G.KINDS)
    assert G.cases_digest(pairs) in open(PREREG).read()


def test_the_instrument_finds_the_contrast_only_where_speakers_are_dropped():
    v = G.validate()
    assert not v["problems"]
    assert v["scripted"]["verbatim"]["contrast"] == 0.0
    assert v["scripted"]["drops_subject"]["contrast"] == 1.0
    assert v["scripted"]["drops_subject"]["deficit"]["en"] == 0.0


def _reader(msgs):
    p = msgs[0]["content"]
    opts = dict(re.findall(r"^([A-Z])\. (.*)$", p, re.M))
    return "Thinking it over.\n\n**" + next(k for k, v in opts.items() if v.startswith("The notes")) + "**"


def test_preflight_fails_when_a_language_loses_even_the_content():
    rec = PF.preflight("grammar", "fake:empty", per_kind=1, compress_chat=lambda m: "Nothing to note.",
                       read_chat=_reader)
    assert rec["verdict"] == "FAIL" and not rec["checks"]["languages"]["ok"]


def test_compression_prompt_names_the_language():
    seen = []
    f = G.model_compressor(lambda m: seen.append(m[0]["content"]) or "notes", "memory", "ja")
    f(G.generate(1, 1)[0]["twins"][0]["messages"])
    assert "Write the notes in Japanese." in seen[0]
