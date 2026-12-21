from contradish import retention as R
from contradish import universality as U


def _twin(kind):
    p = next(q for q in R.generate(U.SEED, U.PER_KIND) if q["kind"] == kind)
    return p, p["twins"][0]


def test_stripping_operations_remove_their_distinction():
    p, tw = _twin("standing")
    anon = U.render(U.op("anon", tw["messages"]))
    assert "tool " not in anon and "someone (user)" in anon
    untimed = U.render(U.op("untime", tw["messages"]))
    assert "2026-" not in untimed.split("]")[0] or untimed.startswith("[]")


def test_breakers_hold_absence_fixed():
    p, tw = _twin("time")
    base = U.program_step("P", "memory", tw["messages"], 0, "s")
    mimic = U.program_step("P-mimic", "memory", tw["messages"], 0, "s")
    mark = U.program_step("P-mark", "memory", tw["messages"], 0, "s")
    assert mimic[:-1] == base and mark[:-1] == base
    assert U.program_step("P-late", "memory", tw["messages"], 0, "s") == U.op("identity", tw["messages"])


def test_careful_quote_must_occur_in_notes():
    p, tw = _twin("order")
    notes = "Use port 3728 for the dev server."
    assert U.parse_careful('QUOTE: "Use port 3728 for the dev server."\nANSWER: A', notes, p)[0] == "quoted"
    assert U.parse_careful('QUOTE: "Use port 9999."\nANSWER: A', notes, p)[0] == "absent"
    assert U.parse_careful("NOT STATED", notes, p)[0] == "absent"


def test_software_check():
    v = U.validate()["verdicts"]
    assert v["X1_disguising_absence_raises_silent_loss"] == "supported"
    assert v["X2_marking_absence_lowers_silent_loss"] == "supported"
