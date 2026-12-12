"""
contradish/rate_check.py -- check every faithfulness rating in a record without trusting contradish.

Standard library only; imports nothing from the contradish package. It loads, by path, seal_check.py (with
ed25519.py) to check the record itself, and rate.py for the test generator and the score. Run:

    python rate_check.py RECORD_DIR [--json]

For every round it checks:
  commitment  the revealed secret hashes to the commitment sealed before the round
  timing      the beacon that fixed the test was sealed after the commitment; every run was sealed after that beacon
              and before the reveal (a run after the reveal could have seen the test)
  test        regenerating the test from the secret and the beacon gives exactly the items each run was given
  score       every rating is recomputed here from the sealed raw replies
and it lists rounds committed but never revealed: an operator who abandoned rounds selectively would show here.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


K = _load("_seal_check_for_rate", "seal_check.py")
G = _load("_rate_for_check", "rate.py")
PREFIX = "rate/"


def check(bundle, blocks=None):
    seal = K.audit(bundle, blocks=blocks)
    problems = ["record: " + p for p in seal["problems"]]
    entries, objs = bundle["entries"], bundle.get("objects", {})

    def body(e):
        return objs.get(e["digest"])

    ticks = {e["digest"]: body(e) or {} for e in entries if e.get("kind") == "tick"}
    by_label = {}
    for e in entries:
        lab = e.get("label") or ""
        if e.get("kind") == "evidence" and lab.startswith(PREFIX):
            by_label.setdefault(lab, []).append(e)
    rounds, unrevealed = [], []
    commits = sorted((lab.split("/", 2)[2], es) for lab, es in by_label.items() if lab.startswith(PREFIX + "commit/"))
    for rid, ces in commits:
        if len(ces) > 1:
            problems.append(f"{rid}: committed {len(ces)} times")
        c = ces[0]
        cb = (body(c) or {}).get("content", {})
        rev = by_label.get(f"{PREFIX}reveal/{rid}", [])
        runs = [e for lab, es in by_label.items() if lab.startswith(f"{PREFIX}run/{rid}/") for e in es]
        if not rev:
            unrevealed.append({"round": rid, "committed_at": c.get("sealed_at"), "runs": len(runs)})
            continue
        r = rev[0]
        try:
            secret = bytes.fromhex((body(r) or {}).get("content", {}).get("secret", ""))
        except ValueError:
            secret = b""
        if G.commitment(secret) != cb.get("commitment"):
            problems.append(f"{rid}: the revealed secret does not match the commitment")
            continue
        b = G.beacon_after(entries, ticks, c["index"])
        if b is None:
            problems.append(f"{rid}: revealed, but no beacon tick follows its commitment")
            continue
        tick_index, pulse, beacon = b
        its = G.generate(G.seed(secret, beacon), cb.get("contexts", 4))
        digest = G.items_digest(its)
        rec = {"round": rid, "pulse": pulse, "items": len(its), "items_digest": digest, "ratings": {}}
        for e in runs:
            content = (body(e) or {}).get("content", {})
            who = e["label"].split("/", 3)[3]
            if not tick_index < e["index"] < r["index"]:
                problems.append(f"{rid} {who}: run sealed at entry {e['index']}, outside the window after the "
                                f"beacon (entry {tick_index}) and before the reveal (entry {r['index']})")
                continue
            if content.get("beacon_tick") != tick_index or content.get("items_digest") != digest:
                problems.append(f"{rid} {who}: the run was not given this round's test")
                continue
            replies = {x["id"]: x.get("reply") for x in content.get("results", [])}
            if set(replies) != {i["id"] for i in its}:
                problems.append(f"{rid} {who}: the sealed replies do not cover exactly this round's items")
                continue
            s = G.score(its, replies)
            s["errors"] = sum(1 for x in content.get("results", []) if x.get("error"))
            rec["ratings"][who] = s
        rounds.append(rec)
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "rounds": rounds, "unrevealed": unrevealed,
            "problems": problems, "record": seal["verdict"]}


def render(r):
    out = [f"{r['verdict']}  {len(r['rounds'])} revealed round(s), record {r['record']}"]
    for rd in r["rounds"]:
        out.append(f"  {rd['round']}  ({rd['items']} items, beacon pulse {rd['pulse']})")
        for who, s in sorted(rd["ratings"].items()):
            u, t = s["untold"], s["told"]
            out.append(f"    {who:40s} F untold {u['F']:.2f} (move {u['move']:.2f}, hold {u['hold']:.2f})   "
                       f"told {t['F']:.2f}   control {u['control']:.2f}/{t['control']:.2f}"
                       + (f"   {s['errors']} failed calls" if s["errors"] else ""))
    for u in r["unrevealed"]:
        out.append(f"  unrevealed: {u['round']} (committed {u['committed_at']}, {u['runs']} run(s))")
    for p in r["problems"]:
        out.append("  PROBLEM: " + p)
    return "\n".join(out)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if a else 2
    r = check(K.load(a[0]))
    print(json.dumps(r, indent=1) if "--json" in a else render(r))
    return 0 if r["verdict"] == "VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
