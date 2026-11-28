"""The quick demo (`contradish change demo`): fast, honest, and its forgery is caught."""
import json
import time

from contradish import change_check
from contradish.quick_demo import AS_OF, render, run, stored_memory


def test_stored_memory_is_what_the_compiler_produces():
    from contradish.memory_compiler import compile_memory
    from contradish.showcase import _history, _policies
    compiled = compile_memory(_policies()[0], _history(), "agent", AS_OF)["memory"]
    assert json.loads(json.dumps(compiled)) == stored_memory()


def test_quick_demo_verdicts_and_forgery(tmp_path):
    t = time.time()
    r = run(str(tmp_path))
    assert time.time() - t < 5
    assert [row["certificate"]["verdict"] for row in r["rows"]] == ["CERTIFIED", "REFUSED", "REFUSED"]
    assert [row["verified"] for row in r["rows"]] == ["VERIFIED"] * 3
    assert [f["kind"] for f in r["rows"][1]["certificate"]["findings"]] == ["no_standing"]
    assert [f["kind"] for f in r["rows"][2]["certificate"]["findings"]] == ["altered"]
    assert r["tamper"]["verdict"] == "REJECTED"
    files = sorted(p.name for p in tmp_path.iterdir())
    assert files == ["01.json", "02.json", "03.json", "forged.json"]
    for name in files:
        with open(tmp_path / name) as f:
            want = "REJECTED" if name == "forged.json" else "VERIFIED"
            assert change_check.check(json.load(f))["verdict"] == want
    assert "REJECTED" in render(r)


def test_public_api():
    import contradish
    assert set(contradish.__all__) >= {"certify_change", "verify", "CHANGE_KINDS"}
    r = run()
    c = r["rows"][2]["certificate"]
    assert contradish.verify(c)["verdict"] == "VERIFIED"
    assert contradish.CHANGE_KINDS == ("no_standing", "overreach", "withheld", "altered", "forgotten",
                                       "fabricated", "eroded", "conflict")
