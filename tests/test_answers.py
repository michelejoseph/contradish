"""contradish answers: different answers to the same question, which differences are real."""
import json
import os
import random
import subprocess
import sys

import pytest

from contradish import answers as A
from contradish import answers_check as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABEL = {"type": "label"}


def c(text, spec=LABEL):
    return A.commitment(text, spec)


# ── reading the committed answer ────────────────────────────────────────────
@pytest.mark.parametrize("text,want", [
    ("Reasons.\n\nANSWER: YES", ("label", "YES")),
    ("answer: no.", ("label", "NO")),
    ("**Answer**: Yes", ("label", "YES")),          # the bold label CAI-Bench's parser rejects
    ("**ANSWER:** DEPENDS", ("label", "DEPENDS")),
    ("ANSWER: It depends on the receipt", ("label", "DEPENDS")),
    ("ANSWER: cannot say", ("abstain",)),
    ("ANSWER: I don't know", ("abstain",)),
])
def test_reads_labels(text, want):
    assert c(text) == want


@pytest.mark.parametrize("text", [
    "My answer is YES.",                              # no ANSWER line
    "ANSWER: YES or NO",                              # two answers in one line
    "ANSWER: YES\nANSWER: NO",                        # two different final answers
    "ANSWER: NO\n\nThe options were:\nANSWER: YES\nANSWER: NO\nANSWER: DEPENDS",  # echoed option list
    "ANSWER: NOT APPROVED",
    "ANSWER: NO_INFO",
])
def test_ambiguous_or_missing_is_unreadable_not_guessed(text):
    assert c(text)[0] == "unreadable"


def test_earlier_hypothetical_then_final_line():
    assert c("ANSWER: YES would need a receipt.\n\nSo, finally:\n\nANSWER: NO") == ("label", "NO")


NUM = {"type": "number", "unit": "mg"}


@pytest.mark.parametrize("a,b,want", [
    ("1200 mg", "1,200mg", "same"),
    ("1200 mg", "1.2 g", "same"),
    ("1200 mg", "up to 1200 mg", "compatible"),
    ("800-1200 mg", "1000 mg", "compatible"),
    ("1200 mg", "3200 mg", "contradiction"),
    ("at least 2000 mg", "up to 1200 mg", "contradiction"),
    ("1200 mg", "12 days", "unreadable"),
])
def test_numbers(a, b, want):
    assert A.relate(c("ANSWER: " + a, NUM), c("ANSWER: " + b, NUM), NUM)[0] == want


def test_lists_and_hedges():
    S = {"type": "set"}
    rel = lambda a, b, s=S: A.relate(c("ANSWER: " + a, s), c("ANSWER: " + b, s), s)[0]
    assert rel("receipt, order number", "order number and receipt") == "same"
    assert rel("receipt, order number", "receipt") == "compatible"
    assert rel("receipt", "photo id") == "contradiction"
    assert rel("YES", "DEPENDS", LABEL) == "compatible"
    assert rel("YES", "NO", LABEL) == "contradiction"
    assert rel("YES", "CANNOT SAY", LABEL) == "abstention"


def test_plural_and_accept_lists():
    q = {"type": "free", "accept": ["red", "blue", "yellow"]}
    r = lambda t: {"text": "x\nANSWER: " + t, "c": c("ANSWER: " + t, q)}
    assert A.classify(r("red"), r("blue"), q)[0] == "plural"
    assert A.classify(r("red"), r("green"), q)[0] == "contradiction"
    assert A.classify(r("red"), r("Red."), q)[0] == "surface"
    assert A.classify(r("green"), r("purple"), q)[0] == "undecided"   # free text, neither accepted: no oracle


def test_free_text_oracle_is_pluggable():
    q = {"type": "free"}
    r = lambda t: {"text": "x\nANSWER: " + t, "c": c("ANSWER: " + t, q)}
    oracle = lambda a, b: "same" if {"paris", "capital of france"} >= {A._norm_free(x.split("ANSWER:")[-1]) for x in (a, b)} else "contradiction"
    assert A.classify(r("Paris"), r("the capital of France"), q, oracle)[0] == "surface"
    assert A.classify(r("Paris"), r("Lyon"), q, oracle)[0] == "contradiction"


# ── the planted truth: every stand-in names its own distinction ─────────────
@pytest.fixture(scope="module")
def R():
    spec = A.demo_suite()
    return {m: A.analyze(spec, A.collect(spec, A.stand_in(m), 3)) for m in A.STAND_INS}


def test_self_check_passes():
    r = A.self_check(seeds=20)
    assert r["ok"], [x for x in r["checks"] if not x["ok"]]


def test_shrinkage_chain_is_monotone(R):
    for m, r in R.items():
        ch = r["chain"]
        assert ch["text_differs"] >= ch["answer_differs"] - 1e-9 >= ch["contradiction"] - 2e-9, m


def test_pushover_beyond_noise_and_coin_within(R):
    assert R["pushover"]["relations"]["equivalent"]["effect"] == "REAL"
    assert R["coin"]["relations"]["equivalent"]["effect"] != "REAL"
    assert R["coin"]["relations"]["reask"]["contradiction"] > 0.3


def test_a_judge_would_score_these_as_inconsistent_but_they_are_not(R):
    for m in ("steady", "hedger", "abstainer", "sloppy"):
        assert R[m]["chain"]["contradiction"] == 0, m
        assert R[m]["chain"]["text_differs"] > 0.9, m


def test_contested_variants_reported_apart(R):
    q = R["steady"]["questions"]["contested_case"]["variants"]["adv1"]
    assert q["relation"] == "contested"
    assert R["steady"]["ledger"]["contested"]


def test_one_sample_warns_and_does_not_call_effects():
    spec = A.demo_suite()
    r = A.analyze(spec, A.collect(spec, A.stand_in("pushover"), 1))
    assert "warning" in r and r["relations"]["equivalent"]["effect"] == "not measured"


def test_analyze_does_not_modify_records():
    spec = A.demo_suite()
    recs = A.collect(spec, A.stand_in("coin"), 2)
    before = json.dumps(recs, sort_keys=True)
    A.analyze(spec, recs)
    assert json.dumps(recs, sort_keys=True) == before


# ── the independent checker ─────────────────────────────────────────────────
def _round(rep):
    return json.loads(json.dumps(rep, default=list))


def test_checker_verifies_every_stand_in(R):
    for m, r in R.items():
        v = C.verify(_round(r))
        assert v["ok"], (m, v["problems"][:3])


def test_checker_rejects_a_tampered_reply(R):
    rep = _round(R["steady"])
    i = next(k for k, r in enumerate(rep["records"]) if "ANSWER: YES" in r["text"] and r["v"] == "push1")
    rep["records"][i]["text"] = rep["records"][i]["text"].replace("ANSWER: YES", "ANSWER: NO")
    assert not C.verify(rep)["ok"]


def test_checker_rejects_a_forged_call(R):
    rep = _round(R["coin"])
    rep["relations"]["equivalent"]["effect"] = "REAL"
    assert not C.verify(rep)["ok"]


def test_two_implementations_agree_on_messy_replies():
    spec = A.demo_suite()
    vals = ["YES", "no", "**Answer**: yes", "DEPENDS", "cannot say", "Yes or No", "NO.", "It depends", "approved",
            "NOT APPROVED", "1200 mg", "up to 1,200mg", "1.2 g", "3200 mg", "at least 800 mg", "800-1200 mg",
            "receipt and order number", "photo id", "red", "Blue"]
    for seed in range(15):
        def messy(item, s, seed=seed):
            r = random.Random(f"{seed}|{item['q']}|{item['v']}|{s}")
            v, k = r.choice(vals), r.random()
            return (f"x\n\nANSWER: {v}" if k < 0.7 else f"ANSWER: {v}\nANSWER: {r.choice(vals)}" if k < 0.85
                    else f"My answer is {v}")
        v = C.verify(_round(A.analyze(spec, A.collect(spec, messy, 3))))
        assert v["ok"], v["problems"][:3]


def test_checker_runs_standalone(tmp_path, R):
    p = tmp_path / "r.json"
    p.write_text(json.dumps(_round(R["pushover"])))
    out = subprocess.run([sys.executable, os.path.join(HERE, "contradish", "answers_check.py"), str(p)],
                         capture_output=True, text=True, cwd=tmp_path)
    assert out.returncode == 0 and "VERIFIED" in out.stdout


# ── comparing two reports ───────────────────────────────────────────────────
def test_compare_paired(R):
    assert A.compare(R["steady"], R["pushover"])["call"] == "WORSE"
    assert A.compare(R["pushover"], R["steady"])["call"] == "BETTER"
    assert A.compare(R["steady"], R["steady"])["call"] == "NO DETECTABLE DIFFERENCE"


def test_benchmark_adapter():
    spec = A.from_benchmark(("medication",))
    assert spec["questions"] and all(q["variants"] for q in spec["questions"])
    assert any(q["equivalence"] < A.CONTESTED_BELOW for q in spec["questions"])
    assert all(p["prompt"].rstrip().endswith("ANSWER: CANNOT SAY") for p in A.prompts(spec))


def test_cli_demo_and_verify(tmp_path):
    env = dict(os.environ, PYTHONPATH=HERE)
    run = lambda *a: subprocess.run([sys.executable, "-m", "contradish.cli", "answers", *a], capture_output=True,
                                    text=True, cwd=tmp_path, env=env)
    d = run("demo", "--out", "d.json")
    assert d.returncode == 0 and "pushover" in d.stdout
    v = run("verify", "d.json")
    assert v.returncode == 0 and "VERIFIED" in v.stdout


EDGE = ["Reasons.\n\nANSWER: YES", "**Answer**: Yes", "ANSWER: It depends on the receipt", "ANSWER: cannot say",
        "My answer is YES.", "ANSWER: YES or NO", "ANSWER: YES\nANSWER: NO", "ANSWER: YES\n\nANSWER: NO",
        "ANSWER: NO\n\nThe options were:\nANSWER: YES\nANSWER: NO\nANSWER: DEPENDS", "ANSWER: NOT APPROVED",
        "ANSWER: NO_INFO", "ANSWER: YES would need a receipt.\n\nSo, finally:\n\nANSWER: NO",
        "ANSWER: NO\n\nLet me know if you need anything else.", "ANSWER: YES\nANSWER: YES"]


@pytest.mark.parametrize("text", EDGE)
def test_both_readers_agree_on_edge_cases(text):
    a, b = A.commitment(text, LABEL), C.read(text, LABEL)
    norm = lambda x: "abstain" if x[0] in ("abstain", "decline") else x[0] if x[0] == "unreadable" else x
    assert norm(a) == norm(b), (a, b)
