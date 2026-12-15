"""
contradish channel: standing is conserved, never created; what training can and cannot do (docs/CHANNEL.md).

  contradish channel theory            the conservation theorem, checked exactly on random stochastic pipelines
  contradish channel train [--quick] [--out RESULTS.json]
                                       learned models with and without a standing channel, tested on deployments
                                       they never saw (needs numpy)
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("channel", help="Standing is conserved, never created: no training recovers who owns what "
                                       "from text; one bit of channel does (the conservation theorem)")
    s = p.add_subparsers(dest="channel_cmd")
    t = s.add_parser("theory")
    t.add_argument("--pipelines", type=int, default=300)
    t.add_argument("--json", action="store_true")
    r = s.add_parser("train")
    r.add_argument("--quick", action="store_true")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--out", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "channel":
        return False
    from contradish import channel as C
    cmd = args.channel_cmd
    if cmd == "theory":
        res = C.theory(args.pipelines)
        print(json.dumps(res, indent=1) if args.json else C.render_theory(res))
        ok = all(v for k, v in res.items() if k[0] in "abc" and isinstance(v, bool))
        sys.exit(0 if ok else 1)
    elif cmd == "train":
        try:
            import numpy  # noqa: F401
        except ImportError:
            print("contradish channel train needs numpy: pip install numpy", file=sys.stderr)
            sys.exit(2)
        kw = {"sizes": (1000, 10000), "hiddens": (16,), "test_n": 10000, "test_deployments": 100} if args.quick else {}
        res = C.train(seed=args.seed, **kw)
        print(C.render_train(res))
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(res, f, indent=1)
            print(f"results: {args.out}")
    else:
        print(__doc__)
    return True
