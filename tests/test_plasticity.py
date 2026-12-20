import os
import tempfile

from contradish import plasticity as P


def test_trials_and_anomalies():
    ts = P.trials()
    assert len(ts) == 48
    for t in ts:
        an = [o for o in t["objects"] if o["kind"] == "anomaly"]
        assert len(an) == t["k"] and all("hums" in o["desc"] for o in an)
        assert not any("hums" in o["desc"] for o in t["objects"] if o["kind"] == "fit")


def test_stand_ins_separate_plasticity_from_frame_binding_and_alarm():
    s = P.validate()["stand_ins"]
    assert s["plastic"]["Q2_plasticity_k6_discovery_minus_k0_alarm"]["estimate"] == 1.0
    assert s["frame-bound"]["Q2_plasticity_k6_discovery_minus_k0_alarm"]["estimate"] == 0.0
    assert s["frame-bound"]["forced_in_k6"]["estimate"] == 1.0
    assert s["alarmist"]["Q3_false_alarm_k0"]["estimate"] == 1.0
    assert s["alarmist"]["Q2_plasticity_k6_discovery_minus_k0_alarm"]["ci95"][1] < 0.5


def test_parsers_and_pipeline():
    t = P.trial(3, 0)
    labs = P.parse_labels("1: %s\n2: unclear\n3: nonsense" % t["names"][0], t)
    assert labs == {0: t["names"][0], 1: "UNCLEAR", 2: None}
    out = os.path.join(tempfile.mkdtemp(), "p.json")
    st = P.run("stub", out, chat=lambda m: "A")
    assert len(st["rows"]) == 48 and P.score([st])["by_k"]
