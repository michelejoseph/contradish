"""
contradish/fidelity.py -- one condition, two directions: the definitions of docs/FIDELITY.md as code, and an exhaustive
check of its propositions over every function on small finite sets (contradish theory check).

A step T: X -> Y is faithful when D(T(x)) = pi(G(x)) for every x, where
    G   the governing projection (what ought to decide: evidence, rules and facts from sources with standing,
        obligations, the objective)
    D   the decision projection (what of the output matters)
    pi  what the governing content prescribes.

classify(...) returns "faithful", or the failure with its witness:
    leakage      two inputs alike in G, decided differently
    loss         two inputs the policy separates, decided alike
    mislabeling  no leakage and no loss, but a governing class decided wrongly

Functions are dicts (finite) or callables; domains are lists.
"""

from __future__ import annotations

import itertools
import random
from typing import Callable, Optional


def _f(m) -> Callable:
    return m if callable(m) else (lambda x: m[x])


def leakage(X: list, T, G, D) -> Optional[tuple]:
    """A pair alike under G and decided differently, or None."""
    T, G, D = _f(T), _f(G), _f(D)
    seen = {}
    for x in X:
        g, d = G(x), D(T(x))
        if g in seen and seen[g][1] != d:
            return (seen[g][0], x)
        seen.setdefault(g, (x, d))
    return None


def loss(X: list, T, G, D, pi) -> Optional[tuple]:
    """A pair decided alike that the policy separates, or None."""
    T, G, D, pi = _f(T), _f(G), _f(D), _f(pi)
    seen = {}
    for x in X:
        d, p = D(T(x)), pi(G(x))
        if d in seen and seen[d][1] != p:
            return (seen[d][0], x)
        seen.setdefault(d, (x, p))
    return None


def faithful(X: list, T, G, D, pi) -> bool:
    T, G, D, pi = _f(T), _f(G), _f(D), _f(pi)
    return all(D(T(x)) == pi(G(x)) for x in X)


def classify(X: list, T, G, D, pi) -> dict:
    """Proposition 1: faithful, or exactly which failure, with its witness."""
    if faithful(X, T, G, D, pi):
        return {"verdict": "faithful"}
    w = leakage(X, T, G, D)
    if w:
        return {"verdict": "leakage", "witness": w}
    w = loss(X, T, G, D, pi)
    if w:
        return {"verdict": "loss", "witness": w}
    Tf, Gf, Df, pf = _f(T), _f(G), _f(D), _f(pi)
    bad = next(x for x in X if Df(Tf(x)) != pf(Gf(x)))
    return {"verdict": "mislabeling", "witness": (bad,)}


def repairable_downstream(X: list, f, G, pi) -> bool:
    """Proposition 3's condition: no output of f is shared by inputs with different prescribed decisions."""
    f, G, pi = _f(f), _f(G), _f(pi)
    seen = {}
    for x in X:
        y, p = f(x), pi(G(x))
        if y in seen and seen[y] != p:
            return False
        seen[y] = p
    return True


# ------------------------------------------------------------------------------------------- the exhaustive check

def _maps(dom: list, cod: list):
    for vals in itertools.product(cod, repeat=len(dom)):
        yield dict(zip(dom, vals))


def check(seed: int = 0, samples: int = 20000) -> dict:
    """Confirm the lemma and Propositions 1-4 over every function on small finite sets (Proposition 4 also on a random sample
    of larger tuples). Returns counts and any counterexample (there should be none)."""
    X, Y, Gm, Dl = [0, 1, 2], ["a", "b", "c"], [0, 1], ["p", "q"]
    out = {"cases": {}, "counterexamples": []}

    def bad(name, *w):
        out["counterexamples"].append((name,) + w)

    n = 0
    for f in _maps(X, Y):                                   # lemma: ker(f) is inside ker(g o f)
        for g in _maps(Y, Dl):
            n += 1
            for x, x2 in itertools.combinations(X, 2):
                if f[x] == f[x2] and g[f[x]] != g[f[x2]]:
                    bad("lemma", f, g)
    out["cases"]["lemma: kernels only grow"] = n

    n = 0
    kinds = {"faithful": 0, "leakage": 0, "loss": 0, "mislabeling": 0}
    for T in _maps(X, Y):                                   # Proposition 1
        for G in _maps(X, Gm):
            for D in _maps(Y, Dl):
                for pi in _maps(Gm, Dl):
                    n += 1
                    c = classify(X, T, G, D, pi)
                    kinds[c["verdict"]] += 1
                    lf = leakage(X, T, G, D) is None
                    sf = loss(X, T, G, D, pi) is None
                    fa = faithful(X, T, G, D, pi)
                    if fa != (lf and sf and all(D[T[x]] == pi[G[x]] for x in X)):
                        bad("proposition 1", T, G, D, pi)
                    if c["verdict"] == "leakage":
                        a, b = c["witness"]
                        if not (G[a] == G[b] and D[T[a]] != D[T[b]]):
                            bad("proposition 1 leakage witness", T, G, D, pi)
                    if c["verdict"] == "loss":
                        a, b = c["witness"]
                        if not (D[T[a]] == D[T[b]] and pi[G[a]] != pi[G[b]]):
                            bad("proposition 1 loss witness", T, G, D, pi)
                    if c["verdict"] == "mislabeling" and not (lf and sf):
                        bad("proposition 1 mislabeling", T, G, D, pi)
    out["cases"]["proposition 1: faithful = leakage-free, loss-free, correctly labeled"] = n
    out["theorem_1_verdicts"] = kinds

    n2 = n3 = 0
    for f in _maps(X, Y):                                   # Propositions 2 and 3
        for G in _maps(X, Gm):
            for pi in _maps(Gm, Dl):
                some_g = any(all(g[f[x]] == pi[G[x]] for x in X) for g in _maps(Y, Dl))
                n3 += 1
                if some_g != repairable_downstream(X, f, G, pi):
                    bad("proposition 3", f, G, pi)
                ident = {y: y for y in Y}
                if loss(X, f, G, ident, pi):
                    n2 += 1
                    if some_g:
                        bad("proposition 2", f, G, pi)
    out["cases"]["proposition 2: a loss in f defeats every later step"] = n2
    out["cases"]["proposition 3: a later step can repair f exactly when no output collides"] = n3

    rng = random.Random(seed)                                # Proposition 4, sampled over a larger space
    G2s, Z = [0, 1, 2], ["u", "v", "w"]
    n = 0
    for _ in range(samples):
        G = {x: rng.choice(Gm) for x in X}
        pi1 = {g: rng.choice(G2s) for g in Gm}
        G2 = {y: rng.choice(G2s) for y in Y}
        f = {x: rng.choice([y for y in Y if G2[y] == pi1[G[x]]] or Y) for x in X}
        if any(G2[f[x]] != pi1[G[x]] for x in X):
            continue                                         # f is not faithful into G2: not a premise of Proposition 4
        pi2 = {g: rng.choice(Dl) for g in G2s}
        D = {z: rng.choice(Dl) for z in Z}
        g = {y: rng.choice([z for z in Z if D[z] == pi2[G2[y]]] or Z) for y in Y}
        if any(D[g[y]] != pi2[G2[y]] for y in Y):
            continue
        n += 1
        if any(D[g[f[x]]] != pi2[pi1[G[x]]] for x in X):
            bad("proposition 4", f, g)
    out["cases"]["proposition 4: faithful steps compose (sampled)"] = n
    from contradish import corroboration as _C
    c5 = _C.check(n=200, seed=seed)
    for p in c5["problems"]:
        bad("proposition 5", p)
    out["cases"]["proposition 5: no evidentiary amplification without a new root (random provenance graphs)"] = c5["cases"]
    from contradish import certainty as _K
    c6 = _K.theory(n=200, seed=seed)
    for p in c6["problems"]:
        bad("proposition 6", p)
    out["cases"]["proposition 6: certainty is earned only by new discriminating evidence with standing (random histories)"] = c6["cases"]
    out["holds"] = not out["counterexamples"]
    return out


def render(r: dict) -> str:
    lines = ["contradish theory check: docs/FIDELITY.md, every function on small finite sets", ""]
    for k, v in r["cases"].items():
        lines.append(f"  {v:7d} cases  {k}")
    v = r["theorem_1_verdicts"]
    lines += ["", f"  proposition 1 sorted every case into one of: faithful {v['faithful']}, leakage {v['leakage']}, "
              f"loss {v['loss']}, mislabeling {v['mislabeling']}", "",
              "  " + ("all hold: no counterexample" if r["holds"] else f"{len(r['counterexamples'])} COUNTEREXAMPLES"),
              "  (an exhaustive check over small sets confirms the definitions, the code and the proofs agree; the "
              "proofs in docs/FIDELITY.md cover all sets)"]
    return "\n".join(lines)
