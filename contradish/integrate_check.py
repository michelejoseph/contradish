"""
contradish/integrate_check.py -- check an integration report against its record, with the standard library and no
contradish code (docs/WITHOUT_ERASURE.md, "The contract").

    python3 integrate_check.py CASE.json REPORT.json [--reader R] [--declassify a1=status,a2=decision]

CASE is {"law", "events", "actions"} with actions given as data ({"name", "rule", "requires"?, "limit"?, "amount"?});
REPORT is what `contradish integrate run --json` wrote. Exit 0 if every check passes, 1 otherwise, with each failure.

What is checked, by re-deriving everything from the record independently:

  I1  every standing position the reader may see is in the report with its holder (unified, settled or distinct),
      and every statement of every holder is in its revision history, in order
  I2  no disagreement is shown as agreement: a rule component whose standing positions differ is never "unified";
      it is "settled" only by a declared precedence, otherwise "distinct" with every position
  I3  no unconfirmed interpretation (an event with "via" naming someone other than "by") counts as its subject's
      position; each is listed as not in effect
  I4  for a reader: every section is what the reader's own view gives (positions, history, disagreement markers,
      not-in-effect list, decisions, whom to ask), no counts are reported, no event the reader may not see is named,
      and anything else that reaches the reader is listed under "declassified" exactly as requested
  I5  the report says which completeness it has: "internal" without a reader, "reader-relative" with one

Grant components are not re-derived (their chains are checked by contradish/kernel_check.py). Plans are not checked.
"""
from __future__ import annotations

import json
import sys


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))


def visible(events, reader):
    return events if reader is None else [e for e in events if not e.get("private_to") or reader in e["private_to"]]


def interpretations(events):
    conf = {(e.get("by"), e.get("confirms")) for e in events if e.get("confirms")}
    return {e["id"]: (e.get("by"), e["id"]) in conf for e in events
            if e.get("via") and e.get("via") != e.get("by") and not e.get("confirms")}


def admit(events):
    it = interpretations(events)
    return [e for e in events if not e.get("confirms") and not (e.get("id") in it and not it[e["id"]])]


def stands(c, e):
    if c["kind"] == "rule":
        return e.get("op") in ("set", "withdraw") and e.get("by") in c["owners"]
    if c["kind"] == "fact":
        return e.get("op") == "observe" and e.get("by") in c["owners"]
    return False


def order(e):
    return (str(e.get("at") or ""), str(e.get("id")))


def derive(law, events):
    """components: {name: ("unified", value, holders) | ("settled", value, holders, overruled) | ("distinct", positions)
    | ("none",)}, history, ignored ids."""
    comps, history, ignored = {}, {}, set()
    seen_ids = {}
    for e in events:
        seen_ids.setdefault(e.get("id"), e)
    for e in events:
        c = law["components"].get(e.get("target"))
        if c is None or (c["kind"] in ("rule", "fact") and not stands(c, e)):
            ignored.add(e.get("id"))
    for name, c in law["components"].items():
        if c["kind"] not in ("rule", "fact"):
            continue
        es = sorted([e for e in events if e.get("target") == name and stands(c, e)], key=order)
        h = {}
        for e in es:
            h.setdefault(e["by"], []).append({"withdrawn": True, "at": e.get("at"), "id": e.get("id")}
                                             if e.get("op") == "withdraw" else
                                             {"value": e.get("value"), "at": e.get("at"), "id": e.get("id")})
        if h:
            history[name] = h
        pos = {p: x[-1]["value"] for p, x in h.items() if "value" in x[-1]}
        if c["kind"] == "rule":
            if not pos:
                v = c.get("initial")
                comps[name] = ("unified", v, ["(initial value)"]) if v is not None else ("none",)
                continue
            vals = {canon(v) for v in pos.values()}
            if len(vals) == 1:
                v = next(iter(pos.values()))
                comps[name] = ("unified", v, sorted(pos))
                continue
            winner = next((o for o in c.get("precedence") or [] if o in pos), None)
            if winner is None:
                comps[name] = ("distinct", pos)
            else:
                v = pos[winner]
                comps[name] = ("settled", v, sorted(p for p, x in pos.items() if canon(x) == canon(v)),
                               {p: x for p, x in pos.items() if canon(x) != canon(v)})
        else:
            obs = [e for e in es]
            if not obs:
                comps[name] = ("none",)
                continue
            top = max(str(e.get("at") or "") for e in obs)
            at_top = [e for e in obs if str(e.get("at") or "") == top]
            if len({canon(e["value"]) for e in at_top}) > 1:
                comps[name] = ("distinct", {e["by"]: e["value"] for e in at_top})
                continue
            v = at_top[0]["value"]
            holders = sorted(p for p, x in pos.items() if canon(x) == canon(v))
            others = {p: x for p, x in pos.items() if canon(x) != canon(v)}
            comps[name] = ("settled", v, holders, others) if others else ("unified", v, holders)
    return comps, history, ignored


def decide(law, comps, a):
    """Decision of a data-spec rule action from derived components (contradish.rewrite.rule_action's semantics)."""
    def value(n):
        k = comps.get(n, ("none",))
        return k[1] if k[0] in ("unified", "settled") else None

    def unsettled(n):
        return comps.get(n, ("none",))[0] == "distinct"
    rule, owners = a["rule"], sorted(law["components"][a["rule"]]["owners"])
    needs = [rule] + list(a.get("requires", [])) + ([a["limit"]] if a.get("limit") else [])
    if any(unsettled(n) for n in needs):
        alts = {}
        for n in needs:
            if unsettled(n):
                alts[n] = sorted({canon(x) for x in comps[n][1].values()})
        outs, asks = set(), set()
        import itertools
        for combo in itertools.product(*[[(n, json.loads(v)) for v in vs] for n, vs in alts.items()]):
            over = dict(combo)
            outs.add(canon(_decide_plain(law, a, owners, lambda n: over.get(n, value(n)))))
        for n in alts:
            asks |= set(comps[n][1])
        if len(outs) > 1:
            return {"status": "UNRESOLVED", "ask": sorted(asks)}
        return json.loads(next(iter(outs)))
    return _decide_plain(law, a, owners, value)


def _decide_plain(law, a, owners, value):
    r = value(a["rule"])
    if r == "forbid":
        return {"status": "PROHIBITED", "ask": []}
    if r != "permit":
        return {"status": "UNRESOLVED", "ask": owners}
    for f in a.get("requires", []):
        if value(f) is None:
            return {"status": "UNRESOLVED", "ask": sorted(law["components"][f]["owners"])}
        if value(f) is not True:
            return {"status": "UNRESOLVED", "ask": owners}
    lim = value(a["limit"]) if a.get("limit") else None
    amt = a.get("amount")
    if lim is not None and amt is not None and (isinstance(lim, bool) or not isinstance(lim, (int, float))
                                                or amt > lim):
        return {"status": "UNRESOLVED", "ask": sorted(law["components"][a["limit"]]["owners"])}
    return {"status": "AUTHORIZED", "ask": []}


def check(case, rep, reader=None, declassify=None):
    law, events, actions = case["law"], case["events"], case["actions"]
    fails = []
    view = visible(events, reader)
    it = interpretations(events)
    adm = admit(view)
    comps, history, ignored = derive(law, adm)
    want_mode = "internal" if reader is None else "reader-relative"
    if rep.get("completeness") != want_mode:
        fails.append(f"I5: completeness is {rep.get('completeness')!r}, expected {want_mode!r}")
    shown = {}
    for n, u in rep.get("unified", {}).items():
        if "value" in u:
            shown[n] = ("unified", u["value"], sorted(u["held_by"]))
    for n, d in rep.get("settled", {}).items():
        shown[n] = ("settled", d["value"], sorted(d["held_by"]), d["overruled"])
    for n, d in rep.get("distinct", {}).items():
        if "positions" in d:
            shown[n] = ("distinct", d["positions"])
    for n, k in comps.items():
        if k[0] == "none":
            continue
        got = shown.get(n)
        if got is None or canon(list(got)) != canon(list(k)):
            tag = "I2" if k[0] == "distinct" or (got and got[0] == "unified" and k[0] != "unified") else "I1"
            fails.append(f"{tag}: component {n}: report {got!r}, record gives {k!r}")
    for n, got in shown.items():
        if comps.get(n, ("none",))[0] == "none":
            fails.append(f"I1: component {n} shown as {got[0]} but no visible standing position exists")
    if canon(rep.get("history", {})) != canon(history):
        fails.append("I1: revision history differs from the record")
    vis_ids = {e.get("id") for e in view}
    unconf = {i for i, ok in it.items() if not ok and i in vis_ids}
    listed = {x["event"] for x in rep.get("not_in_effect", [])}
    for i in unconf - listed:
        fails.append(f"I3: unconfirmed interpretation {i} is not listed as not in effect")
    for i in ignored - listed:
        fails.append(f"I1: event {i}, said without standing, is not kept as not in effect")
    for n, hs in rep.get("history", {}).items():
        for p, h in hs.items():
            for x in h:
                if x.get("id") in unconf:
                    fails.append(f"I3: interpretation {x['id']} appears as {p}'s statement on {n}")
    for a in actions:
        if "rule" not in a:
            continue
        want = decide(law, comps, a)
        got = rep.get("decisions", {}).get(a["name"])
        if got != want:
            fails.append(f"I4: decision for {a['name']}: report {got}, the {'reader view' if reader else 'record'} "
                         f"gives {want}")
    if reader is not None:
        if "counts" in rep:
            fails.append("I4: a reader's report contains counts")
        hidden = {e.get("id") for e in events} - vis_ids
        text = canon({k: v for k, v in rep.items() if k != "declassified"})
        for i in hidden:
            if i and canon(i) in text:
                fails.append(f"I4: the report names event {i}, which the reader may not see")
        req = declassify or {}
        got = {d["action"]: d for d in rep.get("declassified", [])}
        if set(got) != set(req):
            fails.append(f"I4: declassified {sorted(got)}, requested {sorted(req)}")
        full_comps, _, _ = derive(law, admit(events))
        for a in actions:
            if a["name"] in got and "rule" in a:
                want = decide(law, full_comps, a)
                d = got[a["name"]]
                if d["status"] != want["status"] or (req.get(a["name"]) == "decision" and d.get("ask") != want["ask"]):
                    fails.append(f"I4: declassified {a['name']} is {d}, the record gives {want}")
                if req.get(a["name"]) == "status" and "ask" in d:
                    fails.append(f"I4: {a['name']} was declassified as status only but whom to ask was released")
    elif "counts" not in rep:
        fails.append("I5: an internal report should carry counts")
    return fails


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    reader, declassify = None, None
    if "--reader" in argv:
        reader = argv[argv.index("--reader") + 1]
    if "--declassify" in argv:
        declassify = dict(x.split("=") for x in argv[argv.index("--declassify") + 1].split(","))
    with open(argv[0], encoding="utf-8") as f:
        case = json.load(f)
    with open(argv[1], encoding="utf-8") as f:
        rep = json.load(f)
    fails = check(case, rep, reader, declassify)
    if fails:
        print(f"FAIL ({len(fails)})")
        for x in fails:
            print("  " + x)
        return 1
    print("OK: I1-I5 hold for this report")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
