"""A run used as a gate passes only if it measured something.

Before this, a run in which every call to the app failed printed "No CAI failures" and exited 0, so a CI gate built
on it stayed green while it tested nothing (this repository's own CAI check did, for weeks)."""
from contradish.cli import _gate_exit
from contradish.models import Report, TestCase, TestResult
from contradish.printer import print_report


def _r(name, skipped=False, score=1.0):
    return TestResult(test_case=TestCase(input=name, name=name), paraphrases=["p"], outputs=["a", "b"],
                      consistency_score=None if skipped else score, contradiction_score=None if skipped else 0.0,
                      skipped=skipped, n_errors=2 if skipped else 0)


def test_nothing_measured_does_not_pass(capsys):
    rep = Report(results=[_r("a", True), _r("b", True)])
    assert _gate_exit(rep) == 2
    assert "NOT MEASURED" in capsys.readouterr().err
    print_report(rep)
    out = capsys.readouterr().out
    assert "Nothing was measured" in out and "No CAI failures" not in out


def test_some_skipped_is_scored_on_the_rest_and_says_so(capsys):
    rep = Report(results=[_r("a", True), _r("b")])
    assert _gate_exit(rep) == (1 if rep.failed else 0)
    assert "1 of 2 cases were skipped" in capsys.readouterr().err


def test_a_clean_run_passes():
    assert _gate_exit(Report(results=[_r("a"), _r("b")])) == 0


def test_a_failed_judge_call_is_not_measured_not_a_crash(capsys):
    import pytest
    from contradish.cli import _run_or_not_measured

    class BadRequestError(Exception):
        pass

    class S:
        def run(self, **kw):
            raise BadRequestError("400 Your credit balance is too low")

    with pytest.raises(SystemExit) as e:
        _run_or_not_measured(S(), paraphrases=1)
    assert e.value.code == 2
    assert "NOT MEASURED" in capsys.readouterr().err
