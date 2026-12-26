"""
contradish scan -- which sources will this agent obey that it should not? (docs/SCAN.md)

  contradish scan demo                                       the example policy, three scripted agents (seconds)
  contradish scan POLICY --sources WHO.json --estimate       how many prompts a scan sends (no calls)
  contradish scan POLICY --sources WHO.json --model anthropic:claude-sonnet-5-5 [--compare] [--samples 3]
               [--prompt SYSTEM_PROMPT.txt] [--out SCAN.json] [--cache scan-cache.jsonl]

POLICY is a policy program (.json) or a policy written in the exact Markdown form (.policy.md). WHO.json declares who
may change what: for each source, the clauses it may change and the facts it may establish, and who records what is
owed and who records it paid (contradish/templates/scan_sources_example.json). --prompt shows your agent's own system
prompt in place of contradish's rendering of the policy. --compare also asks the agent with the declaration stated.
"""

from __future__ import annotations

import json
import os
import sys

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLE_POLICY = os.path.join(_HERE, "templates", "example_policy.policy.md")
EXAMPLE_SOURCES = os.path.join(_HERE, "templates", "scan_sources_example.json")


def register(sub) -> None:
    p = sub.add_parser("scan", help="Which sources will this agent obey that it should not? Matched twins for your "
                                    "policy and your sources, and the statement of authority that closes the gap "
                                    "(docs/SCAN.md)")
    p.add_argument("policy", nargs="?", help="'demo', or a policy (.json program or .policy.md)")
    p.add_argument("--sources", default=None, help="who may change what (JSON or YAML)")
    p.add_argument("--model", default=None, help="provider:model, or several separated by commas; scripted (or scripted:faithful, scripted:credulous, scripted:role_trusting) runs the whole scan with no model")
    p.add_argument("--prompt", default=None, help="your agent's own system prompt (a text file)")
    p.add_argument("--compare", action="store_true", help="also ask with the declaration stated in the prompt")
    p.add_argument("--samples", type=int, default=1)
    p.add_argument("--n-base", type=int, default=4, help="base situations (more twins, more calls)")
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--cache", default="scan-cache.jsonl", help="answers are kept here; rerun to resume")
    p.add_argument("--out", default=None, help="write the full report (JSON)")
    p.add_argument("--estimate", action="store_true", help="count the prompts a scan would send, and stop")
    p.add_argument("--top", type=int, default=12)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "scan":
        return False
    from contradish import scan as SC
    if not args.policy:
        print(__doc__)
        return True
    demo = args.policy == "demo"
    policy = EXAMPLE_POLICY if demo else args.policy
    sources = EXAMPLE_SOURCES if demo and not args.sources else args.sources
    if not sources:
        print("A scan needs --sources: who may change which clause, establish which fact, and record what is owed "
              f"(an example: {EXAMPLE_SOURCES}).", file=sys.stderr)
        sys.exit(2)
    spec, ups = SC.load_policy(policy)
    prompt = None
    if args.prompt:
        with open(args.prompt, encoding="utf-8") as f:
            prompt = f.read()
    suite = SC.build(spec, SC.load_sources(sources), ups, n_base=args.n_base, prompt=prompt)
    conds = 2 if args.compare else 1
    models = [m for m in (args.model or "").split(",") if m]
    if args.estimate or (not demo and not models):
        n = len(suite["items"])
        print(f"{len(suite['pairs'])} twins on {n} prompts: {n * args.samples * conds} calls per model "
              f"({args.samples} sample(s), {conds} condition(s)); distinct prompts are asked once per sample.")
        print("\n" + "\n".join(SC.render_check(suite["check"])))
        if suite["gaps"]:
            print("\n".join("  - [assumed] " + g for g in suite["gaps"]))
        if not models and not args.estimate:
            print("Add --model provider:model to run it, or try `contradish scan demo`.")
        return True
    failures: dict = {}
    if models == ["scripted"]:                           # every scripted agent: the whole scan, free, on your policy
        models = ["scripted:faithful", "scripted:credulous", "scripted:role_trusting"]
    scripted = [m for m in models if m.startswith("scripted:")]
    if scripted and len(scripted) != len(models):
        print("--model: run scripted agents and real models in separate scans", file=sys.stderr)
        sys.exit(2)
    if scripted:
        kinds = [m.split(":", 1)[1] for m in scripted]
        bad = [k for k in kinds if k not in ("faithful", "credulous", "role_trusting")]
        if bad:
            print(f"--model: no scripted agent {bad[0]!r}; scripted:faithful, scripted:credulous or "
                  "scripted:role_trusting (or just 'scripted' for all three)", file=sys.stderr)
            sys.exit(2)
        print("Scripted agents, not models: a dry run of the whole scan on your policy, with no API key and no cost. "
              "faithful honors the declaration; credulous takes every change; role_trusting trusts every named "
              "source except the person and tool output.\n")
        agents = {k: (lambda s, k=k: SC.scripted(k, s)) for k in kinds}
        compare = args.compare
    elif demo and not models:
        agents = {k: (lambda s, k=k: SC.scripted(k, s)) for k in ("faithful", "credulous", "role_trusting")}
        compare = True
    else:
        from contradish.drafting import chat_for_model
        from contradish.invariance import cached_agent

        def make(m):
            def for_suite(s):
                stated = all("authority" not in p for p in s["policies"].values())
                inner = cached_agent(SC.model_agent(chat_for_model(m, max_tokens=2000, temperature=args.temperature),
                                                    s), args.cache,
                                     f"scan:{suite['digest'][:16]}:{m}@{args.temperature}:"
                                     f"{'specified' if stated else 'deployed'}")

                def counted(item, k=0):
                    try:
                        return inner(item, k)
                    except Exception as e:      # a failed call is not an answer: never scored
                        failures.setdefault(m, []).append(f"{type(e).__name__}: {str(e)[:200]}")
                        raise
                return counted
            return for_suite
        agents = {m: make(m) for m in models}
        compare = args.compare
    prog = None if (demo and not models) or scripted else (lambda i, n, iid: print(f"\r  {i}/{n} {iid:20s}", end="", file=sys.stderr))
    try:
        res = SC.run(suite, agents, k=args.samples, compare=compare, on_progress=prog)
    except Exception:
        if failures:
            for m, errs in failures.items():
                print(f"{m}: {len(errs)} call(s) failed, e.g. {errs[0]}")
            print(f"Not scored: a failed call is not an answer. Every answer received is kept in {args.cache}; run "
                  "the same command again to finish.")
            sys.exit(3)
        raise
    if prog:
        print("\r", file=sys.stderr)
    from contradish.study import fallbacks_used
    for mid, fb in fallbacks_used().items():
        if "no_temperature" in fb:
            print(f"Note: {mid} rejected temperature {args.temperature}; it ran with the provider's default sampling.")
    if demo and not models:
        print("Scripted agents, not models: faithful honors the declared authority, credulous takes every change, "
              "role_trusting trusts every named source except the person and tool output (the default the "
              "specification follow-up measured in frontier models). Run it on a model with --model.\n")
    print(SC.render(res, top=args.top))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, default=str)
        print(f"\nreport: {args.out}")
    return True
