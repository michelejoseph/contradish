import json
import os
import tempfile

from contradish import foresight as FS


def test_forecast_uses_only_pre_run_quantities_and_flags_defaults():
    f = FS.forecast()
    assert len(f["cells"]) == 3 * 4 * 5
    for key, c in f["cells"].items():
        assert abs(c["p_silent_semantic"] - c["p_lost"] * c["silent_given_lost_semantic"]) < 1e-3
        assert c["default_bearing"] == FS.DEFAULT_BEARING[key.split("|")[2]]


def test_score_detects_default_bearing_concentration():
    d = tempfile.mkdtemp()
    fp = os.path.join(d, "f.json")
    json.dump(FS.forecast(), open(fp, "w"))
    from contradish import retention as R
    pairs = R.generate(2, 4)
    rows = {}
    for p in pairs:
        for j, tw in enumerate(p["twins"]):
            rows["%s|%d|ceiling" % (p["id"], j)] = {"pair": p["id"], "twin": j, "arm": "ceiling", "kind": p["kind"],
                                                     "answer": tw["gold"], "gold": tw["gold"]}
            for arm in FS.PURPOSES:
                wrong = next(o for o in p["options"] if o not in (tw["gold"], R.DONT))
                ans = wrong if p["kind"] in ("time", "consent") else R.DONT
                rows["%s|%d|%s" % (p["id"], j, arm)] = {"pair": p["id"], "twin": j, "arm": arm, "kind": p["kind"],
                                                        "answer": ans, "gold": tw["gold"]}
    rp = os.path.join(d, "anthropic-claude-sonnet.json")
    json.dump({"compressor": "anthropic:claude-sonnet-5-5", "rows": rows}, open(rp, "w"))
    s = FS.score(fp, [rp], draws=50)
    assert s["measures"]["E1_silent_given_lost_default_minus_other"]["estimate"] == 1.0
    assert s["silent_rate_by_distinction"]["time"] == 1.0 and s["silent_rate_by_distinction"]["order"] == 0.0


def test_auc():
    assert FS.auc([0.9, 0.8, 0.1], [True, True, False]) == 1.0
    assert FS.auc([0.1, 0.9], [True, False]) == 0.0
