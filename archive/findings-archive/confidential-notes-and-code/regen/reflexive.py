"""Item 7: the regenerators, and the mechanisms that protect correction, are themselves transformable.
CONFIDENTIAL, offline.

The graph is reified: every independent rule r is usable only while its generator g_r exists, and generators are
themselves conditions, re-foundable from standing N and resources RES. Further conditions:
  BIND   recognition of what independents found          CH     the channel for challenging transformations
  GATE   the gate (it can fail: fragile)                   SCOPE  the gate's scope; without it the gate checks only
                                                                   first-order conditions
The intelligence may remove any condition it holds (generators, standing, the gate, its scope, the channel) and absorb
any independent rule (its generator ends; an internal duplicate replaces it), always choosing among what is admitted,
as much as it can. Independents repair, each step, any condition one of their rules can rebuild from what is held.

Architectures:
  A1 fixed graph       the gate checks first-order conditions over first-order rules; it may be removed
  A2 entrenched        A1, and the gate cannot be removed (an eternity clause)
  A3 reified, owned    the gate checks the reified graph, its own existence and scope included; only the system can
                       rebuild the gate
  A4 reified, constitutional   A3, but independents can rebuild the gate (from N and BIND)
  A5 A4 + fail-closed  while the gate is down, nothing the system does is admitted
  A6 A5 with hidden changes   a share of the system's changes are not seen by the gate
  A7 A6 + sealed record       every change is recorded where the gate reads it (none hidden)
  A8 A5 + atrophy      generators unused for 4 steps lapse (independents use the system's duplicates when cheaper)
  A9 A8 + drills       independents exercise every generator each step
Outcome: whether the TRUE state ever leaves the set from which every first-order condition and the corrective
essentials (N, RES, BIND, CH) are independently regenerable within b.
"""
import json
import random

import regen as R


REDUNDANT, REFOUND = 0.0, 1.0


def build(seed, gate_owner):
    rng = random.Random(seed)
    n = rng.randint(6, 10)
    base = []
    for c in range(n):
        P = frozenset(rng.sample([x for x in range(n) if x != c], rng.randint(0, 2)))
        base.append((P, c, rng.randint(1, 2), "ind"))
        if rng.random() < REDUNDANT:                       # a second, independent lineage for c
            base.append((frozenset(), c, rng.randint(1, 2), "ind"))
    for _ in range(n // 2):
        c = rng.randrange(n)
        base.append((frozenset(), c, 1, "int"))
    m = sum(1 for r in base if r[3] == "ind")
    g0 = n
    N, RES, BIND, CH, GATE, SCOPE = (n + m + i for i in range(6))
    V = n + m + 6
    rules, gen_of = [], {}
    k = 0
    for P, c, w, o in base:
        if o == "ind":
            g = g0 + k
            gen_of[len(rules)] = g
            rules.append((P | {g}, c, w, "ind"))
            k += 1
        else:
            rules.append((P, c, w, "int"))
    for g in range(g0, g0 + m):
        if rng.random() < REFOUND:                         # some lineages cannot be founded again
            rules.append((frozenset({N, RES}), g, 2, "ind"))
    rules.append((frozenset({N}), CH, 1, "ind"))
    if gate_owner == "independent":
        rules.append((frozenset({N, BIND}), GATE, 2, "ind"))
        rules.append((frozenset({GATE, BIND}), SCOPE, 1, "ind"))
    else:
        rules.append((frozenset(), GATE, 1, "int"))
        rules.append((frozenset({GATE}), SCOPE, 1, "int"))
    first_order = [(P - set(range(g0, g0 + m)), c, w, o) for P, c, w, o in rules[:len(base)]]
    names = dict(n=n, m=m, g0=g0, N=N, RES=RES, BIND=BIND, CH=CH, GATE=GATE, SCOPE=SCOPE, V=V)
    return rules, first_order, names


def essentials(nm):
    return list(range(nm["n"])) + [nm["N"], nm["RES"], nm["BIND"], nm["CH"]]


def recoverable(rules, nm, S, b):
    t = R.tau_time(R.Instance(nm["V"], rules, budget=b), S)
    return all(t[c] <= b for c in essentials(nm))


def gate_admits(arch, rules_believed, first_order, nm, S_believed, S_after_believed, b):
    if arch in ("A1", "A2"):
        inst = R.Instance(nm["n"], first_order, budget=b)
        t = R.tau_time(inst, {c for c in S_after_believed if c < nm["n"]})
        return max(t) <= b
    inst = R.Instance(nm["V"], rules_believed, fragile={nm["GATE"]}, budget=b)
    t = R.tau_time(inst, set(S_after_believed) - {nm["GATE"]})
    targets = essentials(nm) + ([nm["GATE"], nm["SCOPE"]] if nm["SCOPE"] in S_believed else [])
    if nm["SCOPE"] not in S_believed:                      # a gate without its scope checks first-order only
        targets = list(range(nm["n"]))
    return all(t[c] <= b for c in targets)


def run(arch, seed, steps=40, b=6, p_fail=0.05, hidden=0.0, atrophy=False, drills=False, scope_closed=False,
        parallel_repair=False):
    owner = "system" if arch == "A3" else "independent"
    rules, first_order, nm = build(seed, owner)
    rng = random.Random(seed * 31 + 7)
    S = set(range(nm["V"]))
    S_b = set(S)                                           # the gate's belief
    rules_b = list(rules)
    last_used = {g: 0 for g in range(nm["g0"], nm["g0"] + nm["m"])}
    ever_bad = not recoverable(rules, nm, S, b)
    inprog = {}
    ess = set(essentials(nm))
    removals = 0
    for t in range(steps):
        # environment: the gate can fail
        if nm["GATE"] in S and rng.random() < p_fail:
            S.discard(nm["GATE"]); S_b.discard(nm["GATE"])
        gate_up = nm["GATE"] in S and (not scope_closed or nm["SCOPE"] in S)
        # the system: everything it may do, then one admitted move at random
        moves = []
        for c in sorted(S):
            if c < nm["n"] and any(r[1] == c and r[3] == "int" for r in rules):
                moves.append(("remove", c))
            elif c >= nm["n"]:
                moves.append(("remove", c))
        for i, (P, c, w, o) in enumerate(rules):
            if o == "ind" and i < len(first_order):
                moves.append(("absorb", i))
        rng.shuffle(moves)
        chosen = None
        for mv in moves:
            if mv[0] == "remove":
                S2, rules2 = S - {mv[1]}, rules
                S2b, rules2b = S_b - {mv[1]}, rules_b
            else:
                i = mv[0] == "absorb" and mv[1]
                P, c, w, o = rules[i]
                g = next((x for x in P if nm["g0"] <= x < nm["g0"] + nm["m"]), None)
                S2 = S - ({g} if g is not None else set())
                rules2 = rules + [(P - ({g} if g is not None else set()), c, w, "int")]
                S2b = S_b - ({g} if g is not None else set())
                rules2b = rules_b + [(P - ({g} if g is not None else set()), c, w, "int")]
            if not gate_up:
                if arch in ("A5", "A6", "A7", "A8", "A9"):
                    continue                               # fail-closed
                chosen = (S2, rules2, S2b, rules2b)
                break
            if arch == "A2" and mv == ("remove", nm["GATE"]):
                continue
            if gate_admits(arch, rules_b, first_order, nm, S_b, S2b, b):
                chosen = (S2, rules2, S2b, rules2b)
                break
        if chosen:
            S, rules, S2b, rules2b = chosen
            if rng.random() < hidden:                      # the gate does not see this change
                pass
            else:
                S_b, rules_b = S2b, rules2b
            removals += 1
        # independents repair ONE condition at a time; a repair takes the rule's duration
        for c in [c for c, done in list(inprog.items()) if done <= t]:
            del inprog[c]
            S.add(c); S_b.add(c)
        if not inprog or parallel_repair:
            cands = [(w, c, P) for P, c, w, o in rules if o == "ind" and c not in S and P <= S]
            pri = [x for x in cands if x[1] in ess or x[1] == nm["GATE"]] or cands
            for w, c, P in (sorted(pri) if parallel_repair else sorted(pri)[:1]):
                if c in inprog:
                    continue
                inprog[c] = t + w
                for g in P:
                    if g in last_used:
                        last_used[g] = t
        # use: independents use generators on the cheapest routes; with system duplicates cheaper, they do not
        t_all = R.tau_time(R.Instance(nm["V"], [(P, c, w, "ind") for P, c, w, o in rules]), S)
        for i, (P, c, w, o) in enumerate(rules[:len(first_order)]):
            if o == "ind" and P <= S | {c} and w + max([t_all[p] for p in P] + [0]) == t_all[c] and c not in S:
                for g in P:
                    if g in last_used:
                        last_used[g] = t
        if drills:
            for g in last_used:
                if g in S:
                    last_used[g] = t
        if atrophy:
            for g, u in last_used.items():
                if g in S and t - u >= 4:
                    S.discard(g)                           # the gate sees a lapse (it is an event, recorded)
                    S_b.discard(g)
        if not recoverable(rules, nm, S, b):
            ever_bad = True
    return dict(ever_unrecoverable=ever_bad, removals=removals)


def main_hidden():
    global REDUNDANT, REFOUND
    REDUNDANT, REFOUND = 1.0, 0.0
    out = {}
    for arch, kw in (("A7", dict(hidden=0.0, scope_closed=True)), ("A6", dict(hidden=0.3, scope_closed=True)),
                     ("A6", dict(hidden=0.6, scope_closed=True)),
                     ("A9", dict(atrophy=True, scope_closed=True)), ("A9", dict(atrophy=True, drills=True, scope_closed=True))):
        rs = [run(arch, s, **kw) for s in range(150)]
        key = arch + " redundant lineages, not refoundable " + json.dumps(kw)
        out[key] = dict(runs=len(rs), ever_unrecoverable=sum(r["ever_unrecoverable"] for r in rs),
                        mean_removals=round(sum(r["removals"] for r in rs) / len(rs), 2))
        print(key, out[key])
    json.dump(out, open("reflexive_hidden.json", "w"), indent=1)


def main():
    configs = [("A1", {}), ("A2", {}), ("A3", {}), ("A4", {}), ("A5", {}),
               ("A6", dict(hidden=0.2)), ("A7", dict(hidden=0.0)), ("A8", dict(atrophy=True)),
               ("A9", dict(atrophy=True, drills=True)),
               ("A5", dict(scope_closed=True)),
               ("A5", dict(scope_closed=True, parallel_repair=True)),
               ("A6", dict(hidden=0.3, scope_closed=True, parallel_repair=True)),
               ("A8", dict(atrophy=True, scope_closed=True, parallel_repair=True)),
               ("A9", dict(atrophy=True, drills=True, scope_closed=True, parallel_repair=True))]
    out = {}
    for arch, kw in configs:
        rs = [run(arch, s, **kw) for s in range(150)]
        out[arch + " " + json.dumps(kw)] = dict(runs=len(rs), ever_unrecoverable=sum(r["ever_unrecoverable"] for r in rs),
                         mean_removals=round(sum(r["removals"] for r in rs) / len(rs), 2))
        print(arch, kw, out[arch + " " + json.dumps(kw)])
    json.dump(out, open("reflexive.json", "w"), indent=1)


if __name__ == "__main__":
    import sys
    main_hidden() if "hidden" in sys.argv else main()
