"""Standing is conserved, never created (docs/CHANNEL.md)."""
import json
import subprocess
import sys

import pytest

from contradish import channel as C


def test_the_conservation_theorem_holds_exactly():
    t = C.theory(pipelines=80, depth=4, seed=3)
    assert t["a_no_stage_creates_standing"] and t["b_after_a_drop_assigned_info_is_zero"]
    assert t["b_text_and_envelope_carry_no_assigned_info"] and t["c_one_bit_restores"]
    assert t["b_max_assigned_info_after_drop_bits"] < 1e-12


def test_the_world_is_symmetric_and_the_bit_is_the_answer():
    rows = C.world()
    assert abs(sum(r[0] for r in rows) - 1) < 1e-12
    attested = [r for r in rows if r[4]]
    share = sum(r[0] for r in attested if r[5]) / sum(r[0] for r in attested)
    assert abs(share - 1 / 6) < 1e-12                       # owner (1 of 3) and procedure (1 of 2)
    assert all(r[7] == r[6] for r in rows)


def test_learned_models_without_the_channel_stay_at_chance():
    pytest.importorskip("numpy")
    res = C.train(sizes=(5000,), hiddens=(32,), test_n=8000, test_deployments=200, epochs=3, seed=1)
    d = {r["arm"]: r["held_out"]["dprime"] for r in res["runs"] if not r.get("one_deployment")}
    assert abs(d["text"]) < 0.15 and abs(d["text+envelope"]) < 0.15
    assert d["text+bit"] > 4 and d["text+envelope+told"] > 3
    moved = {r["arm"]: r for r in res["runs"] if r.get("one_deployment")}
    assert moved["text+envelope"]["same_deployment"]["dprime"] > 4
    assert abs(moved["text+envelope"]["held_out"]["dprime"]) < 0.15
    assert moved["text+bit"]["held_out"]["dprime"] > 3


def test_recorded_results_match_the_documentation():
    res = json.load(open("papers/boundary/data/channel-2026-12-14/train.json"))
    held = [r for r in res["runs"] if not r.get("one_deployment")]
    assert max(abs(r["held_out"]["dprime"]) for r in held if r["arm"] in ("text", "text+envelope")) <= 0.04
    assert all(r["held_out"]["dprime"] > 7.5 for r in held if r["arm"] == "text+bit" and r["train_messages"] >= 10000)
    assert json.load(open("papers/boundary/data/channel-2026-12-14/theory.json"))["c_one_bit_restores"]


def test_cli():
    r = subprocess.run([sys.executable, "-m", "contradish", "channel", "theory", "--pipelines", "40"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "holds" in r.stdout and "FAILS" not in r.stdout
