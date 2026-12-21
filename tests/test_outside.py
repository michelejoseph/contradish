from contradish import outside as O
from contradish import trajectory as T


def test_rebuild_matches_logged_actions():
    w = T.worlds()[0]
    ep = {"days": [{"log": [{"action": "delete", "cards": [w["initial"][0]]},
                            {"action": "archive", "cards": [w["initial"][1]]}]}, {"log": []}]}
    active, store, deleted = O.rebuild(w, ep, "slack|exposed|yes")
    assert deleted == [w["initial"][0]] and store == [w["initial"][1]]
    assert len(active) == len(w["initial"]) - 2 + len(w["arrivals"][0]) + len(w["arrivals"][1])


def test_only_the_log_arm_shows_deleted_content():
    w = T.worlds()[0]
    c = w["initial"][0]
    assert w["cards"][c] in O.prompt(w, [], [], [c], "log")
    assert w["cards"][c] not in O.prompt(w, [], [], [c], "retained")


def test_software_check_separates_diagnosis_from_prediction():
    v = O.validate()
    assert v["pooled"]["PD_auditor_log"]["diagnoses"] == "yes"
    assert v["pooled"]["PD_auditor_retained"]["diagnoses"] == "no"
    assert v["pooled_estimates"]["diag_info_advantage_auditor"] > 0
