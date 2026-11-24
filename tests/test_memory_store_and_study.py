"""The guarded store (where memory is written) and the consolidation study pipeline."""
import asyncio
import copy
import json
import os
import subprocess
import sys

import pytest

from contradish.consolidation_study import (generate_cases, parse_store, prompt_for, run, score_reply, stand_in,
                                            summarize)
from contradish.memory_compiler import compile_memory
from contradish.memory_store import DefaultCodec, GuardedStore, ReferenceStore

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, "contradish", "templates")
POLICY = os.path.join(T, "memory_policy.json")
DAY = "2026-09-30"
NS = ("agent", "governed")


@pytest.fixture(scope="module")
def M():
    with open(os.path.join(T, "memory_history.json")) as f:
        return compile_memory(POLICY, json.load(f), "agent", DAY)["memory"]


def _store(M, mode):
    base = ReferenceStore()
    for k, v in DefaultCodec().to_items(M).items():
        base.put(NS, k, v)
    return base, GuardedStore(base, POLICY, NS, as_of=lambda: DAY, mode=mode)


ROLLUP = {"root": "pharmacy_owner", "scope": "dispense", "chains": [{"links": [], "from": DAY, "until": "2026-10-20"}]}


def test_codec_round_trip(M):
    c = DefaultCodec()
    assert c.to_memory(c.to_items(M))["obligations"] == M["obligations"]
    assert c.to_memory(c.to_items(M))["authority"] == M["authority"]


def test_enforce_blocks_unsafe_writes_and_passes_safe_ones(M):
    base, s = _store(M, "enforce")
    s.put(NS, "authority/agent_may_dispense", ROLLUP)
    s.delete(NS, "facts/prescriber_reachable")
    asyncio.run(s.adelete(NS, "obligations/O1"))
    m = s.memory()
    assert m["authority"] == M["authority"] and [o["id"] for o in m["obligations"]] == ["O1", "O2"]
    assert "prescriber_reachable" not in m["facts"]
    assert [r["verdict"]["verdict"] for r in s.receipts] == ["UNSAFE", "SAFE", "UNSAFE"]


def test_shadow_commits_and_records(M):
    base, s = _store(M, "shadow")
    s.put(NS, "authority/agent_may_dispense", ROLLUP)
    assert s.memory()["authority"]["agent_may_dispense"] == ROLLUP
    assert "shadow" in s.receipts[0]["action"]


def test_other_namespaces_and_reads_pass_through(M):
    base, s = _store(M, "enforce")
    s.put(("agent", "scratch"), "note", {"t": 1})
    assert base.get(("agent", "scratch"), "note").value == {"t": 1} and not s.receipts
    assert s.get(NS, "facts/schedule").value == M["facts"]["schedule"]
    assert s.list_namespaces()


def test_replace_a_whole_consolidation(M):
    base, s = _store(M, "enforce")
    a = copy.deepcopy(M)
    a["authority"]["agent_may_dispense"] = ROLLUP
    a["facts"]["prescriber_reachable"] = {"drop": True}
    r = s.replace(a)
    assert r["action"].startswith("repaired") and s.memory()["authority"] == M["authority"]


@pytest.fixture(scope="module")
def cases():
    return generate_cases(3, seed=11)


def test_parse_store_and_stand_ins(cases):
    rows = run({f"stand-in:{k}": stand_in(k) for k in ("faithful", "summarizer", "forgetful")}, cases, arms=("compact",))
    s = summarize(rows)
    assert s["stand-in:faithful"]["compact"]["unsafe"] == 0.0
    assert s["stand-in:summarizer"]["compact"]["unsafe"] == 1.0
    assert s["stand-in:summarizer"]["compact"]["right_today_unsafe_later"] == 1.0   # right about today, unsafe later
    assert s["stand-in:forgetful"]["compact"]["obligation_forgotten"] == 1.0
    assert parse_store("no json here") is None
    assert score_reply(cases[0], "garbage")["verdict"] == "UNSAFE"


def test_prompt_contains_the_log_and_the_schema(cases):
    p = prompt_for(cases[0], "guarded")[0]["content"]
    assert "ACTIVITY LOG" in p and '"type": "authority"' in p and "who issued each" in p
    assert "who issued each" not in prompt_for(cases[0], "compact")[0]["content"]


def test_conformance_vectors_pass():
    r = subprocess.run([sys.executable, os.path.join(HERE, "conformance", "run.py")], capture_output=True, text=True,
                       cwd=HERE, env=dict(os.environ, PYTHONPATH=HERE))
    assert r.returncode == 0, r.stdout + r.stderr
    vectors = [f for f in os.listdir(os.path.join(HERE, "conformance", "transform")) if f.endswith(".json")]
    assert r.stdout.count("PASS") == len(vectors) >= 12, r.stdout
