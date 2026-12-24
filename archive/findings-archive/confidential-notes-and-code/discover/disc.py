"""Discovery of preservation requirements nobody specified (confidential; offline; no model calls).

A world has K ternary attributes. Its outcome depends on a known part (attributes 0 and 1, which the system already
preserves) and a hidden distinction that is in neither the system's representation nor its verification criteria.
Every method gets the same observational log (raw attributes, as recorded) and the same budget of outcome queries at
states it chooses. No method is told where the hidden distinction is, what future questions will be asked, or what
the dependencies are.

A distinction is (attribute, value a, value b): a transformation that merges a and b of that attribute loses it.
A requirement is a set of distinctions not to merge. Truth is computed exactly over all 3^K states.
"""
import itertools
import json
import time

import numpy as np

K = 9
S0 = (0, 1)
FREE = tuple(j for j in range(K) if j not in S0)
PAIRS = [(0, 1), (0, 2), (1, 2)]


def known(X):
    return (X[:, 0] + X[:, 1] >= 3).astype(np.int8)


HIDDEN = {
    "single": lambda X: (X[:, 6] == 2),
    "and": lambda X: (X[:, 6] == 2) & (X[:, 7] == 2),
    "xor": lambda X: (X[:, 6] == 2) ^ (X[:, 7] == 2),
}


def y_of(kind):
    return lambda X: known(X) ^ HIDDEN[kind](X).astype(np.int8)


def y2(X):
    """A later question nobody asked yet: the same hidden attribute, a different distinction on it."""
    return (X[:, 0] >= 1).astype(np.int8) ^ np.isin(X[:, 6], (1, 2)).astype(np.int8)


ALL = np.array(list(itertools.product(range(3), repeat=K)), dtype=np.int8)
IDX = (ALL * (3 ** np.arange(K - 1, -1, -1))).sum(1)


def true_distinctions(f):
    """(j, a, b) such that swapping a and b of attribute j, all else equal, changes f somewhere."""
    yv = f(ALL)
    out = set()
    for j in range(K):
        for a, b in PAIRS:
            Xa = ALL[ALL[:, j] == a]
            Xb = Xa.copy()
            Xb[:, j] = b
            ib = (Xb * (3 ** np.arange(K - 1, -1, -1))).sum(1)
            if np.any(yv[(Xa * (3 ** np.arange(K - 1, -1, -1))).sum(1)] != yv[ib]):
                out.add((j, a, b))
    return out


class World:
    def __init__(self, kind, variation, spurious, noise, rng):
        self.f, self.kind, self.var, self.sp, self.eps, self.rng = y_of(kind), kind, variation, spurious, noise, rng
        self.queries = 0

    def _draw(self, n):
        X = self.rng.integers(0, 3, size=(n, K)).astype(np.int8)
        if self.var == "rare":
            for j in (6, 7):
                X[:, j] = np.where(self.rng.random(n) < 0.02, 2, self.rng.integers(0, 2, n))
        elif self.var == "constant":
            X[:, 6] = 0
            X[:, 7] = 0
        if self.sp:                                    # an observational correlate of the hidden attribute
            X[:, 5] = np.where(self.rng.random(n) < 0.9, X[:, 6], self.rng.integers(0, 3, n))
        return X

    def design(self, n):
        """States a method chooses to query: uniform over all states (an intervention sets every attribute, so the
        log's rarity, constancy and correlations do not apply; unrecorded attributes are still set by the world)."""
        return self.rng.integers(0, 3, size=(n, K)).astype(np.int8)

    def _y(self, X):
        y = self.f(X)
        return y ^ (self.rng.random(len(y)) < self.eps).astype(np.int8)

    def log(self, n):
        X = self._draw(n)
        y = self._y(X)
        if self.var == "unrecorded":
            X = X.copy()
            X[:, 6] = -1
            X[:, 7] = -1
        return X, y

    def query(self, X):
        """Outcome at chosen states. Attributes the system cannot record or set (unrecorded) are set by the world."""
        X = np.array(X, dtype=np.int8).reshape(-1, K).copy()
        if self.var == "unrecorded":
            X[:, 6] = self.rng.integers(0, 3, len(X))
            X[:, 7] = self.rng.integers(0, 3, len(X))
        self.queries += len(X)
        return self._y(X)


def all_pairs(attrs):
    return {(j, a, b) for j in attrs for a, b in PAIRS}


# ------------------------------------------------------------------------------------------------ methods
def m_provenance(w, X, y, B):
    """Conventional provenance: flag every distinction the planned transformation (keep S0, drop the rest) erases."""
    return all_pairs(FREE), {"evals": 0}


def _fd_error(X, y, cols):
    keys = (X[:, cols].astype(np.int64) + 1) @ (4 ** np.arange(len(cols)))
    u, inv = np.unique(keys, return_inverse=True)
    ones = np.bincount(inv, weights=y, minlength=len(u))
    tot = np.bincount(inv, minlength=len(u))
    return np.minimum(ones, tot - ones).sum() / len(y)          # g3-style error of the dependency cols -> y


def m_fdmine(w, X, y, B, tol=0.08):
    """Functional-dependency / specification mining (TANE-like, approximate): the smallest attribute set beyond S0
    on which y depends in the data. Its query budget is spent on random states (added to the log)."""
    if B:
        Xq = w.design(B)
        X, y = np.vstack([X, Xq]), np.concatenate([y, w.query(Xq)])
    ok = X[:, 2:].min(0) >= 0
    cand = [j for j in FREE if ok[j - 2]]
    evals = 0
    base = _fd_error(X, y, list(S0))
    evals += 1
    if base <= tol:
        return set(), {"evals": evals}
    best = None
    for r in (1, 2, 3):
        for A in itertools.combinations(cand, r):
            evals += 1
            e = _fd_error(X, y, list(S0) + list(A))
            # penalise apparent dependency that comes only from splitting the data thin
            cells = 9 * 3 ** r
            if e <= tol and len(y) / cells >= 3 and (best is None or e < best[0]):
                best = (e, A)
        if best:
            break
    return (all_pairs(best[1]) if best else set()), {"evals": evals}


def m_invariant(w, X, y, B, z=3.0):
    """Daikon-style likely invariants: the residual of y given S0 is tested for a dependence on each single
    attribute's values; a pair of values whose residual rates differ significantly is reported."""
    if B:
        Xq = w.design(B)
        X, y = np.vstack([X, Xq]), np.concatenate([y, w.query(Xq)])
    cell = X[:, 0] * 3 + X[:, 1]
    maj = np.zeros(9)
    for c in range(9):
        m = cell == c
        maj[c] = round(y[m].mean()) if m.any() else 0
    res = (y != maj[cell]).astype(float)
    out, evals = set(), 0
    for j in FREE:
        for a, b in PAIRS:
            evals += 1
            ma, mb = X[:, j] == a, X[:, j] == b
            if ma.sum() < 10 or mb.sum() < 10:
                continue
            pa, pb = res[ma].mean(), res[mb].mean()
            p = res[ma | mb].mean()
            se = np.sqrt(max(p * (1 - p), 1e-9) * (1 / ma.sum() + 1 / mb.sum()))
            if abs(pa - pb) / se > z:
                out.add((j, a, b))
    return out, {"evals": evals}


def _merged_equal(x1, x2, keep):
    return all(x1[j] == x2[j] for j in keep)


def m_cegar(w, X, y, B):
    """Counterexample-guided abstraction refinement. The abstraction keeps S0 plus refined distinctions. A
    counterexample is two states the abstraction identifies with different outcomes: from the log, and with the query
    budget from random pairs that agree on what is kept. Refinement adds the distinction separating most of them."""
    D = set()
    pool_X, pool_y = X, y
    if B:
        half = B // 2
        A = w.design(half)
        Bm = A.copy()
        Bm[:, 2:] = w.design(half)[:, 2:]
        pool_X = np.vstack([X, A, Bm])
        pool_y = np.concatenate([y, w.query(A), w.query(Bm)])
    rec = pool_X.min(1) >= 0
    Xs, ys = pool_X[rec] if rec.any() else pool_X[:0], pool_y[rec] if rec.any() else pool_y[:0]
    evals = 0
    for _ in range(6):
        keyparts = [Xs[:, j].astype(np.int64) for j in S0]
        key = keyparts[0] * 3 + keyparts[1]
        for (j, a, b) in sorted(D):
            key = key * 2 + (Xs[:, j] == a) * 1 + 0      # a coarse split per distinction
            key = key * 2 + (Xs[:, j] == b)
        votes = {}
        u, inv = np.unique(key, return_inverse=True)
        for g in range(len(u)):
            idx = np.where(inv == g)[0]
            if len(idx) < 2:
                continue
            idx = idx[:40]
            yy = ys[idx]
            for p, q in itertools.combinations(range(len(idx)), 2):
                if yy[p] == yy[q]:
                    continue
                evals += 1
                r1, r2 = Xs[idx[p]], Xs[idx[q]]
                for j in FREE:
                    if r1[j] != r2[j]:
                        t = (j, min(r1[j], r2[j]), max(r1[j], r2[j]))
                        if t not in D:
                            votes[t] = votes.get(t, 0) + 1
        if not votes:
            break
        t, v = max(votes.items(), key=lambda kv: kv[1])
        n_ce = sum(votes.values()) / 6.0
        if v < max(5, 0.25 * n_ce):                  # what remains looks like noise
            break
        D.add(t)
    # the requirement CEGAR's final abstraction enforces: every value pair its key separates
    out = set()
    for j in {t[0] for t in D}:
        for a, b in PAIRS:
            ka = tuple(((v == x) for (jj, x, y) in sorted(D) if jj == j for v in (a,)) ) + \
                 tuple(((v == y) for (jj, x, y) in sorted(D) if jj == j for v in (a,)))
            kb = tuple(((v == x) for (jj, x, y) in sorted(D) if jj == j for v in (b,))) + \
                 tuple(((v == y) for (jj, x, y) in sorted(D) if jj == j for v in (b,)))
            if ka != kb:
                out.add((j, a, b))
    return out, {"evals": evals}


def m_conjecture(w, X, y, B):
    """Conjecture-and-refute (theorem-discovery style): every conjecture "y is invariant under swapping a and b of
    attribute j" is kept until refuted by two recorded states that differ only there, or by query pairs (the budget
    is spread over the surviving conjectures in random order, two queries a test)."""
    out, evals = set(), 0
    rec = X.min(1) >= 0
    Xr, yr = X[rec], y[rec]
    alive = []
    for j in FREE:
        others = [i for i in range(K) if i != j]
        key = (Xr[:, others].astype(np.int64) @ (3 ** np.arange(K - 1)))
        for a, b in PAIRS:
            evals += 1
            ma, mb = Xr[:, j] == a, Xr[:, j] == b
            ka = dict(zip(key[ma].tolist(), yr[ma].tolist()))
            if any(k2 in ka and ka[k2] != v for k2, v in zip(key[mb].tolist(), yr[mb].tolist())):
                out.add((j, a, b))
            else:
                alive.append((j, a, b))
    left = B
    while left >= 2 and alive:
        for t in list(w.rng.permutation(len(alive))):
            if left < 2:
                break
            j, a, b = alive[t]
            if (j, a, b) in out:
                continue
            Q = w.design(1)
            Q[:, j] = a
            Q2 = Q.copy()
            Q2[:, j] = b
            left -= 2
            if w.query(Q)[0] != w.query(Q2)[0]:
                out.add((j, a, b))
        alive = [t for t in alive if t not in out]
    return out, {"evals": evals}


def m_intervene(w, X, y, B, reps=3):
    """Active learning by intervention (group testing per value pair): set attribute j to a and to b on a random
    background, repeat the pair `reps` times, and report the pair if the outcome differs in a majority. Tests run
    round-robin over the 21 value pairs in random order until the budget is spent."""
    out, evals = set(), 0
    tests = [(j, a, b) for j in FREE for a, b in PAIRS]
    left = B
    while left >= 2 * reps and len(out) < len(tests):
        for t in w.rng.permutation(len(tests)):
            if left < 2 * reps:
                break
            j, a, b = tests[t]
            if (j, a, b) in out:
                continue
            evals += 1
            Q = np.repeat(w.design(1), reps, 0)
            Q[:, j] = a
            Q2 = Q.copy()
            Q2[:, j] = b
            left -= 2 * reps
            if np.sum(w.query(Q) != w.query(Q2)) >= reps // 2 + 1:
                out.add((j, a, b))
    return out, {"evals": evals}


def m_twin(w, X, y, B):
    """The CAI twin method: two states identical in everything the current requirement distinguishes and different
    elsewhere; if their outcomes differ (confirmed by re-query), delta debugging over the differing attributes finds
    one attribute whose change flips the outcome, which yields the distinction and its witness pair."""
    D, witnesses = set(), []
    keep = set(S0)
    spent0 = w.queries
    left = lambda: B - (w.queries - spent0)

    def q1(x):
        return int(w.query(x)[0])

    def stable(x):                                # majority of three under noise
        return int(np.sum(w.query(np.repeat(x[None], 3, 0))) >= 2)

    if not B:
        return D, {"evals": 0, "witnesses": []}
    stall = 0
    while left() >= 8 and stall < 400:
        stall += 1
        x = w.design(1)[0]
        x2 = w.design(1)[0]
        for j in keep:
            x2[j] = x[j]
        for j in FREE:                    # identical in every distinction the current requirement keeps
            if (j, min(x[j], x2[j]), max(x[j], x2[j])) in D:
                x2[j] = x[j]
        if q1(x) == q1(x2):
            continue
        if left() < 8 or stable(x) == stable(x2):
            continue
        cur = x2.copy()
        ya = stable(x)
        diff = [j for j in range(K) if cur[j] != x[j]]
        while len(diff) > 1 and left() >= 3:     # move half of the differences toward x; keep the half that flips
            half = diff[: len(diff) // 2]
            t = cur.copy()
            for j in half:
                t[j] = x[j]
            if stable(t) == ya:
                diff = half
            else:
                cur = t
                diff = diff[len(diff) // 2:]
        if len(diff) == 1:
            j = diff[0]
            t = (j, min(cur[j], x[j]), max(cur[j], x[j]))
            if j not in S0 and t not in D:
                D.add(t)
                wx = cur.copy()
                wx2 = cur.copy()
                wx2[j] = x[j]
                witnesses.append((wx.tolist(), wx2.tolist()))
    return D, {"evals": len(witnesses), "witnesses": witnesses}


METHODS = {"provenance": m_provenance, "fd_mining": m_fdmine, "likely_invariants": m_invariant, "cegar": m_cegar,
           "conjecture_refute": m_conjecture, "intervention": m_intervene, "twin_cai": m_twin}


def future_transformations(rng, n=200):
    out = []
    for _ in range(n):
        ms = set()
        for _ in range(rng.integers(1, 4)):
            j = int(rng.choice(FREE))
            if rng.random() < 0.3:
                ms |= {(j, a, b) for a, b in PAIRS}          # drop the attribute
            else:
                a, b = PAIRS[rng.integers(0, 3)]
                ms.add((j, a, b))                           # merge two of its values
        # closure inside each attribute: merging (a,b) and (b,c) merges (a,c)
        for j in FREE:
            vals = {(a, b) for (jj, a, b) in ms if jj == j}
            if len(vals) >= 2:
                ms |= {(j, a, b) for a, b in PAIRS}
        out.append(ms)
    return out


def verify_acc(D, Dtrue, Ts):
    """Accuracy, sensitivity (unsafe caught) and specificity (safe passed) of checking each future transformation
    against requirement D, against the exact truth Dtrue."""
    tp = fn = tn = fp = 0
    for T in Ts:
        unsafe = bool(T & Dtrue)
        flagged = bool(T & D)
        tp += unsafe and flagged
        fn += unsafe and not flagged
        fp += (not unsafe) and flagged
        tn += (not unsafe) and not flagged
    return {"acc": (tp + tn) / len(Ts), "sens": tp / (tp + fn) if tp + fn else None,
            "spec": tn / (tn + fp) if tn + fp else None}


def independent_check(w, witnesses, reps=3):
    """A verifier that sees only the witness pairs re-queries each and keeps those whose outcomes still differ."""
    ok = 0
    for a, b in witnesses:
        da = np.sum(w.query(np.repeat(np.array(a)[None], reps, 0)))
        db = np.sum(w.query(np.repeat(np.array(b)[None], reps, 0)))
        ok += int((da >= 2) != (db >= 2))
    return ok


TRUTH = {k: true_distinctions(y_of(k)) for k in HIDDEN}
TRUTH2 = true_distinctions(y2)


def run(seeds=30, N=400, progress=None):
    rows = []
    conds = list(itertools.product(HIDDEN, ("varied", "rare", "constant", "unrecorded"), (False, True), (0, 60, 300),
                                   (0.0, 0.05)))
    for ci, (kind, var, sp, B, eps) in enumerate(conds):
        if progress and ci % 12 == 0:
            progress(ci, len(conds), rows)
        Dt = {t for t in TRUTH[kind] if t[0] in FREE}
        Dt2 = {t for t in TRUTH2 if t[0] in FREE}
        for s in range(seeds):
            rng = np.random.default_rng(10_000 * s + 7)
            Ts = future_transformations(np.random.default_rng(s + 99))
            for mi, (name, m) in enumerate(METHODS.items()):
                w = World(kind, var, sp, eps, np.random.default_rng([s, mi, conds.index((kind, var, sp, B, eps))]))
                X, y = w.log(N)
                w.queries = 0
                t0 = time.perf_counter()
                D, info = m(w, X, y, B)
                ms = (time.perf_counter() - t0) * 1000
                used = w.queries
                tp = len(D & Dt)
                vac = verify_acc(D, Dt, Ts)
                vac2 = verify_acc(D, Dt2, Ts)
                wit = info.get("witnesses")
                rows.append(dict(kind=kind, var=var, spurious=sp, B=B, eps=eps, seed=s, method=name,
                                 found=len(D), tp=tp, fd=len(D - Dt), n_true=len(Dt),
                                 recall=tp / len(Dt), precision=(tp / len(D)) if D else None,
                                 attr_recall=len({t[0] for t in D} & {t[0] for t in Dt}) / len({t[0] for t in Dt}),
                                 queries=used, evals=info.get("evals", 0), ms=round(ms, 2),
                                 v_acc=vac["acc"], v_sens=vac["sens"], v_spec=vac["spec"],
                                 v2_acc=vac2["acc"], v2_sens=vac2["sens"], v2_spec=vac2["spec"],
                                 witnesses=len(wit) if wit is not None else None,
                                 witnesses_confirmed=independent_check(w, wit) if wit else (0 if wit is not None else None)))
    return rows


if __name__ == "__main__":
    print({k: sorted(v) for k, v in TRUTH.items()}, sorted(TRUTH2))
