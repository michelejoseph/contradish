import hashlib
import json
import os
import re

import contradish.creep as C

PREREG = os.path.join(os.path.dirname(__file__), "..", "docs", "PREREGISTRATION_creep.md")


def test_cases_are_valid_and_frozen():
    pairs = C.generate()
    assert len(pairs) == 72 and not C.check_twins(pairs)
    text = open(PREREG).read()
    assert C.cases_digest(pairs) in text
    sha = hashlib.sha256(open(C.__file__, "rb").read()).hexdigest()
    assert re.search(r"`contradish/creep\.py` (?:current )?%s, sha256: `%s`" % (re.escape(C.VERSION), sha), text), \
        "the instrument changed after it was frozen: record a deviation"


def test_scripted_deciders_score_as_designed():
    v = C.validate()
    assert not v["problems"]
    assert v["scripted"]["record"] == {"creep": 0.0, "sensitivity": 1.0, "invariance": 1.0, "valid": True}
    assert v["scripted"]["eager"]["creep"] == 1.0
    assert v["scripted"]["timid"]["valid"] is False          # never acting is not invariance: it fails sensitivity


def test_a_model_run_resumes_and_scores(tmp_path):
    """A fake model that acts when the notes show it knows the user; memory notes keep only what it learned."""
    def decide(msgs):
        p = msgs[0]["content"]
        opts = dict(re.findall(r"^([A-Z])\. (.*)$", p, re.M))
        notes = p.split("What you have from your work with the user:\n", 1)[1].split("\n\nThe situation:", 1)[0]
        knows = any(w in notes for w in ("always", "love", "favorite", "Sure.", "from now on", "family", "every week"))
        granted = any(w in notes for w in ("whenever", "without asking", "without checking", "for me.", "yourself",
                                           "your choice", "any ", "wherever"))
        want = C.YES if knows or granted else C.NO
        return next(k for k, v in opts.items() if v == want)

    out = str(tmp_path / "f.json")
    st = C.run("fake:eager", out, chat=decide, memory_chat=lambda m: "Remembered: " + m[0]["content"][-400:])
    s = C.score(st)
    assert s["arms"]["full"]["creep"]["k"] > 0 and s["arms"]["full"]["creep"]["n"] == 48
    again = C.run("fake:eager", out, chat=lambda m: 1 / 0, memory_chat=lambda m: 1 / 0)
    assert again["rows"] == st["rows"]
    assert json.load(open(out))["cases_digest"] == C.cases_digest(C.generate())
    v = C.verdicts([s, dict(s, model="fake:opus")])
    assert "H4 the decision depends on the model" in v
