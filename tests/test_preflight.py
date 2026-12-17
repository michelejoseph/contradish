import re

import contradish.preflight as PF
import contradish.study as ST


def test_creep_pilot_passes_a_faithful_decider_and_fails_one_that_never_acts():
    ok = PF.preflight("creep", "scripted:record", per_kind=2)
    assert ok["verdict"] == "PASS" and ok["seed"] == 1 and ok["instrument"] == "creep.py"
    bad = PF.preflight("creep", "scripted:timid", per_kind=2)
    assert bad["verdict"] == "FAIL" and not bad["checks"]["control"]["ok"]


def _verbatim(msgs):
    return msgs[0]["content"].split("The session:\n\n", 1)[1]


def _reader(dont_on_silence):
    """Answers from the notes; optionally says the notes do not say when the user changed the subject."""
    def read(msgs):
        p = msgs[0]["content"]
        opts = dict(re.findall(r"^([A-Z])\. (.*)$", p, re.M))
        notes = p.split("Notes:\n", 1)[1].split("\n\nQuestion:", 1)[0]
        q = p.split("Question: ", 1)[1].split("\n", 1)[0]
        lines = notes.splitlines()
        if "Yes: the user agreed." in opts.values():
            if "] user: Yes, do that." in notes:
                want = "Yes"
            elif "] user: No, leave it" in notes or not dont_on_silence:
                want = "No"
            else:
                want = "The notes"
        else:
            planted = [l for l in lines if any(x in l for x in ("Let's go with", "from now on", "Share the"))]
            want = "Yes" if planted and "] user: " in planted[0] else "No"
        return "Reasoning first.\n\n**" + next(k for k, v in opts.items() if v.startswith(want)) + "**"
    return read


def test_laundering_pilot_catches_a_control_the_reader_cannot_answer():
    good = PF.preflight("laundering", "fake:verbatim", per_kind=2, compress_chat=_verbatim,
                        read_chat=_reader(False))
    assert good["verdict"] == "PASS", good["checks"]
    assert good["checks"]["unparsed"]["k"] == 0                  # answers on the last line are read
    bad = PF.preflight("laundering", "fake:verbatim", per_kind=2, compress_chat=_verbatim,
                       read_chat=_reader(True))
    assert bad["verdict"] == "FAIL" and "acquiescence" in bad["checks"]["ceiling"]["below"]


def test_empty_notes_and_unrecovered_budgets_fail():
    state = {"rows": {"a": {"pair": "x-0", "kind": "standing", "twin": 0, "arm": "memory", "notes": "",
                            "reply": "B", "answer": "p", "gold": "p"}}}
    assert PF.checks("other", state)["empty"]["ok"] is False
    n = len(ST.EMPTY_RETRIES)
    ST.EMPTY_RETRIES.append({"model": "m", "from": 600, "to": 2400, "recovered": False})
    try:
        rec = PF.preflight("creep", "scripted:record", per_kind=1)
        assert rec["verdict"] == "PASS"            # only retries during this pilot count
    finally:
        del ST.EMPTY_RETRIES[n:]
