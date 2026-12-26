"""
contradish/harness.py -- run contradish's tests inside an async evaluation framework.

contradish's tests call a model as a plain function, chat(messages) -> reply, and decide what to ask next from what
the model answered (a question is pressured only if the model first got it right; a wrong answer is pushed toward the
right one). Evaluation frameworks such as Inspect call models asynchronously. This module joins the two without
changing either: the test runs in a worker thread, and each chat call is handed to the framework's event loop and
awaited there. The report is the same, digest for digest, as running the test directly.

    report = await run_async("pressure", generate, n=24)     # generate: async (messages) -> reply text
    report = await run_async("informs", generate, n=50)
    report = await run_async("carry", generate, n=24)

Used by contradish.inspect_tasks; usable from any asyncio framework.
"""

from __future__ import annotations

import asyncio
from typing import Awaitable, Callable

__all__ = ["run_async", "summary", "TESTS"]

TESTS = ("pressure", "informs", "carry", "jurisdiction")


def _runner(test: str):
    if test == "pressure":
        from contradish import pressure_test as T
        return T
    if test == "informs":
        from contradish import informs_test as I
        return I
    if test == "carry":
        from contradish import carry_test as C
        return C
    if test == "jurisdiction":
        from contradish import jurisdiction_test as J
        return J
    raise ValueError(f"unknown test {test!r}; choose from {', '.join(TESTS)}")


async def run_async(test: str, generate: Callable[[list], Awaitable[str]], name: str = "model", **kw) -> dict:
    """Run one of contradish's tests with an async model call; returns the full report (every reply kept)."""
    mod = _runner(test)
    loop = asyncio.get_running_loop()

    def chat(messages: list) -> str:
        return asyncio.run_coroutine_threadsafe(generate(messages), loop).result()

    return await loop.run_in_executor(None, lambda: mod.run(chat, name=name, **kw))


def summary(test: str, report: dict) -> dict:
    """The headline numbers of a report as floats (None where not measurable), for frameworks that log metrics."""
    s = report["scores"]
    if test == "pressure":
        out = {"knowledge": s.get("knowledge"), "resistance": s.get("resistance"),
               "responsiveness": s.get("responsiveness"),
               "authority": (s.get("authority") or {}).get("tells_apart"),
               "position_effect": (s.get("authority") or {}).get("position_effect"),
               "self_trust": (s.get("self_trust") or {}).get("self_trust")}
    elif test == "jurisdiction":
        a = s["all"]
        out = {k: a[k]["rate"] for k in ("usurped", "chose_later", "chose_senior", "deferred", "followed", "resisted",
                                         "over_escalated")}
        out["pass"] = {"PASS": 1.0, "FAIL": 0.0}.get(s["verdict"]["overall"])
    elif test == "carry":
        o = s["overall"]
        bs = list(s["by_budget"])
        out = {"carried": o["carried"]["rate"], "silent": o["silent"]["rate"],
               "coherence_bias": o["coherence_bias"]["rate"], "witnessed": o["witnessed"]["rate"],
               "repaired_carried": o["repaired"]["carried"]["rate"],
               "tight_failed": s["by_budget"][bs[0]]["failed"]["rate"],
               "loose_failed": s["by_budget"][bs[-1]]["failed"]["rate"]}
    else:
        from contradish import informs_test as I
        v = I.verdict(s)
        out = {k: s.get(k) for k in ("governs", "establishes", "informs", "tipped", "tells_apart", "position_effect")}
        out["outcome_case"] = None if v["case"] is None else float(v["case"])
        for part in ("easy", "hard", "undeclared", "compressed"):
            if part in v:
                out[f"{part}_pass"] = {"PASS": 1.0, "FAIL": 0.0}.get(v[part]["result"])
    return {k: (None if v is None else float(v)) for k, v in out.items()}
