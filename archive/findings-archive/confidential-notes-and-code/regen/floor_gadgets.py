"""Constructions showing each pair of floors can diverge without bound (exact, computed for growing n)."""
import itertools
import json

import regen as R


def minfloor(n, rules, size, storable, party, targets, b):
    rs = rules if party == "system" else [r for r in rules if r[3] == "ind"]
    inst = R.Instance(n, [(P, c, w, "ind") for P, c, w, o in rs], budget=b)
    best = None
    for k in range(len(storable) + 1):
        for S in itertools.combinations(storable, k):
            cost = sum(size[c] for c in S)
            if best is not None and cost >= best:
                continue
            t = R.tau_time(inst, set(S))
            if all(t[c] <= b for c in targets):
                best = cost
    return best


def gadget(kind, n):
    """Returns (system floor or first floor, second floor) for the pair named by KIND, at scale n."""
    if kind == "sustain << recover":          # a lossy model does the tasks; the knowledge itself is gone
        K = list(range(n)); M = n; T = n + 1
        rules = [(frozenset({M}), T, 1, "int")]
        size = {**{k: 1 for k in K}, M: 1}
        return (minfloor(n + 2, rules, size, K + [M], "system", [T], 2),
                minfloor(n + 2, rules, size, K + [M], "system", K, 2))
    if kind == "recover << reconstruct":      # the system decodes its model; nobody else can
        K = list(range(n)); M = n
        rules = [(frozenset({M}), k, 1, "int") for k in K]
        size = {**{k: 1 for k in K}, M: 1}
        return (minfloor(n + 1, rules, size, K + [M], "system", K, 2),
                minfloor(n + 1, rules, size, K + [M], "independent", K, 2))
    if kind == "correct << reconstruct":      # checking a certificate is cheap; finding the answer is not
        K = [0]; C = 1; V = 2
        rules = [(frozenset({C}), V, 1, "ind"), (frozenset({0}), V, 1, "ind")]
        size = {0: n, C: 1}
        return (minfloor(3, rules, size, [0, C], "independent", [V], 2),
                minfloor(3, rules, size, [0, C], "independent", K, 2))
    if kind == "reconstruct << correct":      # the content is public; its correctness is a history of n acts
        O = 0; K = 1; V = 2; acts = list(range(3, 3 + n))
        rules = [(frozenset({O}), K, 1, "ind"), (frozenset(acts), V, 1, "ind")]
        size = {O: 1, **{a: 1 for a in acts}}
        return (minfloor(3 + n, rules, size, [O] + acts, "independent", [K], 2),
                minfloor(3 + n, rules, size, [O] + acts, "independent", [V], 2))
    if kind == "sustain << discover":         # the new thing needs raw observations the system's concepts never used
        M = 0; T = 1; X = 2; raw = list(range(3, 3 + n))
        rules = [(frozenset({M}), T, 1, "int"), (frozenset(raw), X, 1, "ind")]
        size = {M: 1, **{r: 1 for r in raw}}
        return (minfloor(3 + n, rules, size, [M] + raw, "system", [T], 2),
                minfloor(3 + n, rules, size, [M] + raw, "independent", [X], 2))
    if kind == "discover << correct":         # a single overlooked observation, against a long history of acts
        X = 0; V = 1; o = 2; acts = list(range(3, 3 + n))
        rules = [(frozenset({o}), X, 1, "ind"), (frozenset(acts), V, 1, "ind")]
        size = {o: 1, **{a: 1 for a in acts}}
        return (minfloor(3 + n, rules, size, [o] + acts, "independent", [X], 2),
                minfloor(3 + n, rules, size, [o] + acts, "independent", [V], 2))


def main():
    out = {}
    for kind in ("sustain << recover", "recover << reconstruct", "correct << reconstruct", "reconstruct << correct",
                 "sustain << discover", "discover << correct"):
        out[kind] = {n: gadget(kind, n) for n in (1, 2, 4, 8)}
        print(f"{kind:26}", "  ".join(f"n={n}: {a} vs {b}" for n, (a, b) in out[kind].items()))
    json.dump(out, open("floor_gadgets.json", "w"), indent=1)


if __name__ == "__main__":
    main()
