"""Do representational failures say which primitive is missing? (confidential; offline; no model calls)

States x in Z_3^K. A learner holds only the eq primitive (x_j = v). A task's outcome is one concept from a family it
lacks. Families (each a primitive that could be invented), with their arity:
    sum2  x_i + x_j = v        diff2 x_i - x_j = v       and2  x_i = v and x_j = w     or2  x_i = v or x_j = w
    prod2 x_i * x_j = v        sum3  x_i + x_j + x_l = v  thr3  x_i + x_j + x_l >= t (integers)
    sum4, sum5 (sums of 4 or 5)   lut2: any function of two attributes (the catch-all)
A failure signature is what the failure leaves when it is probed: the set of attributes that matter (found by
membership queries) and the outcome table over them (probed on two backgrounds). Failure-guided invention fits the
candidate families on that table only. Baselines search the families over all attribute sets with random queries.
"""
import itertools
import math

import numpy as np

V = (0, 1, 2)


def fam_params(name):
    if name == "lut2":                                   # every non-constant table of two attributes
        return [tuple(int(b) for b in format(i, "09b")) for i in range(1, 511)]
    return {"eq": [(v,) for v in V], "sum2": [(v,) for v in V], "diff2": [(v,) for v in V],
            "and2": [(v, w) for v in V for w in V], "or2": [(v, w) for v in V for w in V],
            "prod2": [(v,) for v in V], "sum3": [(v,) for v in V], "thr3": [(t,) for t in range(1, 7)],
            "sum4": [(v,) for v in V], "sum5": [(v,) for v in V], "sum8": [(v,) for v in V]}[name]


ARITY = {"eq": 1, "sum2": 2, "diff2": 2, "and2": 2, "or2": 2, "prod2": 2, "sum3": 3, "thr3": 3, "sum4": 4,
         "sum5": 5, "sum8": 8, "lut2": 2}


def ev(name, cols, p):
    """cols: list of attribute columns (int arrays) in the member's order."""
    if name == "eq":
        return cols[0] == p[0]
    if name in ("sum2", "sum3", "sum4", "sum5", "sum8"):
        return sum(c.astype(int) for c in cols) % 3 == p[0]
    if name == "diff2":
        return (cols[0].astype(int) - cols[1]) % 3 == p[0]
    if name == "and2":
        return (cols[0] == p[0]) & (cols[1] == p[1])
    if name == "or2":
        return (cols[0] == p[0]) | (cols[1] == p[1])
    if name == "prod2":
        return (cols[0].astype(int) * cols[1]) % 3 == p[0]
    if name == "thr3":
        return sum(c.astype(int) for c in cols) >= p[0]
    if name == "lut2":
        return np.array(p, dtype=bool)[cols[0].astype(int) * 3 + cols[1]]
    raise ValueError(name)


def orders(name, S):
    """Attribute orders a family's members take on an attribute set (asymmetric families need both)."""
    return [S, S[::-1]] if name in ("diff2", "and2", "or2", "lut2") and len(S) == 2 else [S]


def local_table(name, p, order_axes):
    a = len(order_axes)
    grid = np.array(list(itertools.product(V, repeat=a)), dtype=np.int8)
    cols = [grid[:, i] for i in order_axes]
    return ev(name, cols, p)


def canon(table, a):
    """Canonical form of an outcome table over a attributes: least over permutations of the axes."""
    t = np.asarray(table, dtype=np.int8).reshape((3,) * a)
    return min(tuple(np.transpose(t, perm).ravel().tolist()) for perm in itertools.permutations(range(a)))


# ---------------------------------------------------------------------------------------------- information content
def information(families):
    """Exact H(family) and H(family | signature) with a uniform prior over families and over each family's members,
    where the signature is (arity, canonical outcome table on the relevant attributes)."""
    sig_counts = {}
    for f in families:
        a = ARITY[f]
        members = []
        for p in fam_params(f):
            for perm in itertools.permutations(range(a)) if f in ("diff2", "and2", "or2") else [tuple(range(a))]:
                members.append(canon(local_table(f, p, list(perm)), a))
        for m in members:
            sig_counts.setdefault((a, m), {}).setdefault(f, 0)
            sig_counts[(a, m)][f] += 1.0 / len(members) / len(families)
    H = math.log2(len(families))
    Hc = 0.0
    alias = []
    correct = 0.0
    for s, d in sig_counts.items():
        ps = sum(d.values())
        for f, q in d.items():
            Hc -= q * math.log2(q / ps)
        correct += max(d.values())
        if len(d) > 1:
            alias.append({"arity": s[0], "table": "".join(map(str, s[1])), "families": sorted(d)})
    return {"H_family": H, "H_family_given_signature": Hc, "bits_revealed": H - Hc, "map_accuracy": correct,
            "signatures": len(sig_counts), "aliases": alias}


# ---------------------------------------------------------------------------------------------- the world
class World:
    def __init__(self, K, concept, rng, noise=0.0, extra=None):
        self.K, self.c, self.rng, self.noise, self.extra = K, concept, rng, noise, extra
        self.queries = 0

    def f(self, X):
        name, S, p = self.c
        y = ev(name, [X[:, j] for j in S], p)
        if self.extra is not None:                       # composite: XOR with a concept the learner can express
            n2, S2, p2 = self.extra
            y = y ^ ev(n2, [X[:, j] for j in S2], p2)
        return y

    def query(self, X):
        X = np.atleast_2d(X)
        self.queries += len(X)
        y = self.f(X)
        if self.noise:
            y = y ^ (self.rng.random(len(y)) < self.noise)
        return y

    def rand(self, n):
        return self.rng.integers(0, 3, size=(n, self.K)).astype(np.int8)


def random_concept(name, K, rng, avoid=()):
    a = ARITY[name]
    S = tuple(sorted(rng.choice([j for j in range(K) if j not in avoid], a, replace=False).tolist()))
    if name == "lut2":
        while True:
            t = tuple(int(b) for b in rng.integers(0, 2, 9))
            if len(set(t)) > 1:
                return (name, S, t)
    ps = fam_params(name)
    return (name, S, ps[rng.integers(len(ps))])


def correct(concept_hat, w, n=3000):
    if concept_hat is None:
        return False
    X = w.rand(n)
    name, S, p = concept_hat
    return bool(np.mean(ev(name, [X[:, j] for j in S], p) == w.f(X)) >= 0.995)


# ---------------------------------------------------------------------------------------------- fitting
def fit_family(name, S, X, y):
    """A member of family `name` on attribute set S consistent with (X, y), or None. One fit = one call."""
    for order in orders(name, S):
        cols = [X[:, j] for j in order]
        if name == "lut2":
            idx = cols[0].astype(int) * 3 + cols[1]
            t = [None] * 9
            ok = True
            for cell in range(9):
                m = idx == cell
                if m.any():
                    vals = set(y[m].tolist())
                    if len(vals) > 1:
                        ok = False
                        break
                    t[cell] = int(vals.pop())
            if ok:
                return (name, tuple(order), tuple(0 if v is None else v for v in t))
            continue
        for p in fam_params(name):
            if np.array_equal(ev(name, cols, p), y):
                return (name, tuple(order), p)
    return None


def meta_search(w, order, Q, E, batch=16):
    """Baseline: random queries; search the families in the given order, each over every attribute set; accept the
    first consistent member that predicts a fresh batch."""
    X = np.zeros((0, w.K), dtype=np.int8)
    y = np.zeros(0, dtype=bool)
    fits = 0
    pending = None
    while w.queries + batch <= Q:
        Xb = w.rand(batch)
        yb = w.query(Xb)
        if pending is not None:
            nm, S, p = pending
            if np.array_equal(ev(nm, [Xb[:, j] for j in S], p), yb):
                return pending, fits
            pending = None
        X, y = np.vstack([X, Xb]), np.concatenate([y, yb])
        for name in order:
            for S in itertools.combinations(range(w.K), ARITY[name]):
                fits += 1
                if fits > E:
                    return None, fits
                h = fit_family(name, S, X, y)
                if h is not None:
                    pending = h
                    break
            if pending is not None:
                break
    return None, fits


def qmaj(w, X, reps):
    X = np.atleast_2d(X)
    if reps == 1:
        return w.query(X)
    return sum(w.query(X).astype(int) for _ in range(reps)) * 2 > reps


def relevant(w, budget, rng, confirm=24, reps=1, R0=()):
    """Membership-query junta search: find a pair of states with different outcomes and walk from one to the other
    by halves to a single attribute whose change flips the outcome; repeat on pairs that agree on what was found,
    until `confirm` such pairs in a row show no difference. With reps > 1 every outcome is a majority vote."""
    R = set(R0)
    quiet = 0
    while quiet < confirm and w.queries + 2 * reps <= budget:
        x = w.rand(1)[0]
        x2 = w.rand(1)[0]
        for j in R:
            x2[j] = x[j]
        a, b = qmaj(w, np.stack([x, x2]), reps)
        if a == b:
            quiet += 1
            continue
        quiet = 0
        diff = [j for j in range(w.K) if x[j] != x2[j]]
        lo, hi, ylo = x.copy(), x2.copy(), a
        while len(diff) > 1 and w.queries + reps <= budget:
            half = diff[: len(diff) // 2]
            mid = lo.copy()
            for j in half:
                mid[j] = hi[j]
            ym = qmaj(w, mid[None], reps)[0]
            if ym != ylo:
                hi, diff = mid, half
            else:
                lo, ylo, diff = mid, ym, diff[len(diff) // 2:]
        if len(diff) == 1:
            R.add(diff[0])
    return sorted(R)


def probe(w, R, budget, reps=1):
    """The outcome table over R, on two backgrounds; None if the two disagree (R is not all that matters) or the
    budget does not cover it. reps > 1 takes a majority per cell (for noise)."""
    a = len(R)
    grid = np.array(list(itertools.product(V, repeat=a)), dtype=np.int8)
    tabs = []
    for _ in range(2):
        if w.queries + reps * len(grid) > budget:
            return None
        X = np.repeat(w.rand(1), len(grid), 0)
        X[:, R] = grid
        votes = sum(w.query(X).astype(int) for _ in range(reps))
        tabs.append(votes * 2 > reps)
    return tabs[0] if np.array_equal(tabs[0], tabs[1]) else None


def failure_guided(w, families, Q, rng, reps=1, peel=False):
    """Fit the candidate families only on the probed table, in order of family size (Occam). Returns
    (concept, fits, signature status). With peel, first try removing an expressible eq factor (composite tasks)."""
    R, T = [], None
    for attempt in range(3):                    # a table that differs between backgrounds means R is incomplete
        R = relevant(w, Q, rng, confirm=24 * (attempt + 1), reps=reps, R0=R)
        if not R:
            continue
        T = probe(w, R, Q, reps)
        if T is not None:
            break
    if not R:
        return None, 0, "no relevant attributes found"
    if T is None:
        return None, 0, f"table over {len(R)} attributes not obtained (budget or not a junta)"
    grid = np.array(list(itertools.product(V, repeat=len(R))), dtype=np.int8)
    fits = 0
    size = lambda f: len(fam_params(f))
    for name in sorted(families, key=lambda f: (ARITY[f], size(f))):
        if ARITY[name] != len(R):
            continue
        fits += 1
        h = fit_family(name, tuple(range(len(R))), grid, T)
        if h is not None:
            nm, order, p = h
            return (nm, tuple(R[i] for i in order), p), fits, "fitted"
    if peel:
        for r_i, r in enumerate(R):
            for v in V:
                T2 = T ^ (grid[:, r_i] == v)
                rest = [i for i in range(len(R)) if i != r_i]
                sub = grid[:, rest]
                # the rest must not depend on r any more
                key = (sub.astype(int) @ (3 ** np.arange(len(rest)))) if rest else np.zeros(len(grid), int)
                if any(len(set(T2[key == k].tolist())) > 1 for k in set(key.tolist())):
                    continue
                first = {}
                for k, t in zip(key.tolist(), T2.tolist()):
                    first.setdefault(k, t)
                subgrid = np.array(list(itertools.product(V, repeat=len(rest))), dtype=np.int8)
                kk = (subgrid.astype(int) @ (3 ** np.arange(len(rest)))) if rest else np.zeros(1, int)
                Tsub = np.array([first[k] for k in kk.tolist()], dtype=bool)
                for name in sorted(families, key=lambda f: (ARITY[f], size(f))):
                    if ARITY[name] != len(rest):
                        continue
                    fits += 1
                    h = fit_family(name, tuple(range(len(rest))), subgrid, Tsub)
                    if h is not None:
                        nm, order, p = h
                        return (nm, tuple(R[rest[i]] for i in order), p), fits, f"fitted after peeling eq on {r}"
    return None, fits, f"no family fits the table over {len(R)} attributes {'/'.join(map(str, R))}: " + \
        "".join(str(int(b)) for b in T)
