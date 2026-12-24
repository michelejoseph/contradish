"""Experiments for probe.py. Equal budgets: Q outcome queries and E family fits per task for every method."""
import json
import time

import numpy as np

import probe as P

G8 = ["sum2", "diff2", "and2", "or2", "prod2", "sum3", "thr3", "sum4"]
Q, E = 400, 400000


def x1():
    return {"G8": P.information(G8), "G8+lut2": P.information(G8 + ["lut2"]),
            "arity_only": {"H_family_given_arity": sum(
                (sum(1 for f in G8 if P.ARITY[f] == a) / len(G8)) * np.log2(sum(1 for f in G8 if P.ARITY[f] == a))
                for a in {P.ARITY[f] for f in G8})}}


def methods(families, seed):
    rng = np.random.default_rng(seed)
    size = lambda f: len(P.fam_params(f))
    dl = sorted(families, key=lambda f: (P.ARITY[f], size(f)))
    return {
        "failure-guided": ("fg", None),
        "meta-search, description-length order": ("meta", dl),
        "meta-search, grammar order": ("meta", list(families)),
        "meta-search, random order": ("meta", list(rng.permutation(families))),
    }


def run_one(K, concept, families, method, spec, seed, noise=0.0, extra=None, reps=1, peel=False, oracle=None):
    rng = np.random.default_rng(seed)
    w = P.World(K, concept, rng, noise=noise, extra=extra)
    t0 = time.perf_counter()
    status = ""
    if spec[0] == "fg":
        h, fits, status = P.failure_guided(w, families, Q, rng, reps=reps, peel=peel)
    else:
        order = spec[1] if oracle is None else [oracle]
        h, fits = P.meta_search(w, order, Q, E)
    ms = (time.perf_counter() - t0) * 1000
    if extra is None:
        ok = P.correct(h, w)
    else:                                   # composite: did it identify the missing part?
        w2 = P.World(K, concept, np.random.default_rng(seed + 1))
        ok = P.correct(h, w2)
    return dict(K=K, family=concept[0], method=method, ok=ok, queries=w.queries, fits=fits, ms=round(ms, 2),
                status=status, found=None if h is None else h[0])


def x2(seeds=12):
    """Identification at equal budgets, as the number of attributes and the grammar grow."""
    rows = []
    for gname, fams in (("G8", G8[:-1]), ("G8+lut2", G8[:-1] + ["lut2"])):     # sum4 left out here (cost at K=24)
        for K in (8, 16, 24):
            for f in fams:
                if f == "lut2":
                    continue
                for s in range(seeds):
                    rng = np.random.default_rng([K, s, fams.index(f)])
                    c = P.random_concept(f, K, rng)
                    for m, spec in methods(fams, s).items():
                        rows.append(dict(grammar=gname, **run_one(K, c, fams, m, spec, 1000 + s)))
                    rows.append(dict(grammar=gname, **run_one(K, c, fams, "oracle family, meta-search", ("meta", None),
                                                               1000 + s, oracle=f)))
    return rows


def x3(seeds=20, followups=8, K=12):
    """A primitive outside the grammar. Failure-guided invention keeps the probed table as a new primitive,
    abstracted over which two attributes it binds; later tasks use the same function on other attributes
    (structured novelty) or a fresh random function each time (incompressible). Adoption by MDL: keep the invented
    primitive only if it pays for itself (a 9-bit table) by later savings."""
    fams = G8[:-1]
    rows = []
    for s in range(seeds):
        rng = np.random.default_rng(5000 + s)
        while True:
            c = P.random_concept("lut2", K, rng)
            t = np.array(c[2], dtype=bool)
            if not any(np.array_equal(t, P.local_table(f, p, order).astype(bool))
                       for f in ("sum2", "diff2", "and2", "or2", "prod2") for p in P.fam_params(f)
                       for order in ([0, 1], [1, 0])):
                break
        w = P.World(K, c, rng)
        h, fits, status = P.failure_guided(w, fams, Q, rng)
        T = None
        if status.startswith("no family fits"):
            T = tuple(int(ch) for ch in status.rsplit(": ", 1)[1])
        first_q = w.queries
        for kind in ("structured", "incompressible"):
            for i in range(followups):
                r2 = np.random.default_rng([s, i, kind == "structured"])
                if kind == "structured":
                    S = tuple(sorted(r2.choice(K, 2, replace=False).tolist()))
                    c2 = ("lut2", S, c[2])
                else:
                    c2 = P.random_concept("lut2", K, r2)
                for arm in ("invented primitive first, then failure-guided", "failure-guided from scratch"):
                    w2 = P.World(K, c2, np.random.default_rng([s, i, 7, kind == "structured"]))
                    ok, used_invented = False, False
                    if arm.startswith("invented") and T is not None:
                        # the new primitive: the invented table on any ordered pair; at most 64 queries, verified
                        X = np.zeros((0, K), dtype=np.int8)
                        y = np.zeros(0, dtype=bool)
                        hit = None
                        while w2.queries + 32 <= 64 and hit is None:
                            Xb = w2.rand(16)
                            X, y = np.vstack([X, Xb]), np.concatenate([y, w2.query(Xb)])
                            for a in range(K):
                                for b in range(K):
                                    if a != b and np.array_equal(P.ev("lut2", [X[:, a], X[:, b]], T), y):
                                        Xv = w2.rand(16)
                                        if np.array_equal(P.ev("lut2", [Xv[:, a], Xv[:, b]], T), w2.query(Xv)):
                                            hit = ("lut2", (a, b), T)
                                        break
                                if hit:
                                    break
                        if hit is not None:
                            ok, used_invented = P.correct(hit, w2), True
                    if not used_invented:
                        hh, _, st = P.failure_guided(w2, fams, Q, np.random.default_rng(i))
                        if st.startswith("no family fits"):
                            head, tab = st.rsplit(": ", 1)
                            Rn = [int(v) for v in head.rsplit(" ", 1)[1].split("/")]
                            Tn = tuple(int(ch) for ch in tab)
                            ok = len(Rn) == 2 and P.correct(("lut2", tuple(Rn), Tn), w2)
                    rows.append(dict(seed=s, kind=kind, i=i, arm=arm, ok=bool(ok), queries=w2.queries, used_invented=used_invented,
                                     invented=T is not None, first_queries=first_q))
    return rows


def x4(seeds=20, K=8):
    """Counterexamples: a composite of a missing primitive and an expressible one; noise; high arity; a global
    primitive. The meta-search baseline (description-length order, the grammar given) is run beside each."""
    rows = []
    fams = G8
    for s in range(seeds):
        rng = np.random.default_rng(7000 + s)
        # composite
        c = P.random_concept("sum2", K, rng)
        ex = P.random_concept("eq", K, rng, avoid=c[1])
        for peel in (False, True):
            rows.append(dict(case="composite (sum2 XOR eq)", variant=f"peel={peel}",
                             **run_one(K, c, fams, "failure-guided", ("fg",), 70 + s, extra=ex, peel=peel)))
        # noise
        c = P.random_concept(["sum2", "and2", "thr3"][s % 3], K, rng)
        for reps in (1, 3, 5):
            rows.append(dict(case="noise 0.05", variant=f"reps={reps}",
                             **run_one(K, c, fams, "failure-guided", ("fg",), 80 + s, noise=0.05, reps=reps)))
        rows.append(dict(case="noise 0.05", variant="-", **run_one(K, c, fams, "meta-search, DL order",
                                                                    ("meta", sorted(fams, key=lambda f: P.ARITY[f])),
                                                                    80 + s, noise=0.05)))
        # high arity and global
        for f in ("sum4", "sum5", "sum8"):
            fam2 = fams + [f] if f not in fams else fams
            c = P.random_concept(f, K, rng)
            rows.append(dict(case=f"arity {P.ARITY[f]}", variant="-",
                             **run_one(K, c, fam2, "failure-guided", ("fg",), 90 + s)))
            rows.append(dict(case=f"arity {P.ARITY[f]}", variant="-",
                             **run_one(K, c, fam2, "meta-search, DL order",
                                       ("meta", sorted(fam2, key=lambda g: P.ARITY[g])), 90 + s)))
    return rows


if __name__ == "__main__":
    import sys
    which = sys.argv[1]
    out = {"x1": x1, "x2": x2, "x3": x3, "x4": x4}[which]()
    json.dump(out, open(f"results/{which}.json", "w"), indent=1, default=str)
