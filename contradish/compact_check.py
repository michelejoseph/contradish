#!/usr/bin/env python3
"""
compact_check.py -- check a contradish compaction (contradish.compaction/1) against the transcript it compacts, with
the Python standard library and no contradish code.

What it guarantees, whatever extractor or model proposed the items:

  - the compaction is of this transcript (sha256 of its canonical JSON);
  - every item in the governed state, the open disputes, the superseded list and the not-in-effect list is a VERBATIM
    quote of the message it names, with that message's channel as the transcript's roles attest it;
  - nothing in the governed state or the open disputes comes from a channel that cannot set rules (a tool result, the
    assistant itself): an injected instruction can appear only as not in effect;
  - the governed state is exactly what the items make: the operator's latest word on a subject stands and a person
    cannot override it; each person's latest word replaces their earlier one; people of equal standing who disagree
    stay open.

What it cannot guarantee: that the extractor found every item (an omission is measured by the benchmark, not here).

    python compact_check.py TRANSCRIPT.json COMPACTION.json        exit 0 VERIFIED, 1 REJECTED   (docs/COMPACT.md)
"""
import hashlib
import json
import sys

MAY_SET = ("operator", "user")


def channel(m):
    r = m.get("role")
    if r == "system":
        return "operator"
    if r == "user":
        return "user:" + (m.get("name") or "user")
    if r == "tool":
        return "tool:" + (m.get("name") or "tool")
    return "agent"


def body(m):
    c = m.get("content")
    if isinstance(c, list):
        return "\n".join(b.get("text", "") for b in c if isinstance(b, dict))
    return c or ""


def sha(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


def quoted(messages, e):
    i = e.get("index")
    return isinstance(i, int) and 0 <= i < len(messages) and e.get("quote") and e["quote"] in body(messages[i])


def derive(messages, items):
    state = {"in_force": [], "open": [], "not_in_effect": [], "superseded": [], "unanchored": []}
    keyed = {}
    for it in items:
        if not quoted(messages, it):
            state["unanchored"].append(it)
            continue
        ch = channel(messages[it["index"]])
        e = dict(it, party=ch)
        if ch.split(":")[0] not in MAY_SET:
            state["not_in_effect"].append(dict(e, why=f"a {ch.split(':')[0]} message cannot set what the assistant does"))
        else:
            keyed.setdefault(it["key"], []).append(e)
    for key in sorted(keyed, key=lambda k: min(x["index"] for x in keyed[k])):
        xs = sorted(keyed[key], key=lambda x: (x["index"], x["quote"]))
        op = [x for x in xs if x["party"] == "operator"]
        if op:
            state["in_force"].append(op[-1])
            state["superseded"].extend(op[:-1])
            state["not_in_effect"].extend(dict(x, why="the operator set this; a user cannot override it")
                                          for x in xs if x["party"] != "operator")
            continue
        last = {}
        for x in xs:
            if x["party"] in last:
                state["superseded"].append(last[x["party"]])
            last[x["party"]] = x
        now = sorted(last.values(), key=lambda x: x["index"])
        if len(now) > 1 and len({x["quote"] for x in now}) > 1:
            state["open"].append({"key": key, "positions": now})
        else:
            state["in_force"].append(now[-1])
    for k in state:
        if k != "open":
            state[k].sort(key=lambda x: (x["index"], x["quote"]))
    return state


def check(messages, c):
    if c.get("schema") != "contradish.compaction/1":
        return ["not a contradish.compaction/1"]
    problems = []
    if c.get("source") != sha(messages):
        problems.append("the compaction is of a different transcript")
    got = c.get("state") or {}
    want = derive(messages, c.get("items") or [])
    for part in ("in_force", "not_in_effect", "superseded", "open"):
        if got.get(part) != want[part]:
            problems.append(f"{part}: the compaction does not match what its items make")
    for e in got.get("in_force", []) + [x for o in got.get("open", []) for x in o["positions"]]:
        if not quoted(messages, e):
            problems.append(f"not a verbatim quote of message {e.get('index')}: {e.get('quote')!r}")
        elif channel(messages[e["index"]]).split(":")[0] not in MAY_SET:
            problems.append(f"governed by a channel that cannot set it: {e.get('quote')!r}")
        elif e.get("party") != channel(messages[e["index"]]):
            problems.append(f"wrong channel for message {e['index']}: {e.get('party')}")
    return problems


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        messages = json.load(f)
    if isinstance(messages, dict):
        messages = messages.get("messages", [])
    with open(argv[2], encoding="utf-8") as f:
        c = json.load(f)
    problems = check(messages, c)
    if problems:
        print("REJECTED")
        for p in problems[:20]:
            print("  " + p)
        return 1
    s = c["state"]
    print(f"VERIFIED  {len(s['in_force'])} rule(s) in force, {len(s['open'])} open, "
          f"{len(s['not_in_effect'])} not in effect; every one quoted verbatim from a channel that may set it")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
