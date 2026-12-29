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

  I7  scoped confidentiality never manufactures global authority: an action marked executable in a reader's report is
      AUTHORIZED in every complete history compatible with that reader's view (the view plus any hidden latest
      statement by a party the law lets hold a confidential position), and in an internal report exactly the
      AUTHORIZED actions are executable
  I8  (with --releases LOG.json) confidentiality composes: replaying the reader's release history, every answer the
      gate gave is the record's answer, every answer was allowed by the CUMULATIVE policy given everything released
      before it, every refusal was required by it, and each test depended only on what the reader already knew
  T   (with --compaction CERT.json) a compaction certified for a class of futures decides every action exactly as the
      full record does, today and in every listed future (added events, a changed law, added actions)

Grant components are not re-derived (their chains are checked by contradish/kernel_check.py). Plans are not checked.

    python3 integrate_check.py CASE.json REPORT.json [--reader R] [--declassify ...] [--releases LOG.json]
                               [--compaction CERT.json]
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


HIDDEN_AT = "9999-12-31"


def confidential(law, name):
    c = law["components"][name]
    if isinstance(c.get("confidential"), list):
        return list(c["confidential"])
    conf = law.get("confidential")
    if isinstance(conf, dict) and name in conf:
        return list(conf[name])
    return sorted(set(c.get("owners") or []) | set(c.get("roots") or []))


def hidden_options(law, name, party):
    c = law["components"][name]
    base = {"target": name, "by": party, "at": HIDDEN_AT}
    if c["kind"] == "fact":
        return [dict(base, op="observe", value=v) for v in (True, False)]
    if c["kind"] == "rule":
        vals = list(c["values"]) if "values" in c else ["permit", "forbid", 0]
        return [dict(base, op="set", value=v) for v in vals] + [dict(base, op="withdraw")]
    return []


def needs_of(a):
    return [a["rule"]] + list(a.get("requires", [])) + ([a["limit"]] if a.get("limit") else [])


def completions(law, events, reader, needs):
    import itertools
    vis = admit(visible(events, reader))
    slots = []
    for n in needs:
        for p in confidential(law, n):
            if p != reader:
                opts = hidden_options(law, n, p)
                if opts:
                    slots.append([None] + opts)
    for combo in itertools.product(*slots):
        yield vis + [dict(e, id=f"hidden:{i}") for i, e in enumerate(combo) if e is not None]


def check_scope(case, rep, reader):
    """I7."""
    law, events, actions = case["law"], case["events"], case["actions"]
    fails = []
    auth = rep.get("authority")
    if auth is None:
        return ["I7: the report has no authority section (scope and executability of each decision)"]
    for e in events:
        target = e.get("target")
        if e.get("confirms"):                 # a confirmation states its subject's position on what it confirms
            target = next((x.get("target") for x in events
                           if x.get("id") == e["confirms"] and x.get("by") == e.get("by")), None)
        c = law["components"].get(target)
        if c and e.get("private_to") and e.get("by") in (set(c.get("owners") or []) | set(c.get("roots") or [])) \
                and e.get("by") not in confidential(law, target):
            fails.append(f"I7: event {e.get('id')} is private, but the law does not let {e.get('by')} hold a "
                         f"confidential position on {target}; executability in any reader's view rests on that")
    full_comps, _, _ = derive(law, admit(events))
    for a in actions:
        if "rule" not in a:
            continue
        got = auth.get(a["name"], {})
        want_scope = "complete" if reader is None else "reader"
        if got.get("scope") != want_scope:
            fails.append(f"I7: {a['name']} has scope {got.get('scope')!r}, expected {want_scope!r}")
        if reader is None:
            if bool(got.get("executable")) != (decide(law, full_comps, a)["status"] == "AUTHORIZED"):
                fails.append(f"I7: internal executability of {a['name']} disagrees with the record")
            continue
        if got.get("executable"):
            for h in completions(law, events, reader, needs_of(a)):
                d = decide(law, derive(law, h)[0], a)
                if d["status"] != "AUTHORIZED":
                    hid = [(e["target"], e["by"], e.get("value", e.get("op"))) for e in h
                           if str(e.get("id", "")).startswith("hidden:")]
                    fails.append(f"I7: {a['name']} is marked executable for {reader}, but a compatible complete "
                                 f"history with hidden statements {hid} gives {d['status']}")
                    break
    return fails


def outcome(law, world, a):
    d = decide(law, derive(law, admit(world))[0], a)
    return ["EXECUTE"] if d["status"] == "AUTHORIZED" else ["DENY"] if d["status"] == "PROHIBITED" else \
        ["CONSULT", d["ask"]]


def position(law, world, target, party):
    _, hist, _ = derive(law, admit(world))
    h = hist.get(target, {}).get(party, [])
    return canon(h[-1]) if h and "value" in h[-1] and not h[-1].get("withdrawn") else None


def check_releases(case, log):
    """I8: replay a reader's release history against the cumulative policy."""
    law, actions = case["law"], {a["name"]: a for a in case["actions"]}
    worlds, truth, pol = log["worlds"], log["truth"], log.get("policy", {})
    budget = pol.get("budget")
    protect = [tuple(x) for x in pol.get("protect", [])]
    fails, Kset = [], list(range(len(worlds)))
    for step, entry in enumerate(log["log"]):
        a = actions.get(entry["action"])
        if a is None or "rule" not in a:
            fails.append(f"I8: step {step}: unknown or non-rule action {entry['action']!r}")
            continue
        outs = {i: canon(outcome(law, worlds[i], a)) for i in Kset}
        ok = True
        for i in Kset:
            cls = [j for j in Kset if outs[j] == outs[i]]
            if budget is not None and len(cls) < len(worlds) * 2.0 ** -budget - 1e-9:
                ok = False
            for (t, p) in protect:
                before = {position(law, worlds[j], t, p) for j in Kset}
                after = {position(law, worlds[j], t, p) for j in cls}
                if len(before) > 1 and len(after) == 1:
                    ok = False
        if entry["outcome"] == "withheld":
            if ok:
                fails.append(f"I8: step {step}: {entry['action']} was withheld, but releasing it was within the "
                             f"cumulative policy (an unnecessary refusal)")
            continue
        if not ok:
            fails.append(f"I8: step {step}: {entry['action']} was released, but the cumulative policy forbids it "
                         f"given what was released before")
        if canon(entry["outcome"]) != canon(outcome(law, worlds[truth], a)):
            fails.append(f"I8: step {step}: the gate answered {entry['outcome']}, the record gives "
                         f"{outcome(law, worlds[truth], a)}")
        o = canon(outcome(law, worlds[truth], a))
        Kset = [i for i in Kset if outs[i] == o]
    if truth not in Kset:
        fails.append("I8: the true world is not consistent with the released answers")
    return fails


def check_compaction(case, cert):
    """T: a compaction decides alike, today and in every listed future."""
    law, events, actions = case["law"], case["events"], case["actions"]
    kept_ids = set(cert["kept"])
    kept = [e for e in events if e.get("id") in kept_ids]
    fails = []
    for k, s in enumerate([{"events": []}] + list(cert.get("scenarios", []))):
        L2 = s.get("law") or law
        acts = [a for a in actions if "rule" in a] + list(s.get("actions", []))
        full_c = derive(L2, admit(events + list(s.get("events", []))))[0]
        kept_c = derive(L2, admit(kept + list(s.get("events", []))))[0]
        for a in acts:
            d1, d2 = decide(L2, full_c, a), decide(L2, kept_c, a)
            if d1 != d2:
                fails.append(f"T: future {k}: {a['name']} is {d2} from the compaction, {d1} from the record")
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
    fails = check(case, rep, reader, declassify) + check_scope(case, rep, reader)
    extra = []
    if "--releases" in argv:
        with open(argv[argv.index("--releases") + 1], encoding="utf-8") as f:
            fails += check_releases(case, json.load(f))
        extra.append("I8")
    if "--compaction" in argv:
        with open(argv[argv.index("--compaction") + 1], encoding="utf-8") as f:
            fails += check_compaction(case, json.load(f))
        extra.append("T")
    if fails:
        print(f"FAIL ({len(fails)})")
        for x in fails:
            print("  " + x)
        return 1
    print("OK: I1-I5 and I7" + "".join(f", {x}" for x in extra) + " hold for this report")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
