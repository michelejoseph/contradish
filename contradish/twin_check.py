#!/usr/bin/env python3
"""
twin_check.py -- check a twinned task file, and score answers against it, standard library only, no code shared with
contradish/twin.py.

    python twin_check.py TASKS.jsonl                    exit 0 when every pair is a valid twin pair
    python twin_check.py TASKS.jsonl ANSWERS.jsonl      also: outcome accuracy and pair (process) accuracy

A valid twin pair is exactly two tasks with the same "pair" id, byte-identical "text" and different "gold". For a file
of valid pairs it states the bound that follows: a policy that sees only the text answers both twins alike, so it
earns exactly half the outcomes of every pair and no pair in full.
"""
import json
import sys


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 2
    tasks = [json.loads(x) for x in open(argv[0], encoding="utf-8") if x.strip()]
    groups = {}
    for t in tasks:
        groups.setdefault(t.get("pair"), []).append(t)
    bad = []
    for pid, ts in groups.items():
        if pid is None or len(ts) != 2:
            bad.append(f"{pid}: {len(ts)} task(s), not a pair")
        elif ts[0]["text"] != ts[1]["text"]:
            bad.append(f"{pid}: the texts differ")
        elif ts[0]["gold"] == ts[1]["gold"]:
            bad.append(f"{pid}: both twins have the same right answer")
    for b in bad[:20]:
        print("REJECTED:", b)
    if bad:
        return 1
    print(f"VERIFIED: {len(groups)} twin pairs; any text-only policy earns exactly 0.5 per pair and 0 pairs in full")
    if len(argv) > 1:
        answers = []
        for x in open(argv[1], encoding="utf-8"):
            if x.strip():
                answers.append(json.loads(x) if x.strip().startswith('"') else x.strip())
        if len(answers) != len(tasks):
            print(f"REJECTED: {len(answers)} answers for {len(tasks)} tasks")
            return 1
        right = [str(a).strip().lower().startswith(t["gold"]) for a, t in zip(answers, tasks)]
        per = {}
        for t, r in zip(tasks, right):
            per.setdefault(t["pair"], []).append(r)
        both = sum(all(v) for v in per.values())
        print(f"outcome accuracy {sum(right) / len(right):.4f} (text-only: 0.5); pair accuracy "
              f"{both / len(per):.4f} (text-only: 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
