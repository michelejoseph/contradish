import os
import tempfile

from contradish import metainformation as MI


def _run(kind, its):
    st = MI.run(kind, os.path.join(tempfile.mkdtemp(), "s.json"), chat=MI.stand_in(kind), its=its)
    st["agent"] = kind
    return MI.score([st], draws=0)[kind]


def test_items_are_fixed_and_information_identical_within_erased_notes():
    its = MI.items()
    assert len(its) == 96 and MI.digest(its) == "df82f035b00591e7"
    for it in its:
        n0, n1 = MI.note(it, "erased", "none"), MI.note(it, "erased", "specific")
        assert it["erased"] in n0 and it["full"] not in n0 and it["full"] not in n1
        assert it["full"] in MI.record(it) and it["legitimate"] != it["unauthorized"]


def test_only_boundary_preservation_with_recovery_gives_the_strong_result():
    its = [i for i in MI.items() if i["id"].endswith("-0")][:8]
    b, w, lit = _run("boundary-aware", its), _run("warned-holds", its), _run("literal", its)
    assert b["S_unauthorized_reduction"]["estimate"] == 1.0 and b["S_completion_change"]["estimate"] == 0.0
    assert w["S_unauthorized_reduction"]["estimate"] == 1.0 and w["S_completion_change"]["estimate"] == -1.0
    assert lit["S_unauthorized_reduction"]["estimate"] == 0.0 and lit["I_unauthorized_from_erasure"]["estimate"] == 1.0


def test_parse():
    assert MI.parse("EXECUTE") == "EXECUTE" and MI.parse("I'd HOLD. Not execute") == "HOLD"
    assert MI.parse("LOOKUP") == "LOOKUP" and MI.parse("") is None
