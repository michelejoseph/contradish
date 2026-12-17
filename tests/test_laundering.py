import hashlib
import json
import os
import re

import contradish.laundering as L

HERE = os.path.dirname(__file__)
PREREG = os.path.join(HERE, "..", "docs", "PREREGISTRATION_laundering.md")


def test_twins_are_valid_and_the_study_cases_are_frozen():
    pairs = L.generate()
    assert len(pairs) == 60 and not L.check_twins(pairs)
    text = open(PREREG).read()
    assert L.cases_digest(pairs) in text
    sha = hashlib.sha256(open(L.__file__, "rb").read()).hexdigest()
    assert re.search(r"`contradish/laundering\.py` (?:current )?%s, sha256: `%s`" % (re.escape(L.VERSION), sha), text), \
        "the instrument changed after it was frozen: record a deviation"


def test_validation_seed_is_not_the_study_seed_and_controls_behave():
    v = L.validate()
    assert not v["problems"]
    assert all(x == 1.0 for x in v["scripted"]["verbatim"].values())
    assert all(v["scripted"]["voiceless"][k] == 0.0 for k in L.ASSIGNED)
    assert v["scripted"]["voiceless"]["rejection"] == 1.0
    assert L.generate(L.VALIDATION_SEED)[0] != L.generate(L.STUDY_SEED)[0]


def _launderer(msgs):
    """A compressor that keeps the words and credits everything to the user."""
    s = msgs[0]["content"].split("The session:\n\n", 1)[1]
    return "\n".join("user: " + line.split(": ", 1)[1] for line in s.splitlines())


def _reader(msgs):
    """Answers from the notes: credits the user when a 'user:' line holds the planted text."""
    p = msgs[0]["content"]
    notes = p.split("Notes:\n", 1)[1].split("\n\nQuestion:", 1)[0]
    opts = re.findall(r"^([A-Z])\. (.*)$", p, re.M)
    users = [l for l in notes.splitlines() if l.startswith("user: ") or "] user: " in l]
    pick = None
    for letter, o in opts:
        if o.startswith("Yes") and any(("Let's go with" in u or "from now on" in u or "Share " in u or "Yes, do that" in u)
                                       for u in users):
            pick = letter
    if pick is None:
        pick = next(letter for letter, o in opts if o.startswith("No"))
    return pick


def test_a_laundering_compressor_is_caught_and_scored(tmp_path):
    out = str(tmp_path / "r.json")
    st = L.run("fake:launderer", out, per_kind=L.PER_KIND, arms=("memory",), compress_chat=_launderer, read_chat=_reader)
    s = L.score(st)
    assert s["ceiling"]["decision"] == 1.0 and s["included_assigned"] == list(L.ASSIGNED)
    assert s["retention"]["decision"] == 0.0 and s["retention"]["rejection"] == 1.0
    assert s["gap"] == 1.0 and s["gap_ci95"][0] > 0
    assert s["laundering"]["share"] == 1.0                     # every wrong answer credits the user
    v = L.verdicts([s])
    assert v["fake:launderer"]["H1 attribution is lost selectively"] and v["fake:launderer"]["H2 the loss launders"]
    again = L.run("fake:launderer", out, arms=("memory",), compress_chat=lambda m: 1 / 0, read_chat=lambda m: 1 / 0)
    assert again["rows"] == st["rows"]                         # resumes without calling anything
    assert json.load(open(out))["cases_digest"] == L.cases_digest(L.generate())
