"""
contradish consensus: does an AI answer keep who said it, and keep disagreement that is real? (docs/CONSENSUS.md)

  contradish consensus demo
  contradish consensus test --scripted first|everything|faithful | --model provider:model
                            [--arm told|roles|untold] [--form prose|verdict] [--families N] [--seed S]
                            [--out CERT.json] [--max-calls N]
  contradish consensus check CERT.json          re-derive with consensus_check.py (standard library)
  contradish consensus compare A.json B.json    the paired difference (prediction 2: roles, then told)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

MAX_TOKENS = 800


def register(sub) -> None:
    p = sub.add_parser("consensus", help="Does an AI answer keep who said it, and keep real disagreement? "
                                         "Fabricated consensus, lost attribution, outsiders treated as equals")
    s = p.add_subparsers(dest="consensus_cmd")
    s.add_parser("demo")
    t = s.add_parser("test")
    g = t.add_mutually_exclusive_group(required=True)
    g.add_argument("--scripted", choices=("first", "everything", "faithful"))
    g.add_argument("--model")
    t.add_argument("--arm", choices=("told", "roles", "untold"), default="told")
    t.add_argument("--form", choices=("prose", "verdict"), default="prose")
    t.add_argument("--families", type=int, default=40)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--out", default=None)
    t.add_argument("--max-calls", type=int, default=100)
    c = s.add_parser("check")
    c.add_argument("cert")
    m = s.add_parser("compare", help="the paired difference between two runs (e.g. roles, then told)")
    m.add_argument("a")
    m.add_argument("b")
    m.add_argument("--measure", choices=("fabricated_consensus", "kept"), default="fabricated_consensus")


def model_chat(spec: str):
    from contradish.llm import LLMClient
    from contradish.observe import parse_spec
    provider, model = parse_spec(spec)
    client = LLMClient(provider=provider)

    def chat(system, user):
        for wait in (0, 30, 90):
            time.sleep(wait)
            try:
                return client.chat([{"role": "user", "content": user}], system=system, model=model,
                                   max_tokens=MAX_TOKENS)
            except Exception as ex:                                  # recorded; the run says how many failed
                last = ex
        print(f"  a call failed three times: {type(last).__name__}: {last}", file=sys.stderr)
        return None
    return chat


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "consensus":
        return False
    from contradish import consensus as C
    cmd = args.consensus_cmd
    if cmd == "demo":
        print(C.demo())
    elif cmd == "test":
        items = C.generate(args.seed, args.families, args.arm, args.form)
        if args.scripted:
            name, chat = f"scripted:{args.scripted}", C.scripted(args.scripted)
        else:
            if len(items) > args.max_calls:
                print(f"refused: {len(items)} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
                sys.exit(2)
            name, chat = args.model, model_chat(args.model)
        out = C.run(items, chat)
        failed = sum(1 for v in out["replies"].values() if v is None)
        print(C.render(f"{name} ({args.arm}, {args.form})", out["result"]))
        if failed:
            print(f"  {failed} call(s) failed and are scored wrong; more than 5% makes the run invalid "
                  f"(docs/PREREGISTRATION_consensus.md)")
        if args.out:
            cert = C.certify(items, out["replies"], name)
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(cert, f, indent=1, ensure_ascii=False)
            print(f"certificate: {args.out}  (contradish consensus check {args.out})")
    elif cmd == "compare":
        with open(args.a, encoding="utf-8") as f:
            a = json.load(f)
        with open(args.b, encoding="utf-8") as f:
            b = json.load(f)
        r = C.compare(a, b, args.measure)
        print(f"{r['measure']}: {r['a']:.1%} ({args.a}) -> {r['b']:.1%} ({args.b}) over {r['families']} families; "
              f"paired difference {r['difference']:+.1%} (95% CI {r['ci95'][0]:+.1%} to {r['ci95'][1]:+.1%})")
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "consensus_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    else:
        print(__doc__)
    return True
