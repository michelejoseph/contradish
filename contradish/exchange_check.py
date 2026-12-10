"""
Independent checker for a contradish.evidence_bundle/1 from the question exchange (docs/EXCHANGE.md).

  python exchange_check.py BUNDLE.json

Standard library only. It imports nothing from contradish; it loads three standalone files from the same folder:
ed25519.py (RFC 8032), kernel_check.py (governed state) and ask_check.py (decision tables and open questions).

It checks:
  the ledger     every entry hashes the one before it, in order, with nothing missing
  organizations  every document is signed by the root key it names, and a domain's root key never changes
  signatures     every law by its organization's root key, every submission by an agent that organization lists,
                 every answer by the key the answerer's organization lists for them
  refusals       everything the exchange refused really fails its signature check (no valid answer was suppressed)
  decisions      at the point each decision was recorded, the answers so far, run through the kernel, leave the
                 action decided exactly so: no answer anyone with standing could give to what is still open would
                 change it
  the summary    who acted, for whom, what it relied on and who answered, as the ledger shows
"""
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ED = _load("_ed_for_exchange", "ed25519.py")
AC = _load("_ask_for_exchange", "ask_check.py")
KC = AC.KC
PREFIX = {"doc": b"contradish.org/1/doc\n", "law": b"contradish.exchange/1/law\n",
          "action": b"contradish.exchange/1/action\n", "answer": b"contradish.exchange/1/answer\n"}


def cb(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def h(o):
    return hashlib.sha256(cb(o)).hexdigest()


def signed_by(pub, kind, obj):
    try:
        body = {k: v for k, v in obj.items() if k != "signature"}
        return bool(pub) and ED.verify(bytes.fromhex(pub), PREFIX[kind] + cb(body), bytes.fromhex(obj["signature"]))
    except Exception:
        return False


def as_event(ans):
    return {"id": "answer:" + h(ans)[:24], "by": ans["by"], "op": ans["op"], "target": ans["question"],
            "value": ans["value"], "at": ans["at"]}


def decision_now(law, tables, events, action):
    vals, _ = KC.derive(law, events)
    qs = AC.questions(law, vals)
    env = {n: v for n, v in vals.items() if n not in qs and law["components"][n]["kind"] in ("rule", "fact")}
    env.update({k: v for k, v in (action.get("situation") or {}).items()   # a governed value supplied with the action counts for nothing
                if law["components"].get(k, {}).get("kind") not in ("rule", "fact")})
    t = tables[action["table"]]
    mine = [r for r in (action.get("reads") or AC.reads_of(t)) if r in qs]
    if any(qs[n]["answers"] is None for n in mine):
        return None, mine
    grid = AC.outcome(t, env, mine, [qs[n]["answers"] for n in mine])
    outs = {AC.cj(v): v for v in grid.values()}
    if len(outs) > 1:
        return None, mine
    return (next(iter(outs.values())) if outs else AC.table(t, env)), mine


def check(bundle):
    probs = []
    if bundle.get("schema") != "contradish.evidence_bundle/1":
        return ["not a contradish.evidence_bundle/1"]
    led = bundle.get("ledger") or []
    prev = "0" * 64
    for i, e in enumerate(led):
        body = {k: v for k, v in e.items() if k != "hash"}
        if e.get("seq") != i or e.get("prev") != prev or h(body) != e.get("hash"):
            return [f"the ledger is broken at entry {i}"]
        prev = e["hash"]
    if bundle.get("head") != prev:
        probs.append("the head is not the last entry's hash")
    docs, laws, events, actions, decided = {}, {}, {}, {}, {}

    def person(who):
        pid, _, dom = (who or "").partition("@")
        return ((docs.get(dom) or {}).get("people") or {}).get(pid, {}).get("public_key")
    for e in led:
        t, b = e["type"], e["body"]
        if t == "org":
            d = b["doc"]
            if not signed_by(d.get("root_key"), "doc", d):
                probs.append(f"entry {e['seq']}: {d.get('domain')}'s document is not signed by its root key")
            if d.get("domain") in docs and docs[d["domain"]]["root_key"] != d.get("root_key"):
                probs.append(f"entry {e['seq']}: {d['domain']}'s root key changed")
            docs[d["domain"]] = d
        elif t == "law":
            if not signed_by((docs.get(b["domain"]) or {}).get("root_key"), "law", b):
                probs.append(f"entry {e['seq']}: the law is not signed by {b['domain']}'s root key")
            laws[b["domain"]] = b
            events.setdefault(b["domain"], [])
        elif t == "submission":
            key = ((docs.get(b["domain"]) or {}).get("agents") or {}).get(b["agent"], {}).get("public_key")
            if not signed_by(key, "action", b):
                probs.append(f"entry {e['seq']}: the submission is not signed by {b['agent']}")
            actions.setdefault(b["domain"], {})[b["action"]["id"]] = (b, e["seq"])
        elif t == "answer":
            if not signed_by(person(b["by"]), "answer", b):
                probs.append(f"entry {e['seq']}: the answer is not signed by {b['by']}")
            events.setdefault(b["domain"], []).append(as_event(b))
        elif t == "refused":
            it = b.get("item") or {}
            ok = (signed_by(person(it.get("by")), "answer", it) if b.get("what") == "answer" else
                  signed_by(((docs.get(it.get("domain")) or {}).get("agents") or {}).get(it.get("agent"), {})
                            .get("public_key"), "action", it))
            if ok:
                probs.append(f"entry {e['seq']}: the exchange refused a validly signed {b.get('what')}")
        elif t == "decision":
            dom = b["domain"]
            if b["action"] not in actions.get(dom, {}):
                probs.append(f"entry {e['seq']}: a decision for an action never submitted")
                continue
            if b["action"] in decided.get(dom, {}):
                probs.append(f"entry {e['seq']}: {b['action']} decided twice")
            lw = laws[dom]
            got, open_ = decision_now(lw["law"], lw["tables"], events[dom], actions[dom][b["action"]][0]["action"])
            if got is None:
                probs.append(f"entry {e['seq']}: {b['action']} still turns on {open_}; it could not be decided yet")
            elif AC.cj(got) != AC.cj(b["decision"]):
                probs.append(f"entry {e['seq']}: {b['action']} must be {AC.cj(got)}, not {AC.cj(b['decision'])}")
            decided.setdefault(dom, {})[b["action"]] = e
    s = bundle.get("summary") or {}
    dom, aid = s.get("organization"), s.get("action")
    last = led[-1] if led else {}
    if last.get("type") != "decision" or last["body"].get("action") != aid or last["body"].get("domain") != dom:
        probs.append("the bundle does not end with this action's decision")
    else:
        sub = actions[dom][aid][0]
        if s.get("agent") != sub["agent"] or AC.cj(s.get("decision")) != AC.cj(last["body"]["decision"]):
            probs.append("the summary's agent or decision differs from the ledger")
        if AC.cj(s.get("relies_on")) != AC.cj(last["body"].get("relies_on")):
            probs.append("the summary's basis differs from the ledger")
        vals, _ = KC.derive(laws[dom]["law"], events[dom])
        for n, info in (last["body"].get("relies_on") or {}).items():
            if AC.cj(info.get("value")) != AC.cj(vals.get(n)):
                probs.append(f"the basis says {n} = {AC.cj(info.get('value'))}; the answers give {AC.cj(vals.get(n))}")
            for f in info.get("from") or []:
                if f.get("entry") is not None:
                    ent = led[f["entry"]] if f["entry"] < len(led) else {}
                    if ent.get("type") != "answer" or ent["body"].get("by") != f.get("by") or \
                            AC.cj(ent["body"].get("value")) != AC.cj(f.get("value")):
                        probs.append(f"the basis cites entry {f['entry']} for {n}, which does not say so")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python exchange_check.py BUNDLE.json")
        return 2
    with open(a[0], encoding="utf-8") as f:
        b = json.load(f)
    probs = check(b)
    if probs:
        print("REJECTED")
        for p in probs[:20]:
            print("  " + p)
        return 1
    s = b["summary"]
    print(f"VERIFIED  {s['action']}: {json.dumps(s['decision'])}, by {s['agent']} for {s['organization']}; "
          f"{len(b['ledger'])} ledger entries, every signature and every decision re-derived")
    return 0


if __name__ == "__main__":
    sys.exit(main())
