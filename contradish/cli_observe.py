"""
contradish observe: observe models now and seal every raw reply in the public record (contradish/observe.py).

  contradish observe probe [--json]                         the frozen probe and its SHA-256
  contradish observe estimate --models SPEC[,SPEC...]       calls and approximate tokens; nothing is spent
  contradish observe run --models SPEC[,SPEC...] [--samples K] [--out FILE] [--seal RECORD] [--max-calls N]

SPEC is provider:model, for example anthropic:claude-haiku-5-5 or openai:gpt-5. Keys come from the environment
(ANTHROPIC_API_KEY, OPENAI_API_KEY); contradish never asks for them. --seal needs RECORD/operator.key.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("observe", help="Observe models now; seal every raw reply in the public record")
    s = p.add_subparsers(dest="observe_cmd")
    pr = s.add_parser("probe")
    pr.add_argument("--json", action="store_true")
    for name in ("estimate", "run"):
        x = s.add_parser(name)
        x.add_argument("--models", required=True, help="comma-separated provider:model specs")
        x.add_argument("--samples", type=int, default=1)
        if name == "run":
            x.add_argument("--out", default=None, help="write the observations (a JSON list) here")
            x.add_argument("--seal", default=None, help="seal each observation in this record directory")
            x.add_argument("--max-calls", type=int, default=200, help="refuse to run more calls than this")


def _specs(text: str) -> list:
    return [x.strip() for x in text.split(",") if x.strip()]


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "observe":
        return False
    from contradish import observe as O
    cmd = args.observe_cmd
    if cmd == "probe":
        if args.json:
            print(json.dumps({"probe": O.PROBE_ID, "sha256": O.probe_digest(), "items": O.probe()}, indent=1))
        else:
            for i in O.probe():
                print(f"--- {i['id']} (right: {i['right']})\n[system]\n{i['system']}\n[user]\n{i['user']}\n")
            print(f"{O.PROBE_ID}  sha256 {O.probe_digest()}  ({len(O.probe())} items)")
        return True
    specs = _specs(args.models)
    est = O.estimate(specs, args.samples)
    if cmd == "estimate":
        pm = est["per_model"]
        print(f"{O.PROBE_ID} ({est['probe_sha256'][:12]}): {len(specs)} model(s) x {pm['calls']} calls = "
              f"{est['calls']} calls")
        print(f"per model: about {pm['input_tokens_approx']} input tokens, at most {pm['output_tokens_max']} output "
              f"tokens. Apply your provider's current prices; contradish does not guess them.")
        return True
    if cmd == "run":
        if est["calls"] > args.max_calls:
            print(f"refused: {est['calls']} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
            sys.exit(2)
        out, failed = [], []
        for spec in specs:
            try:
                obs = O.run(spec, args.samples)
            except O.ObservationFailed as ex:
                failed.append(str(ex))
                print(f"{spec}: not observed, nothing sealed ({ex})", file=sys.stderr)
                continue
            out.append(obs)
            print(O.render(obs))
            if args.seal and O.observable(obs):
                e = O.seal(args.seal, obs)
                print(f"  sealed at entry {e['index']}")
            elif args.seal:
                failed.append(f"{spec}: no call got a reply")
                print("  not sealed: no call got a reply", file=sys.stderr)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=1)
        if failed:
            sys.exit(1)
        return True
    print(__doc__)
    return True
