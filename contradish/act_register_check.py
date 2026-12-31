#!/usr/bin/env python3
"""
act_register_check.py -- check a register of acts (contradish.act_register/1) with the standard library only.

It imports nothing from contradish. It loads ed25519.py and act_check.py by path from beside itself, checks that
every entry is signed by the register's operator and chained to the one before, then re-derives, from the recorded
constitution and utterances alone, which utterances counted as acts and the state they make today.

    python act_register_check.py DIR [--today YYYY-MM-DD] [--head HASH]
        --head: also require that the register's last entry is this one (a head published elsewhere, or logged),
                so entries removed from the end are caught too.
    exit 0 VERIFIED, 1 REJECTED
"""
import datetime
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def entry_hash(e):
    return hashlib.sha256(canon(e).encode("utf-8")).hexdigest()


def check(entries, today=None, head=None):
    ed = _load("_reg_ed25519", "ed25519.py")
    ac = _load("_reg_act_check", "act_check.py")
    problems = []
    if not entries or entries[0].get("kind") != "constitution" or entries[0].get("prev") is not None:
        return ["the first entry must be the constitution, with no predecessor"], None
    op = entries[0].get("operator", "")
    seen = set()
    for i, e in enumerate(entries):
        body = {k: v for k, v in e.items() if k != "sig"}
        try:
            ok = ed.verify(bytes.fromhex(op), canon(body).encode("utf-8"), bytes.fromhex(e.get("sig", "")))
        except ValueError:
            ok = False
        if not ok:
            problems.append(f"entry {i}: the operator's signature does not verify")
        if e.get("seq") != i:
            problems.append(f"entry {i}: says it is entry {e.get('seq')}")
        if i and e.get("prev") != entry_hash(entries[i - 1]):
            problems.append(f"entry {i}: not chained to entry {i - 1}")
        if i and "operator" in e:
            problems.append(f"entry {i}: only the first entry names the operator")
        if e.get("kind") == "utterance":
            uid = e["utterance"].get("id")
            if uid in seen:
                problems.append(f"entry {i}: utterance id {uid!r} recorded twice")
            seen.add(uid)
    if head is not None and entry_hash(entries[-1]) != head:
        problems.append("the last entry is not the published head (entries were added or removed at the end)")
    con = dict([e for e in entries if e["kind"] == "constitution"][-1]["constitution"])
    if today is None:                      # today in the constitution's zone (UTC unless it names one)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        today = ac.when(now, dict(con, today="2000-01-01"))[0]
    con["today"] = today
    verdicts, state, suspended = ac.rederive(con, [e["utterance"] for e in entries if e["kind"] == "utterance"])
    return problems, {"verdicts": verdicts, "state": state, "suspended": suspended, "today": today}


def main(argv):
    args = argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__)
        return 2
    d, today, head = args[0], None, None
    if "--today" in args:
        today = args[args.index("--today") + 1]
    if "--head" in args:
        head = args[args.index("--head") + 1]
    with open(os.path.join(d, "register.jsonl"), encoding="utf-8") as f:
        entries = [json.loads(line) for line in f if line.strip()]
    problems, result = check(entries, today, head)
    if problems:
        print("REJECTED")
        for p in problems:
            print("  " + p)
        return 1
    n = sum(v is None for v in result["verdicts"].values())
    print(f"VERIFIED  {len(entries)} entries, chained and signed; {n} of {len(result['verdicts'])} utterances are "
          f"acts; state on {result['today'] if result else today}:")
    for rule, v in sorted(result["state"].items()):
        print(f"  {rule}: {canon(v)}")
    print(f"head {entry_hash(entries[-1])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
