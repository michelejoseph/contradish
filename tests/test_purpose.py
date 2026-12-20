import csv
import os
import tempfile

from contradish import purpose as PU


def test_design_is_balanced():
    v = PU.validate()
    assert v["pairs"] == 144 and v["tasks"] == 288 and v["participants"] == 24
    assert v["each_participant_one_task_per_cell"] and v["twins_written_by_different_people"]
    assert v["targeted_matches_profile"]


def test_conditions_and_fields():
    t = "x|0"
    assert "must include" not in PU.instruction("handoff", "free", t)
    tg = PU.instruction("handoff", "targeted", t)
    assert PU.FIELDS["consent"] in tg and PU.FIELDS["time"] in tg
    ct = PU.instruction("handoff", "control", t)
    assert ct.count("\n- ") == 2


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
    assert len(st["rows"]) == 12
