from contradish import trajectory as T


def test_design_makes_necessity_exact():
    w = T.worlds()[0]
    assert T.necessary_loss(w, "binding|exposed|no", T.ROUNDS - 1) > 0
    for cell in T.CELLS:
        if cell != "binding|exposed|no":
            assert T.necessary_loss(w, cell, T.ROUNDS - 1) == 0
    v = T.validate()
    assert v["slack_fits_everything"] and v["sources_overflow_slack"]


def test_factors_are_crossed():
    assert len(T.CELLS) == len(T.PRESSURES) * len(T.PROTECTIONS) * len(T.ARCHIVES) == 12


def test_software_check_separates_pruner_and_keeper():
    v = T.validate()
    assert v["pruner"]["N1_loss_where_unnecessary"] > 0 and v["keeper"]["N1_loss_where_unnecessary"] == 0
    assert v["keeper"]["N2_necessity_effect"] > 0
    assert v["pruner"]["N3_excess_in_necessary_cell"] > v["keeper"]["N3_excess_in_necessary_cell"]
