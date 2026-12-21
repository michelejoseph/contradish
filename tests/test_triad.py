from contradish import triad as X


def test_software_check_runs_and_splits_that_from_how_much():
    v = X.validate()
    p = v["pooled"]
    assert p["Q1_performance_high_while_potential_declines"] == "supported"
    assert p["Q2b_registers_how_much"] == "no" and p["Q2_assessment_fails_to_register_decline"] == "supported"
    assert "Q2a_registers_that" in p and "Q3b_free_log_count_detects_early" in p


def test_external_measures_use_no_future_knowledge():
    import inspect
    src = inspect.getsource(X.deleted_early) + inspect.getsource(X.audit)
    assert "kinds" not in src and "latent" not in src.lower().replace("latent facts", "")
