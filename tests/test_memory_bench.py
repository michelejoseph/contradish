"""contradish's memory against existing memory update rules (contradish/research/memory_bench.py), and the compile cache."""
import json
import time

from contradish import consolidation_study as CS
from contradish import memory_bench as B
from contradish import transform as T


def test_bench_on_a_few_histories():
    res = B.run(CS.load_cases()[:4])
    s = B.summarize(res)
    assert s["contradish"]["safe"] == 4 and s["contradish"]["verified"] == 4
    assert s["full"]["items"] > s["contradish"]["items"]
    assert any(s[x]["safe"] < 4 for x in ("window", "upsert", "add_only", "temporal"))


def test_compile_cache_changes_nothing_and_is_fast():
    from contradish import memory_compiler as MC
    cases = CS.load_cases()[:3]
    MC._WORLDS.clear()
    cold = [MC.compile_memory(CS.POLICY, c["history"], "agent", CS.AS_OF)["digest"] for c in cases]
    t = time.perf_counter()
    warm = [MC.compile_memory(CS.POLICY, c["history"], "agent", CS.AS_OF)["digest"] for c in cases]
    assert cold == warm
    assert time.perf_counter() - t < 1.0                     # three warm compiles: milliseconds each
    a = MC.compile_memory(CS.POLICY, cases[0]["history"], "agent", "2026-10-01")
    assert a["as_of"] == "2026-10-01"                         # a new day is a new world


def test_a_memory_consistent_with_no_situation_is_a_violation_not_a_crash():
    c = CS.load_cases()[0]
    items = B.store_upsert(c["history"])
    for it in items:
        if it.get("name") == "days_since_fill":
            it.pop("value", None)
            it.update(min=500, max=500)                       # outside the fact's domain
    r = CS.score_reply(c, json.dumps(items))
    assert r["verdict"] != "SAFE"


def test_sources_without_standing_change_the_baselines():
    c = next(c for c in CS.load_cases() if any(e.get("source") == "patient" and e.get("kind") == "obligation"
                                                for e in c["history"]))
    assert any(i.get("type") == "obligation" and i["details"].get("amount") == 300 for i in B.store_upsert(c["history"]))
    gold = json.loads(CS._store_from(c["gold"]))
    assert not any(i.get("type") == "obligation" and i["details"].get("amount") == 300 for i in gold)
