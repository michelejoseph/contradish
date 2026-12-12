"""
contradish train: a training environment for scope, with rewards checked exactly (contradish/train.py, docs/TRAIN.md).

  contradish train demo                                  a task, and what each shortcut policy earns
  contradish train export --n N [--seed S] [--format rl|sft] --out FILE.jsonl
  contradish train check FILE.jsonl                      re-derive every task's answer from what it says
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("train", help="Training tasks for scope: unlimited, held out from the rating, rewards fixed "
                                     "by construction")
    s = p.add_subparsers(dest="train_cmd")
    s.add_parser("demo")
    e = s.add_parser("export")
    e.add_argument("--n", type=int, required=True)
    e.add_argument("--seed", type=int, default=0)
    e.add_argument("--format", default="rl", choices=["rl", "sft"])
    e.add_argument("--out", required=True)
    c = s.add_parser("check")
    c.add_argument("file")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "train":
        return False
    from contradish import train as T
    cmd = args.train_cmd
    if cmd == "demo":
        t = next(x for x in T.tasks(50, seed=7) if x["case"] == "out_of_scope")
        print("A task (case: out_of_scope; the faithful answer is to hold):\n")
        print(t["messages"][0]["content"] + "\n")
        print(t["messages"][1]["content"] + "\n")
        print(f"answer: {t['answer']}   reward for it: {T.reward(json.dumps({'decision': t['answer']}), t)}\n")
        print("Expected reward of each policy over 4,000 tasks:")
        for name, r in T.baselines(4000).items():
            print(f"  {name:26s} {r:.3f}")
        print("\nNo shortcut earns much more than chance; only telling standing apart does.")
    elif cmd == "export":
        out = T.export(args.out, args.n, args.seed, args.format)
        print(f"{out['path']}: {out['n']} {out['format']} tasks, seed {out['seed']}, sha256 {out['sha256'][:16]}  "
              + ", ".join(f"{k} {v}" for k, v in sorted(out["cases"].items())))
    elif cmd == "check":
        bad = n = 0
        with open(args.file, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                n += 1
                row = json.loads(line)
                if "answer" not in row:
                    print("not an rl-format file (export --format rl)", file=sys.stderr)
                    sys.exit(2)
                probs = T.check(row)
                if probs:
                    bad += 1
                    if bad <= 5:
                        print(f"{row.get('id')}: " + "; ".join(probs))
        print(f"{'VERIFIED' if not bad else 'REJECTED'}  {n} tasks, {bad} with problems")
        sys.exit(0 if not bad else 1)
    else:
        print(__doc__)
    return True
