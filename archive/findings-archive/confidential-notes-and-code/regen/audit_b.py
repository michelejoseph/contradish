"""Independent audit of Theorem B (shared additive cost). CONFIDENTIAL.

The exact cost is computed a second way, by a different algorithm: Dijkstra over SETS of held conditions (state =
what is held; a move fires one independent rule whose prerequisites are held, at its cost). The cheapest state that
contains D is the shared cost. Nothing is reused from regen.cost_sum_exact.

Checked, separately:
  E   exact (subset enumeration) == exact (state-space Dijkstra)
  N   necessary:  max over c in D of exact single cost <= exact cost of D
  S1  sufficient: exact cost of D <= sum over c in D of exact single costs
  S2  sufficient: exact cost of D <= sum over c in D of tree cost        (the test used in Theorem B)
  T   tree cost >= exact single cost      (the upper bound the soundness rests on)
  R   the set-cover reduction: shared cost of the target == minimum cover, on random set-cover instances
Instances include cost-0 rules and cycles, which the original experiment did not.
"""
import heapq
import itertools
import json
import random

import regen as R


def exact_dijkstra(inst, held, D, cap=10 ** 9):
    rules = [r for r in inst.rules if r[3] == "ind"]
    start = frozenset(held)
    need = frozenset(D)
    dist = {start: 0}
    pq = [(0, 0, start)]
    k = 1
    while pq:
        d, _, S = heapq.heappop(pq)
        if d > dist.get(S, R.INF) or d > cap:
            continue
        if need <= S:
            return d
        for P, c, w, o in rules:
            if c not in S and P <= S:
                T = S | {c}
                nd = d + w
                if nd < dist.get(T, R.INF):
                    dist[T] = nd
                    heapq.heappush(pq, (nd, k, T))
                    k += 1
    return R.INF


def instance(seed, zero=0.2):
    rng = random.Random(seed)
    n = rng.randint(4, 7)
    rules = []
    for _ in range(n + rng.randint(2, 6)):
        c = rng.randrange(n)
        P = frozenset(rng.sample(range(n), rng.randint(0, 2))) - {c}
        w = 0 if rng.random() < zero else rng.randint(1, 3)
        rules.append((P, c, w, "ind" if rng.random() > 0.15 else "int"))
    return R.Instance(n, rules, budget=4)


def main():
    v = dict(cases=0, E=0, N=0, S1=0, S2=0, T=0)
    for seed in range(400):
        inst = instance(seed)
        rng = random.Random(seed)
        for _ in range(4):
            S = {c for c in range(inst.n) if rng.random() < 0.3}
            tree = R.tau_sum_tree(inst, S)
            single = {c: exact_dijkstra(inst, S, [c]) for c in range(inst.n)}
            for c in range(inst.n):
                v["T"] += tree[c] < single[c]
            for D in itertools.combinations(range(inst.n), 2):
                a = R.cost_sum_exact(inst, S, D, cap=10 ** 6)
                b = exact_dijkstra(inst, S, D)
                v["cases"] += 1
                v["E"] += a != b
                v["N"] += max(single[c] for c in D) > b
                v["S1"] += b > sum(single[c] for c in D)
                v["S2"] += b > sum(tree[c] for c in D)
    # the reduction
    red = dict(instances=0, mismatches=0)
    for seed in range(200):
        rng = random.Random(10_000 + seed)
        m = rng.randint(3, 6)
        sets = [frozenset(rng.sample(range(m), rng.randint(1, m))) for _ in range(rng.randint(2, 5))]
        if set().union(*sets) != set(range(m)):
            continue
        k = len(sets)
        # conditions: elements 0..m-1, sets m..m+k-1, target m+k
        rules = [(frozenset(), m + j, 1, "ind") for j in range(k)]
        rules += [(frozenset({m + j}), e, 0, "ind") for j, s in enumerate(sets) for e in s]
        rules += [(frozenset(range(m)), m + k, 0, "ind")]
        inst = R.Instance(m + k + 1, rules, budget=99)
        shared = exact_dijkstra(inst, set(), [m + k])
        cover = min(r for r in range(1, k + 1) for comb in itertools.combinations(sets, r)
                    if set().union(*comb) == set(range(m)))
        red["instances"] += 1
        red["mismatches"] += shared != cover
    out = dict(violations=v, reduction=red,
               verdict="0 everywhere means: the two exact procedures agree, the necessary and both sufficient tests hold, "
                       "and the reduction is exact")
    print(json.dumps(out, indent=1))
    json.dump(out, open("audit_b.json", "w"), indent=1)


if __name__ == "__main__":
    main()
