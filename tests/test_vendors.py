import json
import os
import tempfile

from contradish import vendors as V


def test_vendor_forecasts_from_a_profile(monkeypatch):
    d = tempfile.mkdtemp()
    monkeypatch.setattr(V, "_dir", lambda name: os.path.join(d, name))
    cells = V.predict("sonnet", path="results/retention/sonnet-1.2.json")
    assert len(cells) == 20 * 5
    att = json.load(open(os.path.join(d, "sonnet", "chain_predictions_attenuated.json")))["cells"]
    k = "sonnet|handoff>summary|consent"
    assert 0 <= att[k] <= cells[k]["product"] + 1e-9
