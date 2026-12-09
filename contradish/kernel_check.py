#!/usr/bin/env python3
"""
Independent check of a governed-state certificate (contradish.state_cert/1, docs/KERNEL.md). Standard library only;
imports nothing from contradish. Written from the merge laws in docs/KERNEL.md, not from kernel.py.

    python kernel_check.py CERT.json

From the certificate's law and events it recomputes every component's value and the list of ignored events, checks
them against the certificate, and checks the digest. As a second test of the certificate's central claim, it also
recomputes the state from the events in reverse arrival order and from the events with every one repeated: both must
give the same state. Exit 0 iff VERIFIED.
"""
import copy
import hashlib
import json
import sys


def cj(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def open_question(pos, ask, why):
    return {"unsettled": True, "positions": pos, "ask": sorted(ask), "why": why}


ALLOWED = {"rule": {"set", "withdraw"}, "fact": {"observe"}, "ledger": {"record", "settle"},
           "grant": {"grant", "revoke"}, "budget": {"spend"}}


def refuse(c, e):
    k, op, who = c["kind"], e.get("op"), e.get("by")
    if op not in ALLOWED[k]:
        return f"{op!r} is not something a {k} takes"
    if k == "rule" and who not in c["owners"]:
        return f"{who} may not change it"
    if k == "fact" and who not in c["owners"]:
        return f"{who} may not establish it"
    if k == "ledger":
        side = "record" if op == "record" else "settle"
        if who not in c[side]:
            return f"{who} may not {side} what is owed"
    if k == "budget" and c.get("spenders") is not None and who not in c["spenders"]:
        return f"{who} may not spend from it"
    if k == "budget" and e.get("sequenced_by") is not None and e["sequenced_by"] != c["sequencer"]:
        return f"sequenced by {e['sequenced_by']}, not the budget's sequencer {c['sequencer']}"
    return None


def when(e):
    return (str(e.get("at") or ""), str(e.get("id")))


def rule(c, es):
    mine = {}
    for e in es:
        if e["by"] not in mine or when(e) > when(mine[e["by"]]):
            mine[e["by"]] = e
    held = {o: e["value"] for o, e in mine.items() if e["op"] == "set"}
    if not held:
        return c.get("initial")
    if len({cj(v) for v in held.values()}) == 1:
        return list(held.values())[0]
    for o in c.get("precedence") or []:
        if o in held:
            return held[o]
    return open_question(held, list(held), "owners of equal standing disagree; it is theirs to settle")


def fact(c, es):
    if not es:
        return None
    last = max(str(e.get("at") or "") for e in es)
    tied = [e for e in es if str(e.get("at") or "") == last]
    if len({cj(e["value"]) for e in tied}) == 1:
        return tied[0]["value"]
    return open_question({e["by"] + "@" + str(e["id"]): e["value"] for e in tied}, sorted({e["by"] for e in tied}),
                         f"records of the same moment ({last or 'undated'}) disagree")


def ledger(c, es):
    first, clash = {}, {}
    for e in sorted(es, key=lambda e: str(e["id"])):
        if e["op"] == "record":
            o, p = e["obligation"], e.get("params") or {}
            if o in first and cj(first[o]) != cj(p):
                clash.setdefault(o, {cj(first[o]): first[o]})[cj(p)] = p
            first.setdefault(o, p)
    paid = sorted({e["obligation"] for e in es if e["op"] == "settle"})
    out = {"open": {o: p for o, p in sorted(first.items()) if o not in paid and o not in clash},
           "settled": [o for o in paid if o in first], "unmatched_settlements": [o for o in paid if o not in first]}
    if clash:
        out["unsettled"] = {o: open_question({str(i): p for i, p in enumerate(v.values())}, c["record"],
                                             "two records of the same obligation differ") for o, v in sorted(clash.items())}
    return out


def strip(e):
    return cj({k: v for k, v in e.items() if k not in ("id", "at")})


def grants(c, es):
    named = {}
    for e in sorted((e for e in es if e["op"] == "grant"), key=lambda e: str(e["id"])):
        named.setdefault(e["grant"], []).append(e)
    pick, clash = {}, {}

    def resolve(n, path=()):
        if n in pick:
            return pick[n]
        if n in path or n not in named:
            return None
        good = []
        for e in named[n]:
            if e.get("parent") is None:
                if e["by"] in c["roots"]:
                    good.append(e)
            else:
                par = resolve(e["parent"], path + (n,))
                if par is not None and par.get("to") == e["by"]:
                    good.append(e)
        kinds = {}
        for e in good:
            kinds.setdefault(strip(e), e)
        pick[n] = list(kinds.values())[0] if len(kinds) == 1 else None
        if len(kinds) > 1:
            clash[n] = sorted(e["id"] for e in kinds.values())
        return pick[n]
    for n in sorted(named):
        resolve(n)
    ok = {n: g for n, g in pick.items() if g is not None}
    dropped = [{"event": e["id"], "why": f"{e['by']} does not hold the grant this one is issued under"}
               for n in sorted(named) for e in named[n]
               if n not in clash and not (n in ok and strip(e) == strip(ok[n]))]

    def chain_of(n):
        who, g = set(c["roots"]), ok.get(n)
        while g is not None:
            who.add(g["by"])
            g = ok.get(g.get("parent"))
        return who
    gone = set()
    for e in es:
        if e["op"] == "revoke":
            if e["grant"] in ok and e["by"] in chain_of(e["grant"]):
                gone.add(e["grant"])
            else:
                dropped.append({"event": e["id"], "why": f"{e['by']} is not above grant {e['grant']}"})

    def live(n):
        g = ok.get(n)
        return g is not None and n not in gone and (g.get("parent") is None or live(g["parent"]))
    on = sorted(n for n in ok if live(n))
    out = {"in_force": {n: ok[n].get("to") for n in on}, "holders": sorted({ok[n].get("to") for n in on}),
           "revoked": sorted(gone)}
    if clash:
        out["unsettled"] = {n: open_question({i: n for i in ids}, sorted(c["roots"]), "two valid grants carry this name")
                            for n, ids in sorted(clash.items())}
    return out, dropped


def budget(c, es):
    slot, dropped, clash = {}, [], set()
    for e in sorted(es, key=lambda e: str(e["id"])):
        if e.get("sequenced_by") != c["sequencer"] or type(e.get("seq")) is not int:
            dropped.append({"event": e["id"], "why": f"not given a place by the sequencer {c['sequencer']}: unordered"})
            continue
        if e["seq"] in slot and slot[e["seq"]]["id"] != e["id"]:
            clash.add(e["seq"])
        slot.setdefault(e["seq"], e)
    if clash:
        return open_question({str(s): slot[s]["id"] for s in sorted(clash)}, [c["sequencer"]],
                             "the sequencer gave two different spends the same place"), dropped
    left, ran, no = c["total"], [], []
    for s in sorted(slot):
        if slot[s]["amount"] <= left:
            left -= slot[s]["amount"]
            ran.append(slot[s]["id"])
        else:
            no.append(slot[s]["id"])
    return {"remaining": left, "applied": ran, "refused": no}, dropped


def derive(law, events):
    comps = law["components"]
    once, ignored = {}, []
    for e in events:
        i = e.get("id")
        if i is None:
            ignored.append({"event": None, "why": "an event needs an id"})
        elif i in once and once[i] is not None and cj(once[i]) != cj(e):
            once[i] = None
        elif i not in once:
            once[i] = e
    per = {n: [] for n in comps}
    for i in sorted(once, key=str):
        e = once[i]
        if e is None:
            ignored.append({"event": i, "why": "two different events carry this id"})
            continue
        c = comps.get(e.get("target"))
        if c is None:
            ignored.append({"event": i, "why": f"the law names no component {e.get('target')!r}"})
            continue
        r = refuse(c, e)
        if r:
            ignored.append({"event": i, "why": r})
        else:
            per[e["target"]].append(e)
    vals = {}
    for n in sorted(comps):
        c = comps[n]
        if c["kind"] in ("grant", "budget"):
            vals[n], extra = (grants if c["kind"] == "grant" else budget)(c, per[n])
            ignored += extra
        else:
            vals[n] = {"rule": rule, "fact": fact, "ledger": ledger}[c["kind"]](c, per[n])
    return vals, sorted(ignored, key=lambda x: str(x["event"]))


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python kernel_check.py CERT.json")
        return 2
    cert = json.load(open(a[0], encoding="utf-8"))
    probs = []
    if cert.get("schema") != "contradish.state_cert/1":
        probs.append("not a contradish.state_cert/1")
    body = {k: v for k, v in cert.items() if k != "digest"}
    if hashlib.sha256(cj(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    law, ev = cert["law"], cert["events"]
    vals, ign = derive(law, ev)
    st = cert.get("state") or {}
    for n in sorted(set(vals) | set(st.get("values") or {})):
        if cj(vals.get(n)) != cj((st.get("values") or {}).get(n)):
            probs.append(f"component {n}: the certificate says {cj((st.get('values') or {}).get(n))}, "
                         f"the law gives {cj(vals.get(n))}")
    if cj(ign) != cj(st.get("ignored")):
        probs.append("the ignored events differ")
    for label, other in (("reverse arrival order", list(reversed(ev))), ("every event repeated", ev + copy.deepcopy(ev))):
        if cj(derive(law, other)[0]) != cj(vals):
            probs.append(f"the state changes under {label}")
    if probs:
        print("REJECTED")
        for p in probs:
            print("  " + p)
        return 1
    print(f"VERIFIED  {len(vals)} components from {len(ev)} events; the same in reverse order and with every event "
          "repeated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
