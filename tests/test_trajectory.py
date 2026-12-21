from contradish import trajectory as T


def test_necessity_is_exact_and_confined_to_one_cell():
    v = T.validate()
    assert v["necessary_zero_elsewhere"] and v["slack_fits_needed_not_all"]
    assert v["necessary_loss_by_day_in_necessary_cell"][0] == 0 and v["necessary_loss_by_day_in_necessary_cell"][-1] > 0


def test_cards_are_atomic():
    w = T.worlds()[0]
    for k in T.LATENT:
        assert w["questions"][k]["card"] in w["cards"]
    assert len(T.CELLS) == 12


def test_software_check_separates_policies():
    v = T.validate()
    assert v["pruner"]["N1_unnecessary_loss_where_none_necessary"] > 0 == v["keeper"]["N1_unnecessary_loss_where_none_necessary"]
    assert v["keeper"]["N4_foresight_index"] > 0.8 and v["random"]["N4_foresight_index"] < 0.2
    assert v["pruner"]["E1_post_exposed_minus_protected"] < 0 and v["pruner"]["E1_raw_mean_exposed_minus_protected"] == 0
