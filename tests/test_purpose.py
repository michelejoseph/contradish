import csv
import os
import tempfile

from contradish import purpose as PU


def test_design_is_balanced():
    v = PU.validate()
    assert v["pairs"] == 192 and v["tasks"] == 384 and v["participants"] == 24
    assert v["each_participant_one_task_per_cell"] and v["twins_written_by_different_people"]
    assert v["targeted_matches_profile"]


def test_conditions_and_fields():
    t = "x|0"
    assert "must include" not in PU.instruction("handoff", "free", t)
    tg = PU.instruction("handoff", "targeted", t)
    assert PU.FIELDS["consent"] in tg and PU.FIELDS["time"] in tg
    ct = PU.instruction("handoff", "control", t)
    assert ct.count("\n- ") == 2
    for task in ("a|0", "b|1", "c|0", "d|1"):
        m = PU.matched_fields("handoff", task)
        assert len(m) == 2 and not set(m) & set(PU.TARGETED["handoff"]) and set(m) <= set(PU.ASSIGNED)


def test_stand_ins_separate_purpose_from_substrate():
    s = PU.score([PU.simulate("purpose"), PU.simulate("substrate")], draws=200)
    assert s["stand-in:purpose"]["hypotheses"]["H1_rank_corr_purpose_profile"]["estimate"] > 0.3
    assert s["stand-in:substrate"]["hypotheses"]["H1_rank_corr_purpose_profile"]["estimate"] < 0


def test_packets_and_import_roundtrip():
    d = tempfile.mkdtemp()
    paths = PU.packets(os.path.join(d, "packets"))
    assert len(paths) == 24 and "Save my notes" in open(paths[0]).read()
    pairs, tasks = PU.design()
    mine = [tk for tk in tasks if tk["participant"] == "P01"]
    f = os.path.join(d, "responses_P01.csv")
    with open(f, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["participant", "task", "note"])
        for tk in mine:
            w.writerow(["P01", tk["task"], "a note"])
    st = PU.import_responses([f], os.path.join(d, "humans.json"), read_chat=lambda m: "A")
    assert len(st["rows"]) == 16


def test_human_scoring_roundtrip_and_agreement():
    d = tempfile.mkdtemp()
    sim = PU.simulate("purpose")
    sim["substrate"] = "sim"
    for r in sim["rows"].values():
        r["note"] = "a note"
    f = os.path.join(d, "sim.json")
    import json
    json.dump(sim, open(f, "w"))
    paths = PU.scoring_packets([f], os.path.join(d, "scoring"), scorers=4, double=0.2)
    assert len(paths) == 4 and "Save my answers" in open(paths[0]).read()
    key = json.load(open(os.path.join(d, "scoring", "key.json")))
    rows = []
    for iid, k in key.items():
        r = sim["rows"][k["task"]]
        rows.append(["S01", iid, r["gold"]])
    cf = os.path.join(d, "scores.csv")
    with open(cf, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["scorer", "item", "choice"])
        w.writerows(rows)
    hs = PU.import_scores([cf], os.path.join(d, "scoring", "key.json"), os.path.join(d, "hs.json"))
    assert len(hs) == len(sim["rows"])
    ag = PU.agreement([sim], hs)
    assert ag["items"] == len(sim["rows"])
    h = PU.with_human_scores(sim, hs)
    assert all(r["note_answer"] == r["gold"] for r in h["rows"].values())


def test_conceal_removes_condition_cues():
    note = "## Handoff\n- **Consent:** Mira agreed for herself.\n- Timing: until Friday.\nOther text here."
    c = PU.conceal(note)
    assert "Consent" not in c and "Timing" not in c and "#" not in c and "**" not in c and "-" not in c[:2]
    assert "Mira agreed for herself." in c and "until Friday." in c and "Other text here." in c


def test_replicates_merge_into_one_substrate():
    a, b = PU.simulate("purpose", seed=1), PU.simulate("purpose", seed=2)
    a["substrate"] = b["substrate"] = "model-x"
    s = PU.score([a, b], draws=50)
    assert s["substrates"] == ["model-x"] and s["model-x"]["pairs"] == 2 * 192


def test_human_prediction_and_calibration():
    hp = PU.human_predictions()
    assert set(hp["cells"]) == set(PU.TRANSFORMS)
    for t, v in hp["cells"].items():
        assert sorted(x["rank_within_purpose"] for k, x in v.items() if k != "content") == [1, 2, 3, 4, 5]
        assert v["consent"]["model_range"][0] <= v["consent"]["predicted_loss"] <= v["consent"]["model_range"][1]
    a = PU.simulate("purpose", seed=3)
    a["substrate"] = "humans"
    prof, shared = PU.profile_prediction()
    cm = PU.calibrated_mae(PU.pair_outcomes(a), prof)
    assert cm is not None and 0 <= cm <= 1


def test_switch_contrasts_ignore_lossiness():
    prof, _ = PU.profile_prediction()
    add = PU.additive_baseline(prof)
    assert len(PU.switch_contrasts(prof)) == 41
    assert PU.switch_contrasts(add) == []          # a lossiness-only model predicts no purpose-switch contrast


def test_kit_and_report():
    import json
    d = tempfile.mkdtemp()
    out = PU.kit(21, os.path.join(d, "kit"))
    assert os.path.exists(os.path.join(out, "packets", "packet_S21P01.html"))
    assert os.path.exists(os.path.join(out, "packets-free", "packet_S1021P01.html"))
    assert "sha256" in open(os.path.join(out, "README.md")).read()
    try:
        PU.kit(4, os.path.join(d, "bad"))
        assert False
    except ValueError:
        pass
    reg = PU.report("Lab X", os.path.join(d, "reg.json"), register=True, planned="2027-03-01")
    assert reg["kind"] == "test" and reg["registered_at"] < reg["run_at"]
    res = {"reader_model": {"humans": {"hypotheses": {
        "H1_rank_corr_purpose_profile": {"estimate": 0.2, "ci95": [-0.1, 0.5]},
        "S_within_purpose_rank_corr": {"estimate": 0.5, "ci95": [0.1, 0.8]},
        "S4_purpose_switch_sign_agreement": {"estimate": 0.7, "ci95": [0.55, 0.85]}}}}}
    rf = os.path.join(d, "res.json")
    json.dump(res, open(rf, "w"))
    ch = PU.report("Lab X", os.path.join(d, "ch.json"), result=rf)
    assert ch["kind"] == "against"
