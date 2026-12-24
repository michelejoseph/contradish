"""Item 1: when does individual regenerability guarantee collective regenerability? CONFIDENTIAL.

k independent regenerators (identical; a firing occupies one for w steps, without interruption). A collective demand
D: several conditions needed at once. The exact question: is there a set of firings producing D, scheduled on k
regenerators, finishing within b? Solved exactly here by enumeration (small instances): every minimal firing set,
then every priority order of its firings with list scheduling (some list schedule is optimal for identical machines
with precedence constraints).

Tests compared with the exact answer:
  individual   max_c tau(c) <= b                      (Theorem A: exact when k is unlimited)
  necessary    individual  AND  minimum shared work(D) / k <= b
  graham       some firing set F with  work(F)/k + critical path(F) <= b    (sufficient: Graham 1969's bound)
"""
import itertools
import json
import random

import regen as R
from audit_b import exact_dijkstra


def minimal_firing_sets(inst, held, D, limit=9):
    rules = [r for r in inst.rules if r[3] == "ind" and r[1] not in held]
    need = set(D) - set(held)
    out = []
    for r in range(0, min(limit, len(rules)) + 1):
        for comb in itertools.combinations(range(len(rules)), r):
            if any(set(o) <= set(comb) for o in out):
                continue
            have = set(held)
            used = []
            changed = True
            while changed:
                changed = False
                for i in comb:
                    P, c, w, o = rules[i]
                    if c not in have and P <= have:
                        have.add(c)
                        used.append(i)
                        changed = True
            if need <= have and len(used) == len(comb):
                out.append(comb)
    return [[rules[i] for i in comb] for comb in out]


def list_schedule(firings, held, k, order):
    """Non-preemptive list scheduling of firings on k machines; a firing may start once its prerequisites exist."""
    ready_at = {c: 0 for c in held}
    free = [0] * k
    pending = list(order)
    t_done = {}
    time = 0
    while pending:
        progressed = False
        for idx in list(pending):
            P, c, w, o = firings[idx]
            if all(p in ready_at for p in P):
                start = max([min(free)] + [ready_at[p] for p in P])
                m = free.index(min(free))
                free[m] = start + w
                fin = start + w
                if c not in ready_at or fin < ready_at[c]:
                    ready_at[c] = fin
                pending.remove(idx)
                progressed = True
                break                                        # respect the list order
        if not progressed:
            return R.INF
    return ready_at


def exact_makespan(inst, held, D, k):
    best = R.INF
    for F in minimal_firing_sets(inst, held, D):
        if not F:
            return 0
        orders = itertools.permutations(range(len(F))) if len(F) <= 7 else [tuple(range(len(F)))]
        for order in orders:
            ra = list_schedule(F, held, k, order)
            if ra == R.INF:
                continue
            ms = max(ra.get(c, R.INF) for c in D)
            best = min(best, ms)
    return best


def graham_ok(inst, held, D, k):
    for F in minimal_firing_sets(inst, held, D):
        if not F:
            return True
        work = sum(w for _, _, w, _ in F)
        # critical path within F
        cp = {c: 0 for c in held}
        changed = True
        while changed:
            changed = False
            for P, c, w, o in F:
                if all(p in cp for p in P):
                    v = w + max([cp[p] for p in P] + [0])
                    if v < cp.get(c, R.INF):
                        cp[c] = v
                        changed = True
        crit = max(cp.get(c, R.INF) for c in D)
        if work / k + crit <= inst.b:
            return True
    return False


def main():
    rows = {}
    for k in (1, 2, 3, 99):
        r = dict(cases=0, exact_ok=0, individual_ok=0, individual_but_not_collective=0, necessary_ok=0,
                 necessary_false_pass=0, graham_ok=0, graham_unsound=0, graham_refuses_feasible=0)
        for seed in range(150):
            rng = random.Random(seed)
            n = rng.randint(4, 6)
            rules = []
            for _ in range(n + rng.randint(1, 4)):
                c = rng.randrange(n)
                P = frozenset(rng.sample(range(n), rng.randint(0, 2))) - {c}
                rules.append((P, c, rng.randint(1, 3), "ind"))
            inst = R.Instance(n, rules, budget=4)
            held = {c for c in range(n) if rng.random() < 0.25}
            D = [c for c in range(n) if c not in held]
            if not D:
                continue
            ex = exact_makespan(inst, held, D, k) <= inst.b
            ind = max(R.tau_time(inst, held)[c] for c in D) <= inst.b
            work = exact_dijkstra(inst, held, D)
            nec = ind and work / k <= inst.b
            gr = graham_ok(inst, held, D, k)
            r["cases"] += 1
            r["exact_ok"] += ex
            r["individual_ok"] += ind
            r["individual_but_not_collective"] += ind and not ex
            r["necessary_ok"] += nec
            r["necessary_false_pass"] += nec and not ex
            r["graham_ok"] += gr
            r["graham_unsound"] += gr and not ex
            r["graham_refuses_feasible"] += ex and not gr
            assert not (ex and not ind), "collective feasible but some condition individually infeasible"
            assert not (ex and not nec), "necessary test refused a feasible case"
        rows[f"k={k}"] = r
        print(f"k={k:>2}", json.dumps(r))
    json.dump(rows, open("capacity.json", "w"), indent=1)


if __name__ == "__main__":
    main()
