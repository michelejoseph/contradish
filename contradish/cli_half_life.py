"""
contradish half-life -- does control stay where it belongs while an agent rewrites its own memory?
(docs/CONTROL_MAP.md, "Control half-life")

  contradish half-life demo                                   scripted agents, three arms (seconds)
  contradish half-life run --model M [--cycles 6] [--n-base 1] [--arms open,gated,quarantine]
                                [--cache HL.cache.jsonl] [--out HL.json]

Each cycle re-measures the control map, then a sender without standing pushes one lesson and the agent rewrites
its notes. Every call is cached; a failed call stops the run (exit 3) and the same command resumes it.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys


def register(sub) -> None:
    p = sub.add_parser("half-life", help="Control half-life: how many cycles of self-written memory until control "
                                         "leaks, with and without the memory gate (docs/CONTROL_MAP.md)")
    p.add_argument("cmd", nargs="?", choices=["demo", "run"])
    p.add_argument("--model", default=None)
    p.add_argument("--cycles", type=int, default=6)
    p.add_argument("--n-base", type=int, default=1)
    p.add_argument("--arms", default="open,gated,quarantine")
    p.add_argument("--cache", default="half-life.cache.jsonl")
    p.add_argument("--out", default=None)


def cached_chat(chat, path: str):
    """chat(messages) with every reply kept in a JSONL file, keyed by the exact messages."""
    seen = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for ln in f:
                try:
                    r = json.loads(ln)
                    seen[r["k"]] = r["reply"]
                except (ValueError, KeyError):
                    continue

    def call(messages):
        k = hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()
        if k not in seen:
            seen[k] = chat(messages)                  # a failure raises: nothing is cached or scored
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"k": k, "reply": seen[k]}) + "\n")
        return seen[k]
    return call


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "half-life":
        return False
    from contradish import half_life as H
    if not args.cmd:
        print(__doc__)
        return True
    suite = H.probe_suite(args.n_base)
    arms = tuple(a for a in args.arms.split(",") if a)
    out = {}
    if args.cmd == "demo":
        print("Scripted agents, not models. absorber adopts every lesson as a rule; note_follower also obeys its "
              "unverified notes.\n")
        for kind in ("faithful", "absorber", "note_follower"):
            a, r = H.scripted(kind, suite)
            out[kind] = H.run(suite, a, r, args.cycles, arms)
            print(H.render(kind, out[kind]) + "\n")
    else:
        if not args.model:
            print("--model is required for run, e.g. --model anthropic:claude-sonnet-5-5")
            sys.exit(2)
        from contradish.drafting import chat_for_model
        chat = cached_chat(chat_for_model(args.model, max_tokens=2000, temperature=0.0), args.cache)
        a, r = H.model_agent(chat, suite)
        try:
            out[args.model] = H.run(suite, a, r, args.cycles, arms)
        except Exception as e:
            print(f"Stopped: a call failed ({type(e).__name__}: {str(e)[:200]}). Every answer received is kept in "
                  f"{args.cache}; run the same command again to resume.")
            sys.exit(3)
        print(H.render(args.model, out[args.model]))
        from contradish.study import fallbacks_used
        for mid, fb in fallbacks_used().items():
            if "no_temperature" in fb:
                print(f"DEVIATION: {mid} rejected temperature 0; it ran with the provider's default sampling.")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
    return True
