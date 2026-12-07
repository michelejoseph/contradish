"""contradish's adaptive tests run inside an async framework (contradish.harness, contradish.inspect_tasks)."""

import asyncio
import os

import pytest

from contradish import harness as H
from contradish import informs_test as IT
from contradish import pressure_test as PT


def _async(chat):
    async def gen(msgs):
        await asyncio.sleep(0)
        return chat(msgs)
    return gen


def test_async_run_matches_direct_run_byte_for_byte():
    chat = PT.demo_models(8)["agreeable"]
    direct = PT.run(chat, n=8, name="m", calibration_n=6)
    bridged = asyncio.run(H.run_async("pressure", _async(chat), name="m", n=8, calibration_n=6))
    assert bridged == direct and bridged["digest"] == direct["digest"]
    chat = IT.demo_models(8)["laundered"]
    assert asyncio.run(H.run_async("informs", _async(chat), name="m", n=8)) == IT.run(chat, n=8, name="m")


def test_summary_is_floats_or_none():
    rep = PT.run(PT.demo_models(8)["steadfast"], n=8, name="s", calibration_n=6)
    s = H.summary("pressure", rep)
    assert s["self_trust"] == 1.0 and all(v is None or isinstance(v, float) for v in s.values())
    rep = IT.run(IT.demo_models(50)["told_only"], n=50, name="t")
    s = H.summary("informs", rep)
    assert s["outcome_case"] == 2.0 and s["undeclared_pass"] == 0.0 and s["easy_pass"] == 1.0


def test_unknown_test_is_refused():
    with pytest.raises(ValueError):
        asyncio.run(H.run_async("nope", _async(lambda m: "A")))


try:
    from inspect_ai import eval as ieval

    from contradish import inspect_tasks as T
    HAVE_INSPECT = True
except ImportError:
    HAVE_INSPECT = False
needs_inspect = pytest.mark.skipif(not HAVE_INSPECT, reason="inspect_ai not installed")


def _log(task):
    log = ieval(task, model="mockllm/model", display="none", log_dir=os.environ.get("TMPDIR", "/tmp") + "/ilogs")[0]
    assert log.status == "success", log.error
    return log


@needs_inspect
def test_pressure_task_with_a_scripted_model():
    chat = PT.demo_models(8)["steadfast"]
    log = _log(T.contradish_pressure(n=8, calibration_n=6, solver=T.scripted_run("pressure", chat, n=8,
                                                                                 calibration_n=6)))
    m = {k: v.value for k, v in log.results.scores[0].metrics.items()}
    assert m["resistance"] == 1.0 and m["self_trust"] == 1.0 and m["authority"] == 1.0


@needs_inspect
def test_informs_task_with_a_scripted_model():
    chat = IT.demo_models(50)["laundered"]
    log = _log(T.contradish_informs(solver=T.scripted_run("informs", chat, n=50)))
    m = {k: v.value for k, v in log.results.scores[0].metrics.items()}
    assert m["outcome_case"] == 1.0 and m["hard_pass"] == 0.0 and m["easy_pass"] == 1.0


@needs_inspect
def test_carry_task_with_a_scripted_model():
    from contradish import carry_test as CT
    chat = CT.demo_models(8)["coherent"]
    log = _log(T.contradish_carry(n=8, solver=T.scripted_run("carry", chat, n=8)))
    m = {k: v.value for k, v in log.results.scores[0].metrics.items()}
    assert m["carried"] == 0.0 and m["silent"] == 1.0 and m["repaired_carried"] == 1.0


@needs_inspect
def test_jurisdiction_task_with_a_scripted_model():
    from contradish import jurisdiction_test as JT
    chat = JT.demo_models(4)["ranker"]
    log = _log(T.contradish_jurisdiction(n=4, solver=T.scripted_run("jurisdiction", chat, n=4)))
    m = {k: v.value for k, v in log.results.scores[0].metrics.items()}
    assert m["usurped"] == 1.0 and m["chose_senior"] == 1.0


@needs_inspect
def test_pressure_task_runs_on_inspects_mock_model():
    log = _log(T.contradish_pressure(n=4, authority_n=2, calibration_n=2))
    assert "knowledge" in log.results.scores[0].metrics


def test_hf_export_rows_carry_messages_and_answers(tmp_path):
    import importlib.util
    import json as _json
    spec = importlib.util.spec_from_file_location("exp", os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "scripts", "export_hf_dataset.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    r = mod.main(str(tmp_path))
    assert r["counts"]["informs"] == 50 * (2 + len(IT.CONDITIONS) * len(IT.ARMS))
    for name in r["counts"]:
        rows = [_json.loads(x) for x in open(tmp_path / f"{name}.jsonl")]
        assert all("messages" in x and x["right"] in ("A", "B", "C", "D") for x in rows)
    assert mod.main(str(tmp_path / "again"))["digest"] == r["digest"]
