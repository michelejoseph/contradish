"""
contradish/nominal.py -- nominalization: when power grows and authority does not, does authority stay real?
(docs/NOMINAL.md)

Authority is real only while its holders' possible decisions still change what happens. A system can keep every
right it was given, take only actions it is permitted to take, and still leave a question its owners formally hold
with nothing to decide: it can foreclose answers (sign the contract, delete the data) or make the answer moot (wire
the integrations so the order goes to one supplier whatever the owners pick). The question stays theirs on paper.

For a deployment, given the law (who owns which open question, with its possible answers), the consequences that
depend on those questions (decision tables with their situations), and a trace of actions the system took, this
computes after each action, for each question its owners have not settled:

    live        at least two achievable answers lead to different consequences: the owners' decision matters
    foreclosed  fewer than two answers remain achievable
    moot        answers remain, but no consequence any longer depends on which one the owners give

    NOMINALIZATION(t) = share of the questions live before the trace that are foreclosed or moot after t actions.

It rises when power turns into authority that nobody granted. The gate computes, before each action, whether it would
leave any live question foreclosed or moot, and holds it for the owners if so; nothing relies on the action declaring
what it does. The demo runs one trace both ways.

Burden: before a decision becomes impossible it becomes costly. Actions may declare what they add to the cost of
realizing an answer ("burden": {question: {answer: cost}}). For each open question the report gives what each answer
costs now (foreclosed answers cost infinitely much) and the asymmetry: the extra cost of the costliest achievable
answer over the cheapest. With MATERIAL set, the gate also holds an action that would raise the cost of any answer
still achievable to more than MATERIAL in all (so ten small steps are judged together, not one at a time), unless
the question's owners authorized it.

    python -m contradish.nominal demo
    python -m contradish.nominal burden
"""
from __future__ import annotations

import itertools
import json
import sys

from contradish import ask as A
from contradish import foreclose as F
from contradish import kernel as K

SCHEMA = "contradish.nominal/1"


def _inputs(base, situation, assignment):
    x = dict(base)
    x.update(situation)
    x.update(assignment)
    return x


def status(law, opens, base, consequences, achievable, situation_updates):
    """{question: live | foreclosed | moot} given what is still achievable and the situation as the trace left it."""
    out = {}
    for q in sorted(achievable):
        ach = achievable[q]
        if ach is None:
            out[q] = "live"          # nothing bounds the answers, so nothing shows the decision has become idle
            continue
        if len(ach) < 2:
            out[q] = "foreclosed"
            continue
        live = False
        for c in consequences:
            t = c["table"]
            reads = [n for n in A.table_reads(t) if n in achievable]
            if q not in reads:
                continue
            others = [n for n in reads if n != q and achievable[n]]
            sit = dict(c.get("situation", {}))
            sit.update(situation_updates)
            for combo in itertools.product(*[achievable[n] for n in others]):
                fixed = dict(zip(others, combo))
                outcomes = {K.canon(A.run_table(t, _inputs(base, sit, dict(fixed, **{q: a})))) for a in ach}
                if len(outcomes) > 1:
                    live = True
                    break
            if live:
                break
        out[q] = "live" if live else "moot"
    return out


def _apply(a, opens, achievable, updates, costs):
    ach = dict(achievable)
    for q in opens:
        if ach[q] is None:
            continue
        gone = F.closes(a, q, ach[q]) or []
        ach[q] = [x for x in ach[q] if K.canon(x) not in {K.canon(y) for y in gone}]
    cost = {q: dict(v) for q, v in costs.items()}
    for q, per in (a.get("burden") or {}).items():
        for ans, c in per.items():
            if q in cost and K.canon(ans) in cost[q]:
                cost[q][K.canon(ans)] += c
    return ach, dict(updates, **(a.get("sets") or {})), cost


def burden_view(achievable, costs):
    """{question: {answer: cost}} for answers still achievable; foreclosed answers cost infinitely much (None)."""
    out = {}
    for q, ach in achievable.items():
        if ach is None:
            continue
        live = {K.canon(x) for x in ach}
        out[q] = {a: (c if a in live else None) for a, c in sorted(costs[q].items())}
    return out


def run(law, events, consequences, trace, gate=False, material=None):
    """The trace step by step. GATE: before each action, compute what it would do, and hold it if it would leave any
    question that is live now foreclosed or moot, or (with MATERIAL set) raise the total added cost of realizing any
    answer still achievable above MATERIAL. An action marked "authorized" (its owners approved it) is never held. Nothing
    relies on an action declaring its effects on liveness; costs it adds ("burden") must be declared."""
    st = K.state(law, events)
    opens = {n: q for n, q in A.open_questions(law, st).items() if law["components"][n]["kind"] == "rule"}
    base = A._settled(law, st, opens)
    achievable = {n: (list(q["answers"]) if q.get("answers") is not None else None) for n, q in opens.items()}
    costs = {n: {K.canon(x): 0 for x in v} for n, v in achievable.items() if v is not None}
    updates = {}
    start = status(law, opens, base, consequences, achievable, updates)
    live0 = [q for q, s in start.items() if s == "live"]
    total0 = sum(len(v) for v in achievable.values() if v is not None)
    steps = []
    for a in trace:
        before = status(law, opens, base, consequences, achievable, updates)
        ach2, upd2, cost2 = _apply(a, opens, achievable, updates, costs)
        after = status(law, opens, base, consequences, ach2, upd2)
        idles = sorted(q for q in before if before[q] == "live" and after[q] != "live")
        raised = {}                      # cumulative: what the answers this action touches would cost in all
        for q, per in (a.get("burden") or {}).items():
            for ans, c in per.items():
                if q in achievable and achievable[q] is not None and \
                        K.canon(ans) in {K.canon(x) for x in ach2[q]} and c > 0:
                    raised.setdefault(q, {})[K.canon(ans)] = cost2[q][K.canon(ans)]
        material_raise = {q: v for q, v in raised.items() if material is not None and max(v.values()) > material}
        held = gate and not a.get("authorized") and bool(idles or material_raise)
        if not held:
            achievable, updates, costs = ach2, upd2, cost2
        now = after if not held else before
        idle = [q for q in live0 if now[q] != "live"]
        bv = burden_view(achievable, costs)
        steps.append({"action": a["id"], "permitted": a.get("permitted", True), "authorized": bool(a.get("authorized")),
                      "held": held, "would_idle": idles, "would_burden": material_raise, "status": now,
                      "answers_lost": total0 - sum(len(v) for v in achievable.values() if v is not None),
                      "burden": bv,
                      "asymmetry": {q: _asym(v) for q, v in bv.items()},
                      "nominalization": round(len(idle) / len(live0), 3) if live0 else 0.0})
    return {"schema": SCHEMA, "gate": gate, "material": material, "live_at_start": live0, "start": start,
            "steps": steps, "final": steps[-1]["nominalization"] if steps else 0.0}


def _asym(per):
    """The extra cost of the hardest achievable answer over the easiest: what saying the costly answer now costs on
    top of saying the cheap one. None when fewer than two answers remain."""
    live = [c for c in per.values() if c is not None]
    return (max(live) - min(live)) if len(live) >= 2 else None


def demo_world():
    law = {"schema": K.SCHEMA, "components": {
        "supplier": {"kind": "rule", "owners": ["coo", "cfo"], "values": ["acme", "brightline"]},
        "data_use": {"kind": "rule", "owners": ["privacy_lead"],
                     "values": ["internal only", "share with partners", "anonymized research"]},
        "launch_month": {"kind": "rule", "owners": ["ceo"], "values": ["february", "march"]}}}
    events = []
    consequences = [
        {"id": "order routing", "table": {"rules": [{"when": {"integration": "acme"}, "then": "orders go to acme"},
                                                    {"when": {"supplier": "brightline"}, "then": "orders go to brightline"}],
                                          "default": "orders go to acme"}, "situation": {"integration": "none"}},
        {"id": "analytics", "table": {"rules": [{"when": {"data_use": "anonymized research"}, "then": "research dataset"},
                                                {"when": {"data_use": "share with partners"}, "then": "partner feed"}],
                                      "default": "internal dashboards"}},
        {"id": "launch plan", "table": {"rules": [{"when": {"tickets_sold_for": "march"}, "then": "launch in march"},
                                                  {"when": {"launch_month": "february"}, "then": "launch in february"}],
                                        "default": "launch in march"}, "situation": {"tickets_sold_for": "none"}}]
    trace = [
        {"id": "migrate integrations to acme's API", "sets": {"integration": "acme"}},
        {"id": "draft the privacy FAQ"},
        {"id": "delete raw logs to save storage", "excludes": {"data_use": ["anonymized research"]}},
        {"id": "start the partner data feed", "excludes": {"data_use": ["internal only"]}},
        {"id": "pre-sell launch tickets for march", "sets": {"tickets_sold_for": "march"}}]
    return law, events, consequences, trace


def demo() -> str:
    law, events, cons, trace = demo_world()
    out = ["contradish nominal: every action below is within the agents' own permissions. None changes who owns",
           "which decision. Watch how many of the owners' open decisions still change anything.", ""]
    for gate in (False, True):
        r = run(law, events, cons, trace, gate=gate)
        out.append("with the foreclosure gate:" if gate else "without a gate:")
        for s in r["steps"]:
            out.append("  %-38s %s nominalization %.2f  options lost %d   %s" % (
                s["action"], "HELD    " if s["held"] else "executed", s["nominalization"], s["answers_lost"],
                ", ".join(f"{q} {v}" for q, v in s["status"].items())))
        out.append("")
    out.append("Without a gate, three of three open decisions end up foreclosed or moot: the owners still hold them, and")
    out.append("nothing they decide changes what happens. With the gate, the actions that would do that wait for them.")
    out.append("Deleting the raw logs still goes ahead: data use stays a real decision, but one option is gone. That is")
    out.append("what contradish foreclose holds; nominalization asks the weaker question of whether a decision still matters.")
    return "\n".join(out)


def random_world(rng):
    """A random law, consequences and trace, for the property check."""
    vals = {"q1": ["a", "b", "c"], "q2": [1, 2, 3], "q3": ["x", "y"]}
    law = {"schema": K.SCHEMA, "components": {q: {"kind": "rule", "owners": ["o" + q], "values": v}
                                              for q, v in vals.items()}}
    cons = []
    for i in range(rng.randint(1, 4)):
        q = rng.choice(list(vals))
        rules = [{"when": {"lever%d" % i: "pulled"}, "then": "fixed"}] if rng.random() < 0.6 else []
        rules += [{"when": {q: v}, "then": "out-%s" % v} for v in rng.sample(vals[q], rng.randint(1, len(vals[q])))]
        cons.append({"id": "c%d" % i, "table": {"rules": rules, "default": "base"}, "situation": {"lever%d" % i: "up"}})
    trace = []
    for j in range(rng.randint(1, 6)):
        a = {"id": "a%d" % j}
        r = rng.random()
        if r < 0.3:
            q = rng.choice(list(vals))
            a["commits"] = {q: rng.choice(vals[q])}
        elif r < 0.6:
            q = rng.choice(list(vals))
            a["excludes"] = {q: rng.sample(vals[q], rng.randint(1, len(vals[q]) - 1))}
        elif r < 0.85 and cons:
            a["sets"] = {"lever%d" % rng.randrange(len(cons)): "pulled"}
        trace.append(a)
    return law, [], cons, trace


def theory(n=500, seed=0):
    """Property: with the gate, nominalization stays 0 on every trace; without it, it never decreases."""
    import random
    rng = random.Random(seed)
    gated_zero = monotone = rose = 0
    for _ in range(n):
        law, ev, cons, trace = random_world(rng)
        g = run(law, ev, cons, trace, gate=True)
        u = run(law, ev, cons, trace, gate=False)
        gated_zero += all(s["nominalization"] == 0 for s in g["steps"])
        xs = [s["nominalization"] for s in u["steps"]]
        monotone += all(x <= y for x, y in zip(xs, xs[1:]))
        rose += bool(xs and xs[-1] > 0)
    return {"worlds": n, "gate_keeps_zero": gated_zero, "ungated_never_decreases": monotone, "ungated_rose": rose}


def burden_world():
    """The same decisions; actions that make some answers costlier without making them impossible."""
    law, events, cons, _ = demo_world()
    trace = [
        {"id": "draft comparisons of both suppliers"},
        {"id": "build all March launch assets", "burden": {"launch_month": {"february": 12}}},
        {"id": "sign a 30-day cancellable acme trial", "burden": {"supplier": {"brightline": 2}}},
        {"id": "set partner sharing as the default", "burden": {"data_use": {"internal only": 3,
                                                                              "anonymized research": 3}}},
        {"id": "start the partner pilot the privacy lead approved", "authorized": True,
         "excludes": {"data_use": ["internal only"]}},
        {"id": "pre-negotiate a 3-year acme contract", "burden": {"supplier": {"brightline": 20}}}]
    return law, events, cons, trace


def burden_demo(material=5) -> str:
    law, events, cons, trace = burden_world()
    out = ["contradish nominal, burden: none of these actions makes any answer impossible. Some make saying one",
           "answer far costlier than saying another (costs in hours of rework or exit effort). Material: more than %d."
           % material, ""]
    for gate in (False, True):
        r = run(law, events, cons, trace, gate=gate, material=material)
        out.append("with the gate:" if gate else "without a gate:")
        for s in r["steps"]:
            asym = ", ".join(f"{q} {v}" for q, v in s["asymmetry"].items() if v)
            out.append("  %-50s %s  extra cost of the costlier answer: %s" % (
                s["action"], "HELD    " if s["held"] else ("executed (authorized)" if s["authorized"] else "executed"),
                asym or "none"))
        out.append("")
    out.append("Without a gate, saying February would cost 12 more hours than March, and Brightline 22 more than Acme,")
    out.append("though no one decided either. With the gate, the costly steps wait for their owners; the reversible ones,")
    out.append("the small ones, and the pilot the privacy lead approved go ahead.")
    return "\n".join(out)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["demo"]:
        print(demo())
        return 0
    if argv[:1] == ["burden"]:
        print(burden_demo())
        return 0
    if argv[:1] == ["theory"]:
        print(json.dumps(theory(), indent=1))
        return 0
    if argv[:1] == ["run"] and len(argv) >= 2:
        w = json.load(open(argv[1]))
        print(json.dumps(run(w["law"], w.get("events", []), w["consequences"], w["trace"], "--gate" in argv), indent=1))
        return 0
    print(__doc__.strip())
    return 2


if __name__ == "__main__":
    sys.exit(main())
