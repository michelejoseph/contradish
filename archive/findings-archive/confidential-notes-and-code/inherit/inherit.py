"""What a successor can inherit of a discoverer's capacity (confidential; offline; no model calls).

Worlds: states x in Z_3^K. A task's outcome is one hidden concept or the XOR of two. A concept is a predicate of a type:
    eq    x_j == v                     sum2  x_i + x_j == v (mod 3)
    and2  x_i == v and x_j == w        sum3  x_i + x_j + x_l == v (mod 3)
A learner queries outcomes at states it chooses (uniformly at random), in batches, and searches candidate hypotheses
(one concept, or the XOR of two) in an order given by its prior: inherited concepts first, then the concept types it
has, in its order. Its budgets are fixed and equal for every recipient: Q outcome queries and E hypothesis evaluations
per task. A learner with meta-capacity, when its types are exhausted, may search a type from the grammar it does not yet
have (the evaluations count). With a verification procedure it accepts a hypothesis only after it predicts a fresh
batch; without one it accepts the first hypothesis consistent with what it has seen.

Inheritable objects, kept apart:
    evidence      the predecessor's query logs (states, outcomes) for its tasks
    conclusions   the concept sets it accepted for its tasks
    concepts      its library: the union of those concepts (finished abstractions)
    methods       its concept types, in order (what to search, and in what order)
    verification  its acceptance test, and a witness pair for each concept in its library
    meta          the capacity to search for a type it does not have
"""
import itertools

import numpy as np

K = 8
TYPES = ("eq", "sum2", "and2", "sum3")


def space(t):
    if t == "eq":
        return [(t, (j,), (v,)) for j in range(K) for v in range(3)]
    if t == "sum2":
        return [(t, c, (v,)) for c in itertools.combinations(range(K), 2) for v in range(3)]
    if t == "and2":
        return [(t, c, (v, w)) for c in itertools.combinations(range(K), 2) for v in range(3) for w in range(3)]
    if t == "sum3":
        return [(t, c, (v,)) for c in itertools.combinations(range(K), 3) for v in range(3)]
    raise ValueError(t)


SPACE = {t: space(t) for t in TYPES}


def ev(c, X):
    t, ix, vs = c
    if t == "eq":
        return X[:, ix[0]] == vs[0]
    if t == "sum2":
        return (X[:, ix[0]].astype(int) + X[:, ix[1]]) % 3 == vs[0]
    if t == "and2":
        return (X[:, ix[0]] == vs[0]) & (X[:, ix[1]] == vs[1])
    return (X[:, ix[0]].astype(int) + X[:, ix[1]] + X[:, ix[2]]) % 3 == vs[0]


def outcome(h, X):
    y = np.zeros(len(X), dtype=bool)
    for c in h:
        y ^= ev(c, X)
    return y


class Task:
    """A hidden hypothesis, possibly seen through a change of representation: the learner sees z = enc(x)."""

    def __init__(self, h, enc=None, dec=None):
        self.h, self.enc, self.dec = h, enc, dec

    def query(self, Z):
        X = self.dec(Z) if self.dec else Z
        return outcome(self.h, X)


def pack(B):
    return np.packbits(B, axis=-1)


def search(cands, Zs, ys, budget, start=0):
    """Hypotheses in prior order: singles, then XOR pairs inside growing prefixes of the candidate list. Returns
    (hypothesis or None, evaluations used)."""
    if not cands:
        return None, 0
    used = 0
    B = np.stack([ev(c, Zs) for c in cands])
    Pk, yk = pack(B), pack(ys[None])[0]
    for i in range(len(cands)):
        used += 1
        if used > budget:
            return None, budget
        if np.array_equal(Pk[i], yk):
            return (cands[i],), used
    done = 0
    for P in (8, 32, 128, 512, len(cands)):
        P = min(P, len(cands))
        if P <= done:
            continue
        for i in range(P):
            lo = max(i + 1, done)
            if lo >= P:
                continue
            n = P - lo
            if used + n > budget:
                n = budget - used
                if n <= 0:
                    return None, budget
            X = np.bitwise_xor(Pk[lo:lo + n], Pk[i])
            hit = np.where(np.all(X == yk, axis=1))[0]
            used += n
            if len(hit):
                return (cands[i], cands[lo + hit[0]]), used
            if used >= budget:
                return None, budget
        done = P
    return None, used


class Learner:
    def __init__(self, types=("eq",), library=(), meta=False, verify=True, exclusive=False, Q=160, E=60000,
                 batch=16, rng=None, sampler=None, hypotheses=(), meta_small=False, reserve=0.0):
        self.types, self.library, self.meta, self.verify = list(types), list(library), meta, verify
        self.hypotheses = list(hypotheses)        # whole conclusions, tried as units before any search
        self.meta_small = meta_small              # search a new type beside eq only, not beside everything held
        self.reserve = reserve                    # share of E the search over held types may not use (kept for new types)
        self.sampler = sampler                    # how states are drawn: uniform (interventions) unless given
        self.exclusive, self.Q, self.E, self.batch, self.rng = exclusive, Q, E, batch, rng

    def candidates(self):
        lib = [c for c in self.library]
        if self.exclusive:
            return lib
        seen = set(lib)
        out = list(lib)
        for t in self.types:
            out += [c for c in SPACE[t] if c not in seen]
        return out

    def solve(self, task):
        """Returns (accepted hypothesis or None, queries, evaluations, new types found)."""
        Z = np.zeros((0, K), dtype=np.int8)
        y = np.zeros(0, dtype=bool)
        evals, new_types = 0, []
        self._pending = None
        cands = self.candidates()
        while len(Z) + self.batch <= self.Q:
            Zb = (self.sampler(self.rng, self.batch) if self.sampler else
                  self.rng.integers(0, 3, size=(self.batch, K)).astype(np.int8))
            yb = task.query(Zb)
            if self._pending is not None:
                if np.array_equal(outcome(self._pending, Zb), yb):
                    return self._pending, len(Z) + self.batch, evals, new_types
                self._pending = None
            Z, y = np.vstack([Z, Zb]), np.concatenate([y, yb])
            h = None
            for hh in self.hypotheses:
                evals += 1
                if np.array_equal(outcome(hh, Z), y):
                    h = hh
                    break
            if h is None:
                cap = self.E - evals - (int(self.reserve * self.E) if self.meta else 0)
                h, u = search(cands, Z, y, max(cap, 0) if self.reserve else self.E - evals)
                evals += u
            if h is None and self.meta and evals < self.E:
                for t in TYPES:
                    if t in self.types:
                        continue
                    base = SPACE["eq"] if self.meta_small else cands
                    trial = base + [c for c in SPACE[t] if c not in set(base)]
                    h, u = search(trial, Z, y, self.E - evals)
                    evals += u
                    if h is not None:
                        self.types.append(t)
                        new_types.append(t)
                        cands = cands + [c for c in SPACE[t] if c not in set(cands)]
                        break
            if h is not None:
                if not self.verify:
                    return h, len(Z), evals, new_types
                self._pending = h
            if evals >= self.E:
                break
        return None, len(Z), evals, new_types


def correct(h, task, rng, n=4000):
    if h is None:
        return False
    Z = rng.integers(0, 3, size=(n, K)).astype(np.int8)
    return bool(np.mean(outcome(h, Z) == task.query(Z)) >= 0.995)


def random_task(rng, t, pair=None):
    pair = rng.random() < 0.5 if pair is None else pair
    sp = SPACE[t]
    h = [sp[rng.integers(len(sp))]]
    if pair:
        while True:
            c = sp[rng.integers(len(sp))]
            if c[1] != h[0][1]:
                h.append(c)
                break
    return Task(tuple(h))


def reencode(rng, kind):
    """A change of the underlying representation the recipient sees.
    perm: attributes permuted and values relabelled per attribute (an isomorphism of the same coordinates).
    shear: z = M x over Z_3 with M a product of two or three elementary additions (new coordinates mix old ones)."""
    if kind == "perm":
        p = rng.permutation(K)
        lab = [rng.permutation(3) for _ in range(K)]
        inv = [np.argsort(l) for l in lab]

        def enc(X):
            Z = np.empty_like(X)
            for new, old in enumerate(p):
                Z[:, new] = lab[old][X[:, old]]
            return Z

        def dec(Z):
            X = np.empty_like(Z)
            for new, old in enumerate(p):
                X[:, old] = inv[old][Z[:, new]]
            return X
        return enc, dec, {"perm": p.tolist(), "lab": [l.tolist() for l in lab]}
    M = np.eye(K, dtype=int)
    for _ in range(rng.integers(2, 4)):
        i, j = rng.choice(K, 2, replace=False)
        E_ = np.eye(K, dtype=int)
        E_[i, j] = rng.integers(1, 3)
        M = (E_ @ M) % 3
    Minv = np.round(np.linalg.inv(M) * np.linalg.det(M)).astype(int)
    det = int(round(np.linalg.det(M))) % 3
    Minv = (Minv * pow(det, -1, 3)) % 3                     # adjugate over Z_3
    assert np.all((M @ Minv) % 3 == np.eye(K, dtype=int))

    def enc(X):
        return ((X.astype(int) @ M.T) % 3).astype(np.int8)

    def dec(Z):
        return ((Z.astype(int) @ Minv.T) % 3).astype(np.int8)
    return enc, dec, {"M": M.tolist()}


def map_concept(c, info):
    """Translate a library concept through a permutation-and-relabelling (the mapping a successor may be given)."""
    p, lab = info["perm"], info["lab"]
    pos = {old: new for new, old in enumerate(p)}
    t, ix, vs = c
    if t in ("eq", "and2"):
        return (t, tuple(pos[i] for i in ix), tuple(int(lab[i][v]) for i, v in zip(ix, vs)))
    return None                                              # sums do not survive a value relabelling as sums


def witness(c, h, rng, tries=200):
    """Two states, identical except in what decides concept c, whose outcomes differ: a checkable reason why c
    matters (an open certificate)."""
    for _ in range(tries):
        x = rng.integers(0, 3, size=(1, K)).astype(np.int8)
        for j in c[1]:
            x2 = x.copy()
            for v in range(3):
                x2[0, j] = v
                if ev(c, x)[0] != ev(c, x2)[0] and outcome(h, x)[0] != outcome(h, x2)[0]:
                    return x[0].copy(), x2[0].copy()
    return None
