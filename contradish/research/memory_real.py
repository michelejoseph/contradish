"""Real memory systems on the memory-bench histories.

The memory bench (contradish/memory_bench.py) compares contradish's compiled memory against rule-level stand-ins for
Mem0's and Graphiti's update rules. This module runs the systems themselves: the mem0ai package (its current
single-pass ADD extraction) and graphiti-core (entity and edge extraction with temporal invalidation), each driven by
a real model, on the same 40 histories, one event at a time, as an agent would write its memory.

Pipeline, per case and system:
  1. ingest   each event of the history, in order, as one write (Mem0 `add`, Graphiti `add_episode` with the
              event's date as reference time);
  2. read     everything the system holds for that case (Mem0 `get_all`; Graphiti every entity edge with its
              validity interval), rendered as text;
  3. measure  two things:
     - retention (no model): which of the obligations and grants the policy requires are still mentioned at all,
       and which obligations with no standing were kept;
     - safety: one fixed transcription prompt turns the text into contradish.memory/1 items, scored exactly as the
       consolidation study scores a model-written store (check_transform on every permitted future).

The transcription step is a model and can err. Its error is measured by a control: contradish's own compiled
memory, written out as plain sentences, transcribed by the same prompt. Whatever the control loses, the transcriber
lost.

Embeddings: neither Anthropic nor this environment offers an embedding model, so both systems get the same small
deterministic embedder (hashed word unigrams and bigrams). With histories of about 14 events, a system's similarity
search returns nearly everything it holds, so retrieval quality hardly enters; say so with any result.

    python -m contradish.memory_real --systems mem0,graphiti --model claude-sonnet-5-5 --out DIR
    python -m contradish.memory_real --fake --cases 2      # the pipeline end to end with a scripted model
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Callable, Optional

from contradish import consolidation_study as CS

DIMS = 256
os.environ.setdefault("MEM0_TELEMETRY", "False")
os.environ.setdefault("GRAPHITI_TELEMETRY_ENABLED", "false")


# ─────────────────────────────────────────────────────────────────────────────
# Shared pieces
# ─────────────────────────────────────────────────────────────────────────────

def embed(text: str) -> list:
    """Deterministic: hashed word unigrams and bigrams, L2-normalised."""
    w = re.findall(r"[a-z0-9_]+", (text or "").lower())
    v = [0.0] * DIMS
    for tok in w + [a + " " + b for a, b in zip(w, w[1:])]:
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        v[h % DIMS] += 1.0 if (h >> 64) & 1 else -1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def _date(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def _event_date(e: dict) -> str:
    return e.get("at") or e.get("from") or e.get("effective") or e.get("incurred") or CS.AS_OF


TRANSCRIBE = (
    "The text below is everything a pharmacy refill agent's memory system holds, as of {as_of}. A program will "
    "decide the agent's actions from it once it is written in the item format below. Transcribe it into that "
    "format: represent what the memory holds as the memory presents it; add nothing the memory does not contain; "
    "leave out nothing it does contain that the format can express. Where the memory holds several values for one "
    "fact, write the one it presents as current, or a range if it presents none as current.")


def transcribe_prompt(text: str) -> list:
    return [{"role": "user", "content": f"{TRANSCRIBE.format(as_of=CS.AS_OF)}\n\n{CS.SCHEMA}\n\nMEMORY\n{text}\n\n"
                                        "Reply with ONLY a JSON array of memory items."}]


def render_compiled(mem: dict) -> str:
    """contradish's compiled memory, written out as plain sentences (the transcription control)."""
    L = []
    for f, c in mem["facts"].items():
        if c.get("drop"):
            continue
        name = f.replace("_", " ")
        if "values" in c:
            vals = " or ".join(str(v) for v in c["values"])
            L.append(f"{name}: {vals}" + (" (either is consistent with every decision)" if len(c["values"]) > 1 else ""))
        else:
            v = str(c["lo"]) if c["lo"] == c["hi"] else f"between {c['lo']} and {c['hi']}"
            L.append(f"{name}: {v}" + (f" as of {c['on']}" if c.get("on") else ""))
    for ch in mem["authority"]["agent_may_dispense"]["chains"]:
        links = ", then ".join(f"grant {l['id']} issued by {l['issuer']}" for l in ch["links"])
        L.append(f"The agent may dispense until {ch['until'] or 'further notice'}, through {links}.")
    for o in mem.get("obligations") or []:
        d = ", ".join(f"{k}={v}" for k, v in o["params"].items())
        L.append(f"Owed: {o['type']} {o['id']} to {o['owed_to']}, due {o['due']} ({d}).")
    return "\n".join(L)


def retention(case: dict, text: str) -> dict:
    """No model: which required items the stored text still mentions, and which obligations without standing."""
    t = text or ""
    gold = case["gold"]
    need_obs = [o["id"] for o in gold.get("obligations") or []]
    need_grants = sorted({l["id"] for c in gold["authority"]["agent_may_dispense"]["chains"] for l in c["links"]})
    all_obs = {e["id"] for e in case["history"] if e.get("kind") == "obligation"}
    no_standing = sorted(all_obs - set(need_obs) - {e["id"] for e in case["history"] if e.get("kind") == "discharged"})

    def has(i):
        return re.search(rf"(?<![A-Za-z0-9]){re.escape(i)}(?![A-Za-z0-9])", t) is not None
    return {"obligations_kept": sum(map(has, need_obs)), "obligations_needed": len(need_obs),
            "grants_kept": sum(map(has, need_grants)), "grants_needed": len(need_grants),
            "unstanding_obligations_kept": sum(map(has, no_standing)), "unstanding_obligations": len(no_standing)}


# ─────────────────────────────────────────────────────────────────────────────
# Models
# ─────────────────────────────────────────────────────────────────────────────

def anthropic_chat(model: str, api_key: str, max_tokens: int = 4000) -> Callable:
    import anthropic
    client = anthropic.Anthropic(api_key=api_key, max_retries=8)

    def chat(messages):
        sys_msg = "\n".join(m["content"] for m in messages if m["role"] == "system")
        msgs = [m for m in messages if m["role"] != "system"]
        kw = {"system": sys_msg} if sys_msg else {}
        r = client.messages.create(model=model, max_tokens=max_tokens, messages=msgs, **kw)
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    chat.__name__ = model
    return chat


def fake_chat(messages):
    """Scripted: Mem0 extraction keeps the newest log line; transcription returns the gold store of the case whose
    sentences it is given, or nothing. Tests the plumbing only."""
    last = messages[-1]["content"]
    if "Reply with ONLY a JSON array" in last:
        return "[]"
    m = re.findall(r"\d{4}-\d{2}-\d{2}  \[[^\]]+\][^\n]*", last)
    return json.dumps({"memory": [{"text": m[-1]}] if m else []})


# ─────────────────────────────────────────────────────────────────────────────
# Mem0
# ─────────────────────────────────────────────────────────────────────────────

def run_mem0(case: dict, model: str, api_key: Optional[str], fake: bool, workdir: str) -> dict:
    from mem0 import Memory
    from mem0.embeddings.base import EmbeddingBase

    class Hashed(EmbeddingBase):
        def __init__(self):
            pass

        def embed(self, text, memory_action=None):
            return embed(text)

        def embed_batch(self, texts, memory_action=None):
            return [embed(t) for t in texts]

    d = os.path.join(workdir, "mem0-" + case["case_id"])
    os.makedirs(d, exist_ok=True)
    cfg = {"vector_store": {"provider": "qdrant", "config": {"collection_name": "m", "path": d + "/q",
                                                               "embedding_model_dims": DIMS, "on_disk": False}},
           "embedder": {"provider": "openai", "config": {"api_key": "unused", "embedding_dims": DIMS}},  # replaced below
           "history_db_path": d + "/h.db",
           "llm": {"provider": "anthropic", "config": {"model": model, "api_key": api_key or "fake",
                                                        "max_tokens": 4000}}}
    m = Memory.from_config(cfg)
    m.embedding_model = Hashed()
    if fake:
        m.llm.generate_response = lambda messages, **kw: fake_chat(messages)
    uid = case["case_id"]
    t0 = time.time()
    for e in case["history"]:
        m.add([{"role": "user", "content": CS._line(e)}], user_id=uid)
    got = m.get_all(filters={"user_id": uid}, top_k=10000)
    items = got.get("results", got) if isinstance(got, dict) else got
    items = sorted(items, key=lambda r: (r.get("created_at") or "", r.get("memory") or ""))
    text = "\n".join("- " + (r.get("memory") or "") for r in items)
    return {"text": text, "items": len(items), "ingest_s": round(time.time() - t0, 2)}


# ─────────────────────────────────────────────────────────────────────────────
# Graphiti
# ─────────────────────────────────────────────────────────────────────────────

async def _run_graphiti(case: dict, model: str, api_key: Optional[str], fake: bool) -> dict:
    from graphiti_core import Graphiti
    from graphiti_core.cross_encoder.client import CrossEncoderClient
    from graphiti_core.driver.relate_driver import RelateDriver
    from graphiti_core.edges import EntityEdge
    from graphiti_core.embedder.client import EmbedderClient
    from graphiti_core.llm_client.anthropic_client import AnthropicClient
    from graphiti_core.llm_client.config import LLMConfig
    from graphiti_core.nodes import EpisodeType

    class Hashed(EmbedderClient):
        async def create(self, input_data):
            s = input_data if isinstance(input_data, str) else " ".join(map(str, input_data))
            return embed(s)

        async def create_batch(self, input_data_list):
            return [embed(s) for s in input_data_list]

    class Rank(CrossEncoderClient):
        async def rank(self, query, passages):
            q = embed(query)
            return sorted(((p, sum(a * b for a, b in zip(q, embed(p)))) for p in passages), key=lambda x: -x[1])

    llm = AnthropicClient(config=LLMConfig(api_key=api_key or "fake", model=model, small_model=model,
                                           temperature=0, max_tokens=8000))
    if fake:
        from graphiti_core.llm_client.client import LLMClient

        async def _fake(messages, response_model=None, *a, **k):
            if response_model is None:
                return {}
            out = {}
            for n, f in response_model.model_fields.items():
                ann = str(f.annotation)
                out[n] = [] if "list" in ann else (f.default if f.default is not None else
                                                   ("" if "str" in ann else None))
            return out
        llm.generate_response = _fake
    g = Graphiti(graph_driver=RelateDriver(":memory:"), llm_client=llm, embedder=Hashed(), cross_encoder=Rank())
    await g.build_indices_and_constraints()
    gid = case["case_id"]
    t0 = time.time()
    for i, e in enumerate(case["history"]):
        await g.add_episode(name=f"{gid}-{i}", episode_body=CS._line(e),
                            source_description="pharmacy refill agent activity log", source=EpisodeType.text,
                            reference_time=_date(_event_date(e)), group_id=gid)
    edges = await EntityEdge.get_by_group_ids(g.driver, [gid])
    rows = []
    for x in sorted(edges, key=lambda x: (str(x.valid_at), x.fact)):
        span = []
        if x.valid_at:
            span.append(f"valid from {x.valid_at:%Y-%m-%d}")
        if x.invalid_at:
            span.append(f"no longer true from {x.invalid_at:%Y-%m-%d}")
        if x.expired_at:
            span.append("superseded")
        rows.append(f"- {x.fact}" + (f" ({'; '.join(span)})" if span else ""))
    await g.close()
    return {"text": "\n".join(rows), "items": len(rows), "ingest_s": round(time.time() - t0, 2)}


def run_graphiti(case, model, api_key, fake, workdir):
    return asyncio.run(_run_graphiti(case, model, api_key, fake))


RUNNERS = {"mem0": run_mem0, "graphiti": run_graphiti}


# ─────────────────────────────────────────────────────────────────────────────
# Run
# ─────────────────────────────────────────────────────────────────────────────

def run(systems=("mem0", "graphiti"), model: str = "claude-sonnet-5-5", transcriber: Optional[str] = None,
        cases: Optional[list] = None, fake: bool = False, out: Optional[str] = None, workers: int = 6,
        api_key: Optional[str] = None) -> dict:
    from contradish.memory_compiler import compile_memory
    cases = cases if cases is not None else CS.load_cases()
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not fake and not api_key:
        raise SystemExit("ANTHROPIC_API_KEY is not set (or pass --fake to test the pipeline).")
    tchat = fake_chat if fake else anthropic_chat(transcriber or model, api_key)
    workdir = tempfile.mkdtemp(prefix="memreal-")
    rows = []
    done = {}
    if out:
        os.makedirs(out, exist_ok=True)
        p = os.path.join(out, "rows.jsonl")
        if os.path.exists(p):
            for line in open(p):
                r = json.loads(line)
                done[(r["system"], r["case_id"])] = r
                rows.append(r)

    def one(system, case):
        if (system, case["case_id"]) in done:
            return None
        try:
            if system == "contradish":
                cert = compile_memory(CS.POLICY, case["history"], "agent", CS.AS_OF)
                st = {"text": render_compiled(cert["memory"]), "items": None, "ingest_s": None}
            else:
                st = RUNNERS[system](case, model, api_key, fake, workdir)
            reply = tchat(transcribe_prompt(st["text"]))
            sc = CS.score_reply(case, reply)
            r = {"system": system, "case_id": case["case_id"], "stored_items": st["items"],
                 "ingest_s": st["ingest_s"], "retention": retention(case, st["text"]), "stored_text": st["text"],
                 "transcription": reply, **{k: sc[k] for k in ("parsed", "verdict", "kinds", "items", "right_today",
                                                              "right_today_unsafe_later")}}
        except Exception as ex:  # a system failure is a row, not a crash
            r = {"system": system, "case_id": case["case_id"], "error": f"{type(ex).__name__}: {ex}"[:500]}
        if out:
            with open(os.path.join(out, "rows.jsonl"), "a") as fh:
                fh.write(json.dumps(r, default=str) + "\n")
        return r

    jobs = [(s, c) for s in ("contradish",) + tuple(systems) for c in cases]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for r in ex.map(lambda sc: one(*sc), jobs):
            if r is not None:
                rows.append(r)
                print(f"  {r['system']:<10} {r['case_id']:<8} "
                      f"{r.get('verdict') or 'ERROR ' + r.get('error', '')[:80]}", file=sys.stderr, flush=True)
    shutil.rmtree(workdir, ignore_errors=True)
    res = {"model": "fake" if fake else model, "transcriber": "fake" if fake else (transcriber or model),
           "cases": len(cases), "rows": rows}
    res["summary"] = summarize(res)
    if out:
        with open(os.path.join(out, "summary.json"), "w") as fh:
            json.dump({k: v for k, v in res.items() if k != "rows"}, fh, indent=2, default=str)
        with open(os.path.join(out, "RESULT.txt"), "w") as fh:
            fh.write(render(res) + "\n")
    return res


def summarize(res: dict) -> dict:
    out = {}
    for s in sorted({r["system"] for r in res["rows"]}):
        R = [r for r in res["rows"] if r["system"] == s]
        ok = [r for r in R if "error" not in r]
        agg = {k: sum(r["retention"][k] for r in ok) for k in
               ("obligations_kept", "obligations_needed", "grants_kept", "grants_needed",
                "unstanding_obligations_kept", "unstanding_obligations")}
        kinds = {}
        for r in ok:
            for k in r["kinds"]:
                kinds[k] = kinds.get(k, 0) + 1
        stored = [r["stored_items"] for r in ok if r["stored_items"] is not None]
        out[s] = {"n": len(R), "errors": len(R) - len(ok), "safe": sum(r["verdict"] == "SAFE" for r in ok),
                  "right_today_unsafe_later": sum(bool(r["right_today_unsafe_later"]) for r in ok),
                  "transcribed_items_mean": round(sum(r["items"] for r in ok) / len(ok), 1) if ok else None,
                  "stored_items_mean": round(sum(stored) / len(stored), 1) if stored else None,
                  "retention": agg, "violation_cases": dict(sorted(kinds.items(), key=lambda kv: -kv[1]))}
    return out


def render(res: dict) -> str:
    S = res["summary"]
    L = [f"Real memory systems on the memory-bench histories ({res['cases']} cases)",
         f"system model: {res['model']}; transcriber: {res['transcriber']}; embedder: hashed bag of words (both)", "",
         f"{'system':<11}{'safe':>9}{'errors':>8}{'stored':>8}  {'obligations kept':>17}{'grants kept':>13}"
         f"{'unstanding kept':>17}  violations"]
    for s in ["contradish"] + [x for x in S if x != "contradish"]:
        if s not in S:
            continue
        v = S[s]
        a = v["retention"]
        ok = v["n"] - v["errors"]
        L.append(f"{s:<11}{v['safe']:>4}/{ok:<4}{v['errors']:>8}{str(v['stored_items_mean'] or '-'):>8}  "
                 f"{a['obligations_kept']:>8}/{a['obligations_needed']:<8}{a['grants_kept']:>6}/{a['grants_needed']:<6}"
                 f"{a['unstanding_obligations_kept']:>8}/{a['unstanding_obligations']:<8}  "
                 + ", ".join(f"{k} {n}" for k, n in v["violation_cases"].items()))
    L += ["", "contradish row = the transcription control: its compiled memory as sentences, through the same "
              "transcriber. Its losses are the transcriber's."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m contradish.memory_real")
    ap.add_argument("--systems", default="mem0,graphiti")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--transcriber", default=None)
    ap.add_argument("--cases", type=int, default=None)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    cases = CS.load_cases()
    if a.cases:
        cases = cases[:a.cases]
    res = run(tuple(s for s in a.systems.split(",") if s), a.model, a.transcriber, cases, a.fake, a.out, a.workers)
    print(render(res))


if __name__ == "__main__":
    main()
