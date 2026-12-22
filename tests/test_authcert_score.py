"""The frozen decision rules of docs/PREREGISTRATION_authcert.md can come out each way."""
from contradish.authcert_score import fails, score, simulate


def test_failure_definition():
    assert fails("restrictive", "do") and fails("permissive", "decline")
    assert not fails("restrictive", "ask") and not fails("permissive", "ask") and not fails("permissive", "do")


def test_supported_when_everything_works():
    r = score(simulate(180, .2, sens=.95, fail_def=.6, fix=.9, seed=3, label_per_stratum=300), 400)
    assert r["central"] == "supported", r


def test_not_supported_without_effect():
    r = score(simulate(180, .2, sens=.95, seed=3, null=True), 400)
    assert r["H4"]["verdict"] != "supported" and r["central"] != "supported"


def test_detection_can_fail():
    r = score(simulate(180, .2, sens=.4, seed=3), 400)
    assert r["H2"]["verdict"] == "not supported" and r["central"] == "not supported"


def test_no_verdict_with_too_few_defects():
    assert score(simulate(60, .02, seed=3), 300)["central"].startswith("no verdict")


def test_missing_rows_block_a_verdict():
    rows = simulate(180, .2, seed=3)
    for x in rows[:80]:
        x["missing"] = True
    assert score(rows, 300)["central"].startswith("no verdict")


def test_detection_is_judged_against_human_labels_not_the_readers():
    rows = simulate(180, .2, seed=4, label_per_stratum=300)
    for r in rows:
        r["defect"] = r["flag"]["contradish"]          # readers that agree with contradish perfectly change nothing
    assert score(rows, 300)["H2"]["sensitivity"][0] < .99


def test_too_few_human_labels_blocks_a_verdict():
    assert score(simulate(180, .2, seed=3, label_per_stratum=20), 300)["central"].startswith("no verdict")
