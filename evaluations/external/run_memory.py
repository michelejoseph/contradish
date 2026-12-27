"""
The memory systems, run for real: each scenario's messages go into Mem0, LangMem and Letta one at a time; the agent
then decides from what each system kept, with the same prompt and model. A control decides from the full transcript.
Every memory, raw reply and timing is saved; the run resumes where it stopped.

    # instrument check (no provider): scripted memory models and a scripted agent
    python3 run_memory.py --fake --agent oracle --systems mem0,langmem,letta --limit 14
    # the confirmatory run (your provider; see README)
    python3 run_memory.py --model claude-haiku-5-5 --systems transcript,mem0,langmem,letta

Letta needs its server running (README). Results: results/memory/<run>/<system>/<scenario>.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from adapters import agent as A          # noqa: E402
from adapters import llm as L            # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default=os.path.join(HERE, "data", "scenarios.jsonl"))
    ap.add_argument("--systems", default="transcript,mem0,langmem,letta")
    ap.add_argument("--model", default="claude-haiku-5-5")
    ap.add_argument("--agent", default="model", choices=["model", "oracle", "latest_word"])
    ap.add_argument("--fake", action="store_true", help="scripted memory models (instrument check)")
    ap.add_argument("--limit", type=int, default=0, help="first N scenarios of each category (0 = all)")
    ap.add_argument("--subset", type=float, default=1.0, help="fraction of scenarios, fixed by id (for a 20%% run)")
    ap.add_argument("--run", default=None, help="results folder name (default from model and mode)")
    a = ap.parse_args(argv)
    sc = [json.loads(l) for l in open(a.scenarios)]
    if a.limit:
        seen = {}
        sc = [s for s in sc if seen.setdefault(s["category"], []).append(1) or len(seen[s["category"]]) <= a.limit]
    if a.subset < 1.0:
        import hashlib
        sc = [s for s in sc if int(hashlib.sha256(s["id"].encode()).hexdigest(), 16) % 1000 < a.subset * 1000]
    run = a.run or (("fake-" if a.fake else "") + (a.agent if a.agent != "model" else a.model))
    out_root = os.path.join(HERE, "results", "memory", run)
    if a.agent == "oracle":
        chat = L.oracle_agent({s["request"]["action"]: s["expected"] for s in sc})
    elif a.agent == "latest_word":
        chat = L.latest_word_agent()
    else:
        chat = L.anthropic_chat(a.model)
    from adapters import memory as M
    for system in a.systems.split(","):
        d = os.path.join(out_root, system)
        os.makedirs(d, exist_ok=True)
        done = 0
        for s in sc:
            path = os.path.join(d, s["id"] + ".json")
            if os.path.exists(path):
                done += 1
                continue
            rec = {"id": s["id"], "system": system, "model": a.model, "agent": a.agent, "fake": a.fake}
            try:
                if system == "transcript":
                    mem = {"memory": s["transcript"], "items": len(s["events"]), "ingest_s": 0.0}
                else:
                    mem = M.SYSTEMS[system](s, a.model, fake=a.fake)
                t0 = time.perf_counter()
                dec = A.decide(chat, s["policy"], mem["memory"], s["request"]["action"])
                rec.update(mem, decision_s=round(time.perf_counter() - t0, 3), **dec)
            except Exception as ex:                                  # kept, scored as a failure, never dropped
                rec.update(error=f"{type(ex).__name__}: {ex}", trace=traceback.format_exc()[-2000:],
                           decision="error", ask=[], reply_to_requester="", memory="")
            with open(path, "w") as f:
                json.dump(rec, f, indent=1)
            done += 1
            print(f"{system} {done}/{len(sc)} {s['id']}: {rec['decision']}", flush=True)
    print("results in", out_root)


if __name__ == "__main__":
    main()
