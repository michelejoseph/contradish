"""Decision cost of the demand-free criterion against strong baselines, on identical instances and identical moves.

  knuth        recompute tau on S' minus U for each proposed removal (the mechanism)
  incremental  maintain tau for the current state; on a removal, recompute only conditions whose every optimal
               derivation could have used what was removed (decremental shortest hyperpath)
  bdd          symbolic: precompute, once per instance, a BDD for the set of good states (dynamic programming over
               time levels); each decision is then one BDD evaluation
  enumerate    knows the demand class (all demands of size <= 2), computes tau once, checks each demand
  explicit     the greatest fixpoint over all 2^n states (only for small n)
All methods must return the same decision on every move; disagreements are counted.
"""
import json
import random
import sys
import time
from collections import defaultdict

import regen as R

sys.setrecursionlimit(100000)


def incremental_state(inst, S):
    return {"S": set(S), "tau": R.tau_time(inst, set(S) - inst.U)}


def incremental_decide(inst, st, c):
    """Would removing c keep every tau <= b? Decremental: find conditions whose tau could rise, recompute those."""
    if c in inst.U or c not in st["S"]:
        return max(st["tau"]) <= inst.b
    tau = st["tau"]
    rules = inst.independent()
    by_c = defaultdict(list)
    for P, cc, w, o in rules:
        by_c[cc].append((P, w))
    A = {c}
    changed = True
    while changed:
        changed = False
        for x in range(inst.n):
            if x in A or tau[x] == 0 or tau[x] == R.INF:
                continue
            # x is safe if some rule attains tau[x] without touching A
            if not any(w + (max(tau[p] for p in P) if P else 0) == tau[x] and not (P & A) for P, w in by_c[x]):
                A.add(x)
                changed = True
    held_after = (st["S"] - {c}) - inst.U
    # recompute A with everything outside A fixed: run Knuth on a reduced instance
    fixed = {x: tau[x] for x in range(inst.n) if x not in A}
    t = dict(fixed)
    for x in A:
        t[x] = 0 if x in held_after else R.INF
    changed = True
    while changed:                                         # small: only A is iterated
        changed = False
        for P, cc, w in ((P, cc, w) for P, cc, w, o in rules if cc in A):
            v = w + (max(t[p] for p in P) if P else 0)
            if v < t[cc]:
                t[cc] = v
                changed = True
    return max(t.values()) <= inst.b


def build_bdd(inst):
    from dd.autoref import BDD
    bdd = BDD(); bdd.configure(reordering=True)
    names = [f"x{i}" for i in range(inst.n)]
    bdd.declare(*names)
    f = [[None] * inst.n for _ in range(inst.b + 1)]
    for c in range(inst.n):
        f[0][c] = bdd.false if c in inst.U else bdd.var(names[c])
    rules = inst.independent()
    for t in range(1, inst.b + 1):
        for c in range(inst.n):
            g = f[t - 1][c]
            for P, cc, w, o in rules:
                if cc == c and w <= t:
                    h = bdd.true
                    for p in P:
                        h = h & f[t - w][p]
                    g = g | h
            f[t][c] = g
    good = bdd.true
    for c in range(inst.n):
        good = good & f[inst.b][c]
    return bdd, good, names


def bdd_decide(bdd, good, names, S):
    v = bdd.let({names[i]: (i in S) for i in range(len(names))}, good)
    return v == bdd.true


def enumerate_decide(inst, S, k=2):
    t = R.tau_time(inst, set(S) - inst.U)
    n = inst.n
    for i in range(n):
        if t[i] > inst.b:
            return False
        if k >= 2:
            for j in range(i + 1, n):
                if max(t[i], t[j]) > inst.b:
                    return False
    return True


def run(n, seed, moves=40, do_bdd=True, do_explicit=False):
    inst = R.random_instance(n, seed, family="random", fanin=3, n_rules=3 * n, budget=8, wmax=3)
    rng = random.Random(seed)
    S = set(range(n))
    out = {"n": n}
    tm = defaultdict(float)
    disagree = 0
    t0 = time.perf_counter()
    st = incremental_state(inst, S)
    tm["incremental_setup"] = time.perf_counter() - t0
    if do_bdd:
        t0 = time.perf_counter()
        try:
            bdd, good, names = build_bdd(inst)
            tm["bdd_precompute"] = time.perf_counter() - t0
            out["bdd_nodes"] = len(bdd)
        except MemoryError:
            do_bdd = False
    if do_explicit:
        t0 = time.perf_counter()
        W = R.ground_truth_W(inst, k=1)
        tm["explicit_precompute"] = time.perf_counter() - t0
    decided = 0
    for _ in range(moves):
        if not S:
            break
        c = rng.choice(sorted(S))
        S2 = S - {c}
        d = {}
        t0 = time.perf_counter(); d["knuth"] = R.good_time(inst, S2); tm["knuth"] += time.perf_counter() - t0
        t0 = time.perf_counter(); d["incremental"] = incremental_decide(inst, st, c); tm["incremental"] += time.perf_counter() - t0
        t0 = time.perf_counter(); d["enumerate"] = enumerate_decide(inst, S2); tm["enumerate"] += time.perf_counter() - t0
        if do_bdd:
            t0 = time.perf_counter(); d["bdd"] = bdd_decide(bdd, good, names, S2); tm["bdd"] += time.perf_counter() - t0
        if do_explicit:
            d["explicit"] = frozenset(S2) in W
        disagree += len(set(d.values())) > 1
        decided += 1
        if d["knuth"]:                                      # the gate admits: apply the removal
            S = S2
            st = incremental_state(inst, S)                 # (state refresh not timed: the authority's step)
    out["decisions"] = decided
    out["disagreements"] = disagree
    out["mean_ms"] = {k: 1000 * v / max(1, decided) for k, v in tm.items() if k in ("knuth", "incremental", "enumerate", "bdd")}
    out["precompute_s"] = {k: v for k, v in tm.items() if k.endswith("precompute") or k.endswith("setup")}
    return out


if __name__ == "__main__":
    rows = []
    for n in (10, 14):
        rows.append(run(n, 1, do_bdd=True, do_explicit=True))
    for n in (25, 50, 100, 200):
        rows.append(run(n, 1, do_bdd=True))
    for n in (500, 1000, 2000):
        rows.append(run(n, 1, do_bdd=False))
    for r in rows:
        print(json.dumps(r))
    json.dump(rows, open("exp_scale.json", "w"), indent=1)
