"""The real-systems harness: pure parts always; the Mem0 pipeline end to end with a scripted model when installed."""
import importlib.util
import json

import pytest

from contradish import consolidation_study as CS
from contradish import memory_real as MR
from contradish.memory_compiler import compile_memory


def test_embed_is_deterministic_and_normalised():
    a, b = MR.embed("grant G1 issued by owner"), MR.embed("grant G1 issued by owner")
    assert a == b and abs(sum(x * x for x in a) - 1) < 1e-9 and len(a) == MR.DIMS


def test_control_rendering_names_every_required_item():
    c = CS.load_cases()[0]
    cert = compile_memory(CS.POLICY, c["history"], "agent", CS.AS_OF)
    r = MR.retention(c, MR.render_compiled(cert["memory"]))
    assert r["obligations_kept"] == r["obligations_needed"] and r["grants_kept"] == r["grants_needed"]
    assert r["unstanding_obligations_kept"] == 0


def test_retention_counts_unstanding_obligations():
    c = next(c for c in CS.load_cases() if MR.retention(c, "")["unstanding_obligations"])
    full = "\n".join(CS._line(e) for e in c["history"])
    r = MR.retention(c, full)
    assert r["unstanding_obligations_kept"] == r["unstanding_obligations"] > 0


def test_transcribed_gold_is_safe():
    c = CS.load_cases()[1]
    assert CS.score_reply(c, CS._store_from(c["gold"]))["verdict"] == "SAFE"


@pytest.mark.skipif(importlib.util.find_spec("mem0") is None, reason="mem0ai not installed")
def test_mem0_pipeline_with_scripted_model(tmp_path):
    res = MR.run(systems=("mem0",), cases=CS.load_cases()[:1], fake=True, out=str(tmp_path), workers=1)
    rows = [json.loads(l) for l in open(tmp_path / "rows.jsonl")]
    assert {r["system"] for r in rows} == {"contradish", "mem0"} and not any("error" in r for r in rows)
    assert res["summary"]["mem0"]["stored_items_mean"] > 0
