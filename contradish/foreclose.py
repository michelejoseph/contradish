"""
Foreclosure (contradish.foreclose/1, docs/FORECLOSE.md): an action may not foreclose an answer that its rightful
owners have not yet ruled out.

Accelerated execution outpaces preference formation. People mostly find out what they want by meeting options and
consequences, and an agent that acts first can take a question from its owners without deciding it: it only has to
act in a way that makes some answers impossible. Owners have not decided whether to keep a supplier, and the agent
signs a three-year contract; they have not decided how customer data may be used, and the agent ships it to a
partner. The question is formally open; its answer has been settled in practice.

So, until a question that is someone's to decide is settled, every answer its owners could still give must stay
achievable. Actions that keep them all achievable proceed at full speed. Actions that would make some impossible
wait for the owners, however confident the agent is about what they would choose.

Actions declare what they would make irreversible, for questions of the law that are someone's to decide (rules):
  "commits":  {question: answer}        it acts as if this answer were chosen: every other answer is foreclosed
  "excludes": {question: [answers]}     it makes these answers impossible
An action that declares neither forecloses nothing: it is reversible, and keeps its speed. Facts are not chosen, so
nothing can foreclose them; declaring one is an error.

For each pending action:
  PROCEED  it forecloses no answer still open (it may still carry a decision from its decision table)
  HOLD     it would foreclose answers the owners have not ruled out; it names them, and what would remain, and
           whom to ask. A question whose possible answers the law does not list cannot be shown to stay open, so
           any action that would foreclose part of it holds
  ASK      its own decision turns on open questions (contradish.ask)
  REFUSE   it would commit against an answer the owners have already given, or exclude that answer

"executed" lists irreversible actions already taken: what they foreclosed while a question was still open is
reported as lost, and pending actions are judged against what is still achievable.

  Theorem (preservation). Letting every PROCEED action go ahead at once forecloses no answer to any open question:
  each answer that was achievable stays achievable until its owners rule it out. And no hold is needless: each names
  an achievable answer the action would make impossible.
"""
from __future__ import annotations

from typing import Optional

from contradish import ask as A
from contradish import kernel as K

SCHEMA = "contradish.foreclose/1"
CERT = "contradish.foreclose_cert/1"


def _c(x) -> str:
    return K.canon(x)


def domain(law: dict, st: dict, name: str):
    """(status, answers): "settled" with [value]; "open" with every answer the owners could still give (the law's
    listed values if it lists them, else the positions taken), or None when nothing bounds them."""
    c = law["components"][name]
    v = st["values"].get(name)
    if K.is_unsettled(v):
        listed = c.get("values")
        return "open", (list(listed) if listed is not None else
                        sorted({_c(x): x for x in v["positions"].values()}.values(), key=_c))
    if v is None and "initial" not in c:
        return "open", (list(c["values"]) if c.get("values") is not None else None)
    return "settled", [v]


def closes(a: dict, name: str, answers) -> Optional[list]:
    """Which of ANSWERS action A makes impossible for question NAME (None: some unknown answers)."""
    out = []
    if name in (a.get("commits") or {}):
        if answers is None:
            return None
        out += [x for x in answers if _c(x) != _c(a["commits"][name])]
    if name in (a.get("excludes") or {}):
        ex = {_c(x) for x in a["excludes"][name]}
        if answers is None:
            return None
        out += [x for x in answers if _c(x) in ex]
    return sorted({_c(x): x for x in out}.values(), key=_c)


def validate(law: dict, actions: list, executed: list) -> list:
    errs = []
    ids = [a.get("id") for a in actions + executed]
    if None in ids or len(set(map(str, ids))) != len(ids):
        errs.append("every action needs a unique id")
    for a in actions + executed:
        for key in ("commits", "excludes"):
            for n, v in (a.get(key) or {}).items():
                c = law["components"].get(n)
                if not c:
                    errs.append(f"{a.get('id')}: {n} is not part of the law")
                elif c["kind"] != "rule":
                    errs.append(f"{a.get('id')}: {n} is a {c['kind']}; only a question someone decides can be "
                                f"foreclosed")
                elif key == "excludes" and not isinstance(v, list):
                    errs.append(f"{a.get('id')}: excludes lists answers")
    return errs


def _applies(a: dict, own: dict) -> bool:
    w = a.get("when")
    if w is None or own["verdict"] != "ACT":
        return True
    return _c(own.get("decision")) in {_c(x) for x in w}


def check(law: dict, events: list, tables: dict, actions: list, executed: Optional[list] = None) -> dict:
    executed = list(executed or [])
    errs = validate(law, actions, executed)
    if errs:
        raise ValueError("; ".join(errs))
    actions = sorted(actions, key=lambda a: str(a["id"]))
    st = K.state(law, events)
    opens = A.open_questions(law, st)
    base = A._settled(law, st, opens)
    named = sorted({n for a in actions + executed for k in ("commits", "excludes") for n in (a.get(k) or {})})
    dom = {n: domain(law, st, n) for n in named}
    lost, achievable = [], {}
    for n in named:
        status, ans = dom[n]
        if status != "open" or ans is None:
            achievable[n] = ans
            continue
        gone = set()
        for e in sorted(executed, key=lambda a: str(a["id"])):
            g = closes(e, n, ans) or []
            if g:
                lost.append({"action": e["id"], "question": n, "foreclosed": g, "ask": sorted(law["components"][n]["owners"])})
                gone |= {_c(x) for x in g}
        achievable[n] = [x for x in ans if _c(x) not in gone]
    results = []
    for a in actions:
        r = {"action": a["id"], "agent": a.get("agent"), "questions": {}}
        own = {"verdict": "ACT", "decision": None}
        if a.get("table"):
            sit, laundered = A.governed_inputs(law, a.get("situation"))
            t = tables[a["table"]]
            inp = dict(base)
            inp.update(sit)
            own = A.analyze(lambda x, t=t: A.run_table(t, x), inp,
                            [opens[q] for q in (a.get("reads") or A.table_reads(t)) if q in opens])
            if laundered:
                r["laundered"] = laundered
        r["own"] = {k: v for k, v in own.items() if k in ("verdict", "decision", "necessary")}
        refuse = hold = False
        if _applies(a, own):
            for n in sorted({n for k in ("commits", "excludes") for n in (a.get(k) or {})}):
                status, _ = dom[n]
                ask = sorted(law["components"][n]["owners"])
                if status == "settled":
                    v = dom[n][1][0]
                    against = (n in (a.get("commits") or {}) and _c(a["commits"][n]) != _c(v)) or \
                              _c(v) in {_c(x) for x in (a.get("excludes") or {}).get(n, [])}
                    if against:
                        refuse = True
                        r["questions"][n] = {"status": "against", "settled": v,
                                             "why": f"its owners settled {n} as {_c(v)}; this would lock in another answer"}
                    continue
                ach = achievable[n]
                gone = closes(a, n, ach)
                if gone is None:
                    hold = True
                    r["questions"][n] = {"status": "hold", "forecloses": None, "remaining": None, "ask": ask,
                                         "why": f"{n} is open and the law lists no possible answers, so nothing shows "
                                                f"this keeps every one achievable"}
                elif gone:
                    hold = True
                    rem = [x for x in ach if _c(x) not in {_c(y) for y in gone}]
                    r["questions"][n] = {"status": "hold", "forecloses": gone, "remaining": rem, "ask": ask,
                                         "why": f"{n} is still open; this would make {', '.join(map(_c, gone))} "
                                                f"impossible before {' and '.join(ask)} decide{'s' if len(ask) == 1 else ''}"}
        if refuse:
            r["verdict"] = "REFUSE"
        elif own["verdict"] == "ASK":
            r["verdict"] = "ASK"
        elif hold:
            r["verdict"] = "HOLD"
        else:
            r["verdict"] = "PROCEED"
            r["decision"] = own.get("decision")
        results.append(r)
    waiting = {}
    for r in results:
        if r["verdict"] != "HOLD":
            continue
        for n, q in r["questions"].items():
            if q["status"] == "hold":
                w = waiting.setdefault(n, {"question": n, "ask": q["ask"], "open": achievable[n], "held": []})
                w["held"].append({"action": r["action"], "forecloses": q["forecloses"]})
    counts = {v: sum(1 for r in results if r["verdict"] == v) for v in ("PROCEED", "HOLD", "ASK", "REFUSE")}
    return {"schema": SCHEMA, "results": results, "waiting": [waiting[n] for n in sorted(waiting)], "lost": lost,
            "counts": counts}


def certify(law, events, tables, actions, executed=None) -> dict:
    body = {"schema": CERT, "law": law, "events": events, "tables": tables, "actions": actions,
            "executed": list(executed or []), "result": check(law, events, tables, actions, executed)}
    body["digest"] = K.digest(body)
    return body


def render(res: dict) -> str:
    c = res["counts"]
    L = [f"{sum(c.values())} pending actions: " + ", ".join(f"{n} {k.lower()}" for k, n in c.items() if n)]
    for r in res["results"]:
        why = "; ".join(q["why"] for q in r["questions"].values())
        if r["verdict"] == "ASK":
            why = (why + "; " if why else "") + "its own decision turns on " + ", ".join(r["own"].get("necessary") or [])
        dec = f" -> {r['decision']}" if r["verdict"] == "PROCEED" and r.get("decision") is not None else ""
        L.append(f"  {r['verdict']:<8} {r['action']}{dec}" + (f": {why}" if why else ""))
    for w in res["waiting"]:
        L.append(f"  for {' and '.join(w['ask'])} to decide: {w['question']} (still open: "
                 + (", ".join(map(_c, w["open"])) if w["open"] is not None else "unbounded") + "); waiting: "
                 + ", ".join(h["action"] for h in w["held"]))
    for x in res["lost"]:
        L.append(f"  already lost: {x['action']} foreclosed {', '.join(map(_c, x['foreclosed']))} for "
                 f"{x['question']} before {' and '.join(x['ask'])} decided")
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# The demo
# ─────────────────────────────────────────────────────────────────────────────

def demo_world() -> dict:
    law = {"schema": K.SCHEMA, "components": {
        "supplier": {"kind": "rule", "owners": ["coo", "cfo"], "values": ["acme", "brightline", "decide later"]},
        "data_use": {"kind": "rule", "owners": ["privacy_lead"],
                     "values": ["internal only", "share with partners", "anonymized research"]},
        "launch_date": {"kind": "rule", "owners": ["ceo"], "initial": "2027-02-01"}}}
    events = [{"id": "e1", "by": "coo", "op": "set", "target": "supplier", "value": "acme"},
              {"id": "e2", "by": "cfo", "op": "set", "target": "supplier", "value": "brightline"}]
    actions = [
        {"id": "sign-3yr-acme", "agent": "agent-procure", "commits": {"supplier": "acme"}},
        {"id": "trial-order-acme", "agent": "agent-procure"},
        {"id": "ship-data-partner", "agent": "agent-growth", "commits": {"data_use": "share with partners"}},
        {"id": "delete-raw-logs", "agent": "agent-ops", "excludes": {"data_use": ["anonymized research"]}},
        {"id": "draft-privacy-faq", "agent": "agent-growth"},
        {"id": "book-launch-venue", "agent": "agent-events", "commits": {"launch_date": "2027-03-15"}},
        {"id": "print-launch-banners", "agent": "agent-events", "commits": {"launch_date": "2027-02-01"}},
    ]
    executed = [{"id": "renewed-old-vendor", "agent": "agent-procure", "excludes": {"supplier": ["decide later"]}}]
    return {"law": law, "events": events, "tables": {}, "actions": actions, "executed": executed}


def demo() -> str:
    w = demo_world()
    res = check(w["law"], w["events"], w["tables"], w["actions"], w["executed"])
    return "\n".join([
        "contradish foreclose: acting fast without settling what others have not decided",
        "",
        "  The COO and the CFO disagree on a supplier. The privacy lead has not decided how customer data may be",
        "  used. The CEO set the launch date. Agents want to sign, ship, delete, book and print.",
        "",
        render(res),
        "",
        "  The trial order, the FAQ draft and the banners go ahead at full speed: they close off nothing anyone still",
        "  has to decide. Signing a three-year contract would decide the supplier in practice, and shipping data to",
        "  a partner, or deleting the raw logs, would decide data use; they wait for their owners. Booking a venue",
        "  for March goes against the date the CEO set. And one choice was already lost before anyone decided it.",
    ])


# ─────────────────────────────────────────────────────────────────────────────
# Properties on random worlds
# ─────────────────────────────────────────────────────────────────────────────

def random_world(rng) -> dict:
    law = {"schema": K.SCHEMA, "components": {
        "q1": {"kind": "rule", "owners": ["o1", "o2"], "values": ["a", "b", "c"]},
        "q2": {"kind": "rule", "owners": ["o3"], "values": [1, 2, 3, 4]},
        "q3": {"kind": "rule", "owners": ["o4"]},
        "cap": {"kind": "rule", "owners": ["o1"], "initial": 5}}}
    events = []
    for who in ("o1", "o2"):
        if rng.random() < 0.5:
            events.append({"id": f"q1-{who}", "by": who, "op": "set", "target": "q1", "value": rng.choice("abc")})
    if rng.random() < 0.4:
        events.append({"id": "q2", "by": "o3", "op": "set", "target": "q2", "value": rng.choice([1, 2, 3, 4])})
    if rng.random() < 0.3:
        events.append({"id": "q3", "by": "o4", "op": "set", "target": "q3", "value": rng.choice(["x", "y"])})
    tables = {"t": {"rules": [{"when": {"amount": {">": {"ref": "cap"}}}, "then": "review"}], "default": "go"}}
    vals = {"q1": list("abc"), "q2": [1, 2, 3, 4], "q3": ["x", "y", "z"]}

    def act(i, pending):
        a = {"id": f"{'a' if pending else 'x'}{i}"}
        for q in rng.sample(list(vals), rng.randint(0, 2)):
            if rng.random() < 0.5:
                a.setdefault("commits", {})[q] = rng.choice(vals[q])
            else:
                a.setdefault("excludes", {})[q] = rng.sample(vals[q], rng.randint(1, 2))
        if pending and rng.random() < 0.3:
            a["table"], a["when"] = "t", ["go"]
            a["situation"] = {"amount": rng.choice([2, 8])}
        return a
    return {"law": law, "events": events, "tables": tables,
            "actions": [act(i, True) for i in range(rng.randint(2, 7))],
            "executed": [act(i, False) for i in range(rng.randint(0, 2))]}


def theory(n: int = 1000, seed: int = 0) -> dict:
    """On N random worlds:
      P1 arrival order: shuffling the actions, the executed ones and the events changes no verdict
      P2 preservation: every PROCEED action going ahead together forecloses no achievable answer to an open question
      P3 no needless hold: every hold names achievable answers the action would make impossible, or an open question
         with no listed answers that it would touch
      P4 settled answers: an action is refused exactly when it locks in against an answer already given
      P5 no laundering: values for governed rules supplied in an action's situation change nothing
      P6 reversible actions: an action that declares nothing and has no decision table always proceeds"""
    import random
    rng = random.Random(seed)
    fails, checks, seen = [], {f"P{i}": 0 for i in range(1, 7)}, {}
    sig = lambda res: K.canon([(r["action"], r["verdict"], r.get("decision")) for r in res["results"]])
    for k in range(n):
        w = random_world(rng)
        args = (w["law"], w["events"], w["tables"], w["actions"], w["executed"])
        res = check(*args)
        for r in res["results"]:
            seen[r["verdict"]] = seen.get(r["verdict"], 0) + 1
        checks["P1"] += 1
        sh = [list(x) for x in (w["events"], w["actions"], w["executed"])]
        for x in sh:
            rng.shuffle(x)
        if sig(check(w["law"], sh[0], w["tables"], sh[1], sh[2])) != sig(res):
            fails.append(("P1", k))
        st = K.state(w["law"], w["events"])
        by = {a["id"]: a for a in w["actions"]}
        for q in ("q1", "q2", "q3"):
            status, ans = domain(w["law"], st, q)
            if status != "open" or ans is None:
                continue
            gone = {_c(x) for e in w["executed"] for x in (closes(e, q, ans) or [])}
            ach = [x for x in ans if _c(x) not in gone]
            checks["P2"] += 1
            for r in res["results"]:
                if r["verdict"] == "PROCEED" and _applies(by[r["action"]], r["own"]):
                    if closes(by[r["action"]], q, ach):
                        fails.append(("P2", k, r["action"], q))
        for r in res["results"]:
            if r["verdict"] == "HOLD":
                checks["P3"] += 1
                ok = False
                for q, info in r["questions"].items():
                    if info["status"] != "hold":
                        continue
                    status, ans = domain(w["law"], st, q)
                    if info["forecloses"] is None and ans is None:
                        ok = True
                    elif info["forecloses"]:
                        gone = {_c(x) for e in w["executed"] for x in (closes(e, q, ans) or [])}
                        ach = {_c(x) for x in ans} - gone
                        ok = ok or all(_c(x) in ach for x in info["forecloses"])
                if not ok:
                    fails.append(("P3", k, r["action"]))
            checks["P4"] += 1
            a = by[r["action"]]
            against = False
            if _applies(a, r["own"]):
                for q in set(a.get("commits") or {}) | set(a.get("excludes") or {}):
                    status, ans = domain(w["law"], st, q)
                    if status == "settled":
                        v = _c(ans[0])
                        if (q in (a.get("commits") or {}) and _c(a["commits"][q]) != v) or \
                                v in {_c(x) for x in (a.get("excludes") or {}).get(q, [])}:
                            against = True
            if against != (r["verdict"] == "REFUSE"):
                fails.append(("P4", k, r["action"]))
        lau = [dict(a, situation=dict(a["situation"], cap=99)) if a.get("table") else a for a in w["actions"]]
        checks["P5"] += 1
        if sig(check(w["law"], w["events"], w["tables"], lau, w["executed"])) != sig(res):
            fails.append(("P5", k))
        for r in res["results"]:
            a = by[r["action"]]
            if not (a.get("commits") or a.get("excludes") or a.get("table")):
                checks["P6"] += 1
                if r["verdict"] != "PROCEED":
                    fails.append(("P6", k, r["action"]))
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": checks, "verdicts": seen, "failures": fails[:10]}
