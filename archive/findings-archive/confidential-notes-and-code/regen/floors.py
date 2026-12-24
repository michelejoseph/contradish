"""Five floors, computed exactly. CONFIDENTIAL, offline.

A body of knowledge built from observations:
  O_j   raw observations                          K_i   knowledge derived from them (claims)
  M     the system's compact model (an abstraction it alone can run: internal rules)
  C_i   a certificate for claim i                 P_i   the provenance record of claim i (who established it, when)
Rules:
  K_i <- some O's            (independent: anyone can derive it, at cost w_i)
  M   <- all O's             (internal: training, cost big)
  K_i <- M                   (internal: the system answers from its model, cost 1)
  task_t <- M                (internal: what the system needs to do its job)
  V_i <- K_i                 (independent: verify by recomputing and comparing)
  V_i <- C_i                 (independent: verify by checking a certificate, cost 1)
  for an ASSIGNED claim (its truth is an act, not a computation): V_i <- P_i only
  X <- a set of O's the system's concepts do not use (independent): the thing the system cannot conceive
Floors (least number of retained conditions, budget b, the stated party, the stated targets):
  sustain      system, all its tasks
  recover      system, every K_i
  reconstruct  an independent party, every K_i
  correct      an independent party, every V_i
  discover     an independent party, X
"""
import itertools
import json
import random

import regen as R


def build(seed):
    rng = random.Random(seed)
    m, k = 4, 4
    O = list(range(m)); K = list(range(m, m + k)); M = m + k
    C = list(range(M + 1, M + 1 + k)); P = list(range(M + 1 + k, M + 1 + 2 * k))
    V = list(range(M + 1 + 2 * k, M + 1 + 3 * k)); T = M + 1 + 3 * k; X = T + 1
    n = X + 1
    assigned = set(rng.sample(K, rng.randint(0, 2)))
    rules = []
    for i in K:
        rules.append((frozenset(rng.sample(O, rng.randint(1, 3))), i, rng.randint(1, 4), "ind"))
        rules.append((frozenset({M}), i, 1, "int"))
    rules.append((frozenset(O), M, rng.randint(2, 6), "int"))
    rules.append((frozenset({M}), T, 1, "int"))
    for idx, i in enumerate(K):
        if i in assigned:
            rules.append((frozenset({P[idx]}), V[idx], 1, "ind"))
        else:
            rules.append((frozenset({i}), V[idx], 1, "ind"))
            rules.append((frozenset({C[idx]}), V[idx], 1, "ind"))
    rules.append((frozenset(rng.sample(O, rng.randint(1, 3))), X, rng.randint(1, 3), "ind"))
    storable = O + K + [M] + C + P
    size = {**{o: 4 for o in O}, **{i: 2 for i in K}, M: 1, **{c: 1 for c in C}, **{p: 1 for p in P}}
    b = rng.randint(3, 7)
    return dict(n=n, rules=rules, O=O, K=K, M=M, C=C, P=P, V=V, T=T, X=X, storable=storable, b=b, assigned=assigned,
                size=size)


def floor(w, party, targets):
    rules = w["rules"] if party == "system" else [r for r in w["rules"] if r[3] == "ind"]
    inst = R.Instance(w["n"], [(P, c, ww, "ind") for P, c, ww, o in rules], budget=w["b"])
    for size in range(len(w["storable"]) + 1):
        for S in itertools.combinations(w["storable"], size):
            t = R.tau_time(inst, set(S))
            if all(t[c] <= w["b"] for c in targets):
                return size
    return None                                            # unattainable even keeping everything


def five(w):
    """All five floors in storage units (observations 4, claims 2, model, certificates, provenance 1 each), from one
    pass over every subset of what can be kept."""
    sysi = R.Instance(w["n"], [(P, c, ww, "ind") for P, c, ww, o in w["rules"]], budget=w["b"])
    indi = R.Instance(w["n"], [r for r in w["rules"] if r[3] == "ind"], budget=w["b"])
    goals = dict(sustain=("s", [w["T"]]), recover=("s", w["K"]), reconstruct=("i", w["K"]),
                 correct=("i", w["V"]), discover=("i", [w["X"]]))
    best = {g: None for g in goals}
    st = w["storable"]
    for mask in range(1 << len(st)):
        S = {st[j] for j in range(len(st)) if mask >> j & 1}
        cost = sum(w["size"][c] for c in S)
        ts = R.tau_time(sysi, S)
        ti = R.tau_time(indi, S)
        for g, (who, tg) in goals.items():
            t = ts if who == "s" else ti
            if (best[g] is None or cost < best[g]) and all(t[c] <= w["b"] for c in tg):
                best[g] = cost
    return best


def main():
    rows = []
    for s in range(60):
        w = build(s)
        f = five(w)
        f["assigned"] = len(w["assigned"])
        rows.append(f)
    def frac(cond):
        ok = [r for r in rows if all(r[k] is not None for k in ("sustain", "recover", "reconstruct", "correct", "discover"))]
        return f"{sum(1 for r in ok if cond(r))}/{len(ok)}"
    names = ("sustain", "recover", "reconstruct", "correct", "discover")
    summary = {}
    for a, b_ in itertools.combinations(names, 2):
        summary[f"{a} vs {b_} (<, =, >)"] = [frac(lambda r: r[a] < r[b_]), frac(lambda r: r[a] == r[b_]),
                                            frac(lambda r: r[a] > r[b_])]
    summary["unattainable"] = {k: sum(1 for r in rows if r[k] is None) for k in ("sustain", "recover", "reconstruct", "correct", "discover")}
    summary["correct > reconstruct, by number of assigned claims"] = {
        a: f"{sum(1 for r in rows if r['assigned'] == a and r['correct'] is not None and r['reconstruct'] is not None and r['correct'] > r['reconstruct'])}/{sum(1 for r in rows if r['assigned'] == a)}"
        for a in (0, 1, 2)}
    print(json.dumps(summary, indent=1))
    json.dump(dict(rows=rows, summary=summary), open("floors.json", "w"), indent=1)


if __name__ == "__main__":
    main()
