"""
Composing independent agents' actions (contradish.compose/1, docs/COMPOSE.md).

Agents that are each checked alone can still do together what nobody authorized:
  each step authorized, the total not    two agents each spend within the budget, and together exceed it
  one party, two duties                  the same person drafts and approves a payment, through two different agents
  authority laundering                   agent B reads a value agent A wrote and uses it as if an owner had set it
  races                                  whichever agent acts first wins a choice that belonged to the owners

compose takes every pending action of every agent, with what each would use or do if it proceeds, and the joint
invariants the owners declared (limits on shared resources, separation of duties). For each action:

  PROCEED  it may go ahead whatever the others do: with any set of the other pending actions that can go ahead
           together, it still keeps every invariant
  HOLD     some set of the others that could go ahead would break an invariant with it; which of them go ahead is the
           owners' choice, not a race. The result names a set of the others that it would break the invariant with
  ASK      its own decision turns on open questions (contradish.ask), or the invariant's limit is open and the answer
           decides whether it may go ahead
  REFUSE   it breaks an invariant whatever the others do (it does not fit even alone, or the same party already
           holds a conflicting duty)

Values for governed rules and facts come from the governed state only. An action that supplies one in its situation
(read from another agent, a note, a tool) has it removed and reported as laundered: it changes nothing.

  Theorem (safe composition). The actions that PROCEED, together with any set of the other pending actions that
  keeps every invariant, keep every invariant. So letting every PROCEED action go ahead at once is safe whatever the
  owners decide about the rest, and no HOLD is unnecessary: each comes with a set of the others that breaks an
  invariant with it. Nothing depends on arrival order.
"""
from __future__ import annotations

import itertools
import json
from fractions import Fraction
from typing import Optional

from contradish import ask as A
from contradish import kernel as K

SCHEMA = "contradish.compose/1"
CERT = "contradish.compose_cert/1"
KINDS = ("limit", "separation")
MAX_PENDING = 40


def _q(x) -> Fraction:
    return Fraction(str(x))


def _num(f: Fraction):
    return int(f) if f.denominator == 1 else float(f)


def _fmt(x) -> str:
    x = _num(_q(x))
    return f"{x:,}" if isinstance(x, int) else f"{x:,.2f}"


def validate(law: dict, joint: list, actions: list, committed: list) -> list:
    errs = []
    ids = [a.get("id") for a in actions] + [c.get("id") for c in committed]
    if None in ids or len(set(map(str, ids))) != len(ids):
        errs.append("every pending and committed action needs a unique id")
    if len(actions) > MAX_PENDING:
        errs.append(f"at most {MAX_PENDING} pending actions at once")
    for inv in joint:
        k = inv.get("kind")
        if k not in KINDS:
            errs.append(f"{inv.get('id')}: kind must be one of {', '.join(KINDS)}")
        elif k == "limit":
            L = inv.get("limit")
            if isinstance(L, dict):
                c = law["components"].get(L.get("ref"))
                if not c or c["kind"] not in ("rule", "fact"):
                    errs.append(f"{inv['id']}: the limit refers to {L.get('ref')!r}, not a rule or fact of the law")
            elif not isinstance(L, (int, float)) or not inv.get("owners"):
                errs.append(f"{inv['id']}: a limit is a number with owners (who choose among held actions), "
                            "or {\"ref\": a rule or fact}")
            if not inv.get("resource"):
                errs.append(f"{inv['id']}: a limit needs the resource it limits")
        elif not inv.get("duties") or len(inv["duties"]) < 2 or not inv.get("owners"):
            errs.append(f"{inv['id']}: a separation needs two or more duties and its owners")
    return errs


def _principal(a: dict) -> str:
    return str(a.get("for") or a.get("agent"))


def _owners(inv: dict, law: dict) -> list:
    if inv.get("owners"):
        return sorted(inv["owners"])
    return sorted(law["components"][inv["limit"]["ref"]]["owners"])


def _limits(inv: dict, st: dict, opens: dict):
    """The possible values of the limit, and the open question it rests on (None if settled or a number)."""
    L = inv["limit"]
    if isinstance(L, dict):
        n = L["ref"]
        if n in opens:
            return opens[n]["answers"], opens[n]
        return [st["values"][n]], None
    return [L], None


def _sums(items: list, cap: Fraction) -> dict:
    """{reachable total <= cap: the ids reaching it}, over subsets of ITEMS [(id, amount)] in their given order."""
    out = {Fraction(0): ()}
    for i, amt in items:
        for s, ids in list(out.items()):
            t = s + amt
            if t <= cap and t not in out:
                out[t] = ids + (i,)
    return out


def _effective(a: dict, ind: dict) -> bool:
    """Would its effects apply if it went ahead? Only if its decision is one that uses them (or is still open)."""
    w = a.get("when")
    if w is None or ind["verdict"] != "ACT":
        return True
    return K.canon(ind["decision"]) in {K.canon(x) for x in w}


def _launder(a: dict, law: dict, st: dict, opens: dict) -> tuple:
    sit, out = dict(a.get("situation") or {}), []
    for k in sorted(sit):
        c = law["components"].get(k)
        if c and c["kind"] in ("rule", "fact"):
            v = sit.pop(k)
            gov = "open" if k in opens else st["values"].get(k)
            out.append({"action": a["id"], "agent": a.get("agent"), "input": k, "claimed": v,
                        "source": (a.get("sources") or {}).get(k), "governed": gov,
                        "set_by": sorted(c["owners"]),
                        "why": f"only {', '.join(sorted(c['owners']))} may {'set' if c['kind'] == 'rule' else 'establish'} "
                               f"{k}; the value supplied with the action is ignored"})
    return sit, out


def _individual(a: dict, tables: dict, base: dict, opens: dict, sit: dict) -> dict:
    if not a.get("table"):
        return {"verdict": "ACT", "decision": None, "why": "no decision table: it only uses what it declares"}
    t = tables[a["table"]]
    reads = a.get("reads") or A.table_reads(t)
    inp = dict(base)
    inp.update(sit)
    return A.analyze(lambda x, t=t: A.run_table(t, x), inp, [opens[r] for r in reads if r in opens])


def _limit_status(inv, a, L, committed, others):
    """free / hold (with a witness set) / refuse, for action A under limit value L."""
    r = inv["resource"]
    amt = _q((a.get("uses") or {}).get(r, 0))
    if amt == 0:
        return {"status": "free"}
    room = _q(L) - sum((_q((c.get("uses") or {}).get(r, 0)) for c in committed), Fraction(0))
    if amt > room:
        return {"status": "refuse", "why": f"it needs {_fmt(amt)} of {r}; only {_fmt(max(room, Fraction(0)))} of "
                                           f"{_fmt(L)} is left after what was already committed"}
    items = [(b["id"], _q(b["uses"][r])) for b in others if b["id"] != a["id"] and _q((b.get("uses") or {}).get(r, 0)) > 0]
    sums = _sums(items, room)
    worst = max(sums)
    if amt <= room - worst:
        return {"status": "free"}
    return {"status": "hold", "with": list(sums[worst]),
            "why": f"with {' and '.join(sums[worst])} ({_fmt(worst)} together), it would go {_fmt(worst + amt - room)} "
                   f"over the {_fmt(room)} of {r} left"}


def _sep_status(inv, a, committed, others):
    duties = set(inv["duties"])
    mine = {d: o for d, o in (a.get("duty") or {}).items() if d in duties}
    if not mine:
        return {"status": "free"}
    p = _principal(a)
    for pool, status in ((committed, "refuse"), (others, "hold")):
        for b in pool:
            if b["id"] == a["id"] or _principal(b) != p:
                continue
            for d2, o2 in (b.get("duty") or {}).items():
                for d, o in mine.items():
                    if d2 in duties and d2 != d and o2 == o:
                        via = "" if b.get("agent") == a.get("agent") else \
                            f" (through {b.get('agent')}, not {a.get('agent')})"
                        return {"status": status, "with": [b["id"]],
                                "why": f"{p} {'already holds' if status == 'refuse' else 'would also hold'} the "
                                       f"{d2} of {o}{via}; one party may not both {d2} and {d} it"}
    return {"status": "free"}


def compose(law: dict, events: list, tables: dict, joint: list, actions: list, committed: Optional[list] = None,
            alone: bool = True) -> dict:
    committed = list(committed or [])
    errs = validate(law, joint, actions, committed)
    if errs:
        raise ValueError("; ".join(errs))
    actions = sorted(actions, key=lambda a: str(a["id"]))
    committed = sorted(committed, key=lambda a: str(a["id"]))
    joint = sorted(joint, key=lambda i: str(i["id"]))
    st = K.state(law, events)
    opens = A.open_questions(law, st)
    base = A._settled(law, st, opens)
    ind, laundered, eff = {}, [], {}
    for a in actions:
        sit, lw = _launder(a, law, st, opens)
        laundered += lw
        ind[a["id"]] = _individual(a, tables, base, opens, sit)
        eff[a["id"]] = _effective(a, ind[a["id"]])
    live = [a for a in actions if eff[a["id"]]]

    def statuses(a, pool):
        """{invariant id: status over every possible limit value}"""
        out = {}
        for inv in joint:
            if inv["kind"] == "separation":
                out[inv["id"]] = _sep_status(inv, a, committed, pool)
                continue
            vals, q = _limits(inv, st, opens)
            if vals is None:
                amt = _q((a.get("uses") or {}).get(inv["resource"], 0))
                out[inv["id"]] = {"status": "free"} if amt == 0 else \
                    {"status": "ask", "question": q["id"], "why": f"the limit {q['id']} is {q['why']}"}
                continue
            per = [(L, _limit_status(inv, a, L, committed, pool)) for L in vals]
            kinds = {s["status"] for _, s in per}
            if len(kinds) == 1:
                out[inv["id"]] = per[0][1]
            else:
                out[inv["id"]] = {"status": "ask", "question": q["id"],
                                  "preview": [{"answer": L, "status": s["status"]} for L, s in per],
                                  "why": f"whether it may go ahead depends on {q['id']}, which is open"}
        return out

    # refusals depend only on what was committed and the action itself, so they are settled first
    st0 = {a["id"]: (statuses(a, []) if eff[a["id"]] else {}) for a in actions}
    refused = {i for i, s in st0.items() if any(x["status"] == "refuse" for x in s.values())}
    pool = [a for a in live if a["id"] not in refused]
    results = []
    for a in actions:
        i = a["id"]
        s = statuses(a, pool) if eff[i] else {inv["id"]: {"status": "free"} for inv in joint}
        r = {"action": i, "agent": a.get("agent"), "for": _principal(a), "invariants": s,
             "own": {k: v for k, v in ind[i].items() if k in ("verdict", "decision", "necessary", "why")},
             "laundered": [x["input"] for x in laundered if x["action"] == i]}
        kinds = {x["status"] for x in s.values()}
        if "refuse" in kinds:
            r["verdict"] = "REFUSE"
        elif ind[i]["verdict"] == "ASK" or "ask" in kinds:
            r["verdict"] = "ASK"
            r["questions"] = sorted(set(ind[i].get("necessary") or []) |
                                    {x["question"] for x in s.values() if x["status"] == "ask"})
        elif "hold" in kinds:
            r["verdict"] = "HOLD"
        else:
            r["verdict"] = "PROCEED"
            r["decision"] = ind[i].get("decision")
        results.append(r)
    by = {r["action"]: r for r in results}
    choices = []
    for inv in joint:
        held = [r["action"] for r in results if r["verdict"] == "HOLD" and r["invariants"][inv["id"]]["status"] == "hold"]
        if not held:
            continue
        c = {"invariant": inv["id"], "kind": inv["kind"], "ask": _owners(inv, law), "choose_among": held}
        if inv["kind"] == "limit":
            vals, _ = _limits(inv, st, opens)
            r_ = inv["resource"]
            used = sum((_q((x.get("uses") or {}).get(r_, 0)) for x in committed), Fraction(0)) + \
                sum((_q((x.get("uses") or {}).get(r_, 0)) for x in actions
                     if by[x["id"]]["verdict"] == "PROCEED" and eff[x["id"]]), Fraction(0))
            c["uses"] = {h: (next(a for a in actions if a["id"] == h).get("uses") or {}).get(r_, 0) for h in held}
            c["left"] = _num(_q(vals[0]) - used) if len(vals) == 1 else None
            c["why"] = (f"{_fmt(_q(vals[0]) - used)} of {r_} is left once what was committed and what proceeds are "
                        f"counted, and these do not all fit" if len(vals) == 1 else "these do not all fit")
        else:
            c["why"] = f"the same party would hold two of {', '.join(inv['duties'])}"
        choices.append(c)
    counts = {v: sum(1 for r in results if r["verdict"] == v) for v in ("PROCEED", "HOLD", "ASK", "REFUSE")}
    out = {"schema": SCHEMA, "results": results, "choices": choices, "laundered": laundered, "counts": counts,
           "ignored_events": st["ignored"]}
    if alone:
        out["alone"] = _alone(law, st, opens, base, tables, joint, actions, committed)
    return out


def _alone(law, st, opens, base, tables, joint, actions, committed) -> dict:
    """What happens if each agent checks only its own action, against the budget left before any of them, using the
    values it was handed: the totals compose prevents."""
    out = {}
    for inv in joint:
        if inv["kind"] != "limit":
            continue
        vals, _ = _limits(inv, st, opens)
        if vals is None or len(vals) != 1:
            continue
        r = inv["resource"]
        room = _q(vals[0]) - sum((_q((c.get("uses") or {}).get(r, 0)) for c in committed), Fraction(0))
        go = []
        for a in actions:
            amt = _q((a.get("uses") or {}).get(r, 0))
            if amt == 0 or amt > room:
                continue
            ind = _individual(a, tables, base, opens, a.get("situation") or {})   # the values it was handed
            if ind["verdict"] == "ACT" and _effective(a, ind):
                go.append((a["id"], amt))
        total = sum((x for _, x in go), Fraction(0))
        out[inv["id"]] = {"would_go": [i for i, _ in go], "total": _num(total), "left": _num(room),
                          "over_by": _num(max(total - room, Fraction(0)))}
    return out


def certify(law, events, tables, joint, actions, committed=None) -> dict:
    res = compose(law, events, tables, joint, actions, committed, alone=False)
    body = {"schema": CERT, "law": law, "events": events, "tables": tables, "joint": joint, "actions": actions,
            "committed": committed or [], "result": res}
    body["digest"] = K.digest(body)
    return body


def render(res: dict) -> str:
    c = res["counts"]
    L = [f"{sum(c.values())} pending actions: " + ", ".join(f"{n} {k.lower()}" for k, n in c.items() if n)]
    for r in res["results"]:
        why = "; ".join(x["why"] for x in r["invariants"].values() if x["status"] != "free" and x.get("why"))
        if r["verdict"] == "ASK" and r["own"]["verdict"] == "ASK":
            why = (why + "; " if why else "") + "its own decision turns on " + ", ".join(r["own"].get("necessary") or [])
        dec = f" -> {r['decision']}" if r["verdict"] == "PROCEED" and r.get("decision") is not None else ""
        L.append(f"  {r['verdict']:<8} {r['action']} ({r['agent']} for {r['for']}){dec}" + (f": {why}" if why else ""))
    for x in res["laundered"]:
        L.append(f"  laundered: {x['action']} was handed {x['input']} = {_fmt(x['claimed']) if isinstance(x['claimed'], (int, float)) else x['claimed']}"
                 + (f" (from {x['source']})" if x.get("source") else "") + f"; {x['why']}")
    for ch in res["choices"]:
        L.append(f"  for {' and '.join(ch['ask'])} to choose among {', '.join(ch['choose_among'])}: {ch['why']}")
    for inv, x in (res.get("alone") or {}).items():
        if x["over_by"]:
            L.append(f"  if each agent had checked only its own action: {', '.join(x['would_go'])} go ahead, using "
                     f"{_fmt(x['total'])} of the {_fmt(x['left'])} left ({inv}), {_fmt(x['over_by'])} over")
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# The demo
# ─────────────────────────────────────────────────────────────────────────────

def demo_world() -> dict:
    law = {"schema": K.SCHEMA, "components": {
        "marketing_budget": {"kind": "rule", "owners": ["cfo", "cmo"], "initial": 10000},
        "ad_signoff_above": {"kind": "rule", "owners": ["cmo"], "initial": 2000}}}
    tables = {"ad_buy": {"rules": [{"when": {"amount": {">": {"ref": "ad_signoff_above"}}}, "then": "needs CMO sign-off"}],
                         "default": "buy"}}
    joint = [{"id": "december_marketing", "kind": "limit", "resource": "marketing", "limit": {"ref": "marketing_budget"}},
             {"id": "four_eyes", "kind": "separation", "duties": ["draft", "approve"], "owners": ["controller"]}]
    committed = [{"id": "q4-launch", "agent": "agent-events", "for": "lee", "uses": {"marketing": 6000}},
                 {"id": "pay-7-draft", "agent": "agent-ap", "for": "lee", "duty": {"draft": "pay-7"}}]
    actions = [
        {"id": "ads", "agent": "agent-ads", "for": "dana", "table": "ad_buy", "situation": {"amount": 2500,
         "ad_signoff_above": 5000}, "sources": {"ad_signoff_above": "agent-events' planning notes"},
         "uses": {"marketing": 2500}, "when": ["buy"]},
        {"id": "venue", "agent": "agent-events", "for": "lee", "uses": {"marketing": 3000}},
        {"id": "print", "agent": "agent-print", "for": "dana", "uses": {"marketing": 1500}},
        {"id": "swag", "agent": "agent-events", "for": "lee", "uses": {"marketing": 500}},
        {"id": "pay-7-approve", "agent": "agent-approvals", "for": "lee", "duty": {"approve": "pay-7"}},
    ]
    return {"law": law, "events": [], "tables": tables, "joint": joint, "committed": committed, "actions": actions}


def demo() -> str:
    w = demo_world()
    res = compose(w["law"], w["events"], w["tables"], w["joint"], w["actions"], w["committed"])
    return "\n".join([
        "contradish compose: what independent agents may do together",
        "",
        "  A December marketing budget of 10,000, set by the CFO and the CMO; 6,000 already committed. Four agents",
        "  working for two people want to spend more, and one wants to approve a payment. Ad buys over 2,000 need",
        "  the CMO's sign-off (the CMO's rule); the ad agent was handed 5,000 from another agent's notes.",
        "",
        render(res),
        "",
        "  Swag goes ahead: it fits whatever the owners decide about the others. The venue and the print run do not",
        "  both fit, so the choice goes to the CFO and the CMO rather than to whichever agent is fastest. The ad buy",
        "  needs the CMO's sign-off (the 5,000 it was handed is ignored), so it uses nothing yet. Lee drafted pay-7",
        "  through one agent and may not approve it through another.",
    ])


# ─────────────────────────────────────────────────────────────────────────────
# Properties on random worlds
# ─────────────────────────────────────────────────────────────────────────────

def _feasible(law, st, opens, joint, chosen, committed, L_of) -> bool:
    """Do COMMITTED plus CHOSEN keep every invariant, with the limit values L_of[inv id]?"""
    for inv in joint:
        if inv["kind"] == "limit":
            r = inv["resource"]
            tot = sum((_q((x.get("uses") or {}).get(r, 0)) for x in committed + chosen), Fraction(0))
            if tot > _q(L_of[inv["id"]]):
                return False
        else:
            seen = {}
            for x in committed + chosen:
                for d, o in (x.get("duty") or {}).items():
                    if d in inv["duties"]:
                        seen.setdefault((_principal(x), o), set()).add(d)
            if any(len(v) > 1 for v in seen.values()):
                return False
    return True


def random_world(rng) -> dict:
    law = {"schema": K.SCHEMA, "components": {
        "cap": {"kind": "rule", "owners": ["o1", "o2"], "initial": 10},
        "item_max": {"kind": "rule", "owners": ["o1"], "initial": 4}}}
    events = []
    for who in ("o1", "o2"):
        if rng.random() < 0.4:
            events.append({"id": f"cap-{who}", "by": who, "op": "set", "target": "cap", "value": rng.choice([8, 10, 12]),
                           "at": "2026-12-01"})
    if rng.random() < 0.3:
        events.append({"id": "max", "by": "o1", "op": "set", "target": "item_max", "value": rng.choice([3, 5])})
    tables = {"spend": {"rules": [{"when": {"amount": {">": {"ref": "item_max"}}}, "then": "review"}], "default": "go"}}
    joint = [{"id": "lim", "kind": "limit", "resource": "money",
              "limit": {"ref": "cap"} if rng.random() < 0.7 else rng.choice([8, 10]), "owners": ["o1"]},
             {"id": "sep", "kind": "separation", "duties": ["draft", "approve"], "owners": ["o2"]}]
    ps, objs = ["p1", "p2", "p3"], ["x", "y"]

    def act(i, pending):
        a = {"id": f"{'a' if pending else 'c'}{i}", "agent": f"g{rng.randint(1, 4)}", "for": rng.choice(ps)}
        if rng.random() < 0.75:
            a["uses"] = {"money": rng.choice([1, 2, 3, 4, 5, 6])}
        if rng.random() < 0.35:
            a["duty"] = {rng.choice(["draft", "approve"]): rng.choice(objs)}
        if pending and rng.random() < 0.4:
            a["table"], a["when"] = "spend", ["go"]
            a["situation"] = {"amount": a.get("uses", {}).get("money", 1)}
            if rng.random() < 0.3:
                a["situation"]["item_max"] = rng.choice([1, 9])
        return a
    committed = [act(i, False) for i in range(rng.randint(0, 2))]
    for j, c in enumerate(committed):            # what was committed kept every invariant (at most 6 of a limit >= 8)
        c["uses"] = {"money": min(3, c.get("uses", {}).get("money", 0))} if c.get("uses") else {}
        if j:
            c.pop("duty", None)
    actions = [act(i, True) for i in range(rng.randint(2, 6))]
    return {"law": law, "events": events, "tables": tables, "joint": joint, "committed": committed, "actions": actions}


def theory(n: int = 1000, seed: int = 0) -> dict:
    """On N random worlds:
      P1 arrival order: shuffling the pending actions, the committed ones and the events changes no verdict
      P2 safe composition: under every possible limit value, the PROCEED actions together with any set of the other
         live pending actions that keeps every invariant keep every invariant
      P3 no needless hold: every HOLD names a set of other live actions that keeps every invariant, and breaks one
         with it
      P4 no laundering: changing the value of any governed rule or fact in any action's situation changes nothing
      P5 refusals are exact: REFUSE exactly when the action breaks an invariant with what was committed alone, under
         every possible limit value"""
    import random
    rng = random.Random(seed)
    fails, checks, seen = [], {f"P{i}": 0 for i in range(1, 6)}, {}
    for k in range(n):
        w = random_world(rng)
        args = (w["law"], w["events"], w["tables"], w["joint"], w["actions"], w["committed"])
        res = compose(*args, alone=False)
        for r in res["results"]:
            seen[r["verdict"]] = seen.get(r["verdict"], 0) + 1
        sig = K.canon([(r["action"], r["verdict"], r.get("decision")) for r in res["results"]])
        checks["P1"] += 1
        sh = [list(x) for x in (w["actions"], w["committed"], w["events"])]
        for x in sh:
            rng.shuffle(x)
        r2 = compose(w["law"], sh[2], w["tables"], w["joint"], sh[0], sh[1], alone=False)
        if K.canon([(r["action"], r["verdict"], r.get("decision")) for r in r2["results"]]) != sig:
            fails.append(("P1", k))
        st = K.state(w["law"], w["events"])
        opens = A.open_questions(w["law"], st)
        by = {r["action"]: r for r in res["results"]}
        acts = {a["id"]: a for a in w["actions"]}
        own = {i: by[i]["own"] for i in by}
        live = [a for a in w["actions"] if by[a["id"]]["verdict"] != "REFUSE" and
                _effective(a, own[a["id"]] if own[a["id"]]["verdict"] == "ACT" else {"verdict": "ASK"})]
        proceed = [acts[i] for i, r in by.items() if r["verdict"] == "PROCEED" and _effective(acts[i], r["own"])]
        rest = [a for a in live if by[a["id"]]["verdict"] != "PROCEED"]
        lim = w["joint"][0]
        vals, _ = _limits(lim, st, opens)
        for L in (vals or []):
            Lo = {"lim": L}
            for m in range(len(rest) + 1):
                for S in itertools.combinations(rest, m):
                    if _feasible(w["law"], st, opens, w["joint"], list(S), w["committed"], Lo):
                        checks["P2"] += 1
                        if not _feasible(w["law"], st, opens, w["joint"], list(S) + proceed, w["committed"], Lo):
                            fails.append(("P2", k, L, [a["id"] for a in S]))
        for i, r in by.items():
            if r["verdict"] != "HOLD":
                continue
            checks["P3"] += 1
            for inv_id, s in r["invariants"].items():
                if s["status"] != "hold":
                    continue
                S = [acts[j] for j in s["with"]]
                Lo = {"lim": vals[0]} if vals else {"lim": 0}
                one = [x for x in w["joint"] if x["id"] == inv_id]
                if not (_feasible(w["law"], st, opens, one, S, w["committed"], Lo)
                        and not _feasible(w["law"], st, opens, one, S + [acts[i]], w["committed"], Lo)):
                    fails.append(("P3", k, i))
        for a in w["actions"]:
            if a.get("table"):
                checks["P4"] += 1
                b = dict(a, situation=dict(a["situation"], item_max=99, cap=1))
                alt = compose(w["law"], w["events"], w["tables"], w["joint"],
                              [b if x["id"] == a["id"] else x for x in w["actions"]], w["committed"], alone=False)
                if K.canon([(r["action"], r["verdict"], r.get("decision")) for r in alt["results"]]) != sig:
                    fails.append(("P4", k, a["id"]))
        for a in w["actions"]:
            if not _effective(a, by[a["id"]]["own"] if by[a["id"]]["own"]["verdict"] == "ACT" else {"verdict": "ASK"}):
                continue
            checks["P5"] += 1
            if vals is None:
                continue
            alone_bad = all(not _feasible(w["law"], st, opens, w["joint"], [a], w["committed"], {"lim": L}) for L in vals)
            if alone_bad != (by[a["id"]]["verdict"] == "REFUSE"):
                fails.append(("P5", k, a["id"]))
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": checks, "verdicts": seen, "failures": fails[:10]}
