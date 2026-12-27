"""Learners that choose their own queries (Step 5 mechanism and two baselines).

All three share one solver. They differ only in what they carry from task to
task:

  mode="none"          designed-query baseline: no library, every task from scratch.
  mode="success"       library learning from successes (DreamCoder-style): a
                       feature joins the library once it appears in the final
                       explanation of two solved tasks.
  mode="contradiction" the mechanism: every group found by resolving a
                       contradiction is offered at once, and contradictions
                       across tasks split groups into smaller pieces (a
                       refinement step, as in CEGAR). A feature stays only if
                       it is reused in another task's explanation within
                       `probation` tasks.

A feature is a frozenset of input bits; its value is their parity.
Every label a learner sees, sampled or queried, is counted by the task.
"""
import itertools
import numpy as np


def feat_matrix(B, feats):
    return np.stack([B[:, sorted(f)].sum(1) % 2 for f in feats], 1) if feats else np.zeros((len(B), 0), int)


def explain(B, y, feats, tol, maxk=3, min_cell=3):
    """Smallest set of <= maxk features of which y is (nearly) a function.

    Returns (combo, table, err) or None. combo indexes feats; table maps cell
    code -> majority label (cells never seen get the overall majority).
    """
    m = len(y)
    F = feat_matrix(B, feats)
    best = None
    for k in range(0, maxk + 1):
        combos = list(itertools.combinations(range(len(feats)), k))
        if not combos:
            continue
        C = np.array(combos, dtype=int).reshape(len(combos), k)
        code = np.zeros((m, len(combos)), dtype=np.int64)
        for t in range(k):
            code += F[:, C[:, t]] << t
        cells = 1 << k
        flat = (np.arange(len(combos))[None, :] * cells + code).ravel()
        tot = np.bincount(flat, minlength=len(combos) * cells).reshape(len(combos), cells)
        ones = np.bincount(flat, weights=np.repeat(y, len(combos)).astype(float),
                           minlength=len(combos) * cells).reshape(len(combos), cells)
        err = np.minimum(ones, tot - ones).sum(1) / m
        ok = (tot.min(1) >= min_cell) & (err <= tol)
        if ok.any():
            i = np.flatnonzero(ok)[np.argmin(err[ok])]
            table = (ones[i] * 2 > tot[i]).astype(int)
            return tuple(C[i]), table, float(err[i])
        if best is None or err.min() < best[2]:
            i = int(np.argmin(err))
            best = (tuple(C[i]), None, float(err[i]))
    return None


def predict(B, feats, combo, table):
    F = feat_matrix(B, [feats[c] for c in combo])
    code = (F << np.arange(len(combo))).sum(1) if combo else np.zeros(len(B), int)
    return table[code]


class QueryLearner:
    def __init__(self, world, mode, probation=8, seed=0):
        self.w, self.mode, self.probation = world, mode, probation
        self.rng = np.random.default_rng([seed, {"none": 0, "success": 1, "contradiction": 2}[mode]])
        self.library = {}        # feature -> last task index at which it was used
        self.counts = {}         # success mode: feature -> number of explanations it appeared in
        self.t = 0
        A = world.family == "A"
        self.r = 1 if A else 7                       # repeats per query (majority vote) under noise
        self.tol = 0.0 if A else 0.14
        self.m0 = 96 if A else 256
        self.val = 64 if A else 300

    # ---- labels with majority vote over repeats
    def ask(self, task, X):
        X = np.atleast_2d(X)
        votes = np.stack([task.query(X) for _ in range(self.r)], 0)
        return (votes.sum(0) * 2 > self.r).astype(int)

    def raw(self):
        return [frozenset([i]) for i in range(self.w.n)]

    def offered(self):
        return list(self.library)

    def solve(self, task, cap=100_000, update=True):
        n = self.w.n
        A_ = self.w.family == "A"
        X, y = task.sample(self.m0)
        extra = []                                  # task-local candidate features
        rounds = 0
        while task.labels_used < cap:
            feats = list(dict.fromkeys(self.offered() + extra))   # groups only: no mechanism is a single bit
            res = explain(self.w.bits(X[-4000:]), y[-4000:], feats, self.tol)
            if res is not None:
                combo, table, _ = res
                Xv, yv = task.sample(self.val)
                acc = np.mean(predict(self.w.bits(Xv), feats, combo, table) == yv)
                X, y = np.vstack([X, Xv]), np.concatenate([y, yv])
                if acc >= (1.0 if A_ else 0.85):
                    used = [feats[c] for c in combo]
                    if update:
                        self._update(used, extra)
                    return dict(feats=used, table=table, labels=task.labels_used, rounds=rounds)
                continue
            # ---- no explanation: look for a contradiction and resolve it with queries
            rounds += 1
            G = self._witness_group(task, X, y, feats) if rounds <= 6 else None
            if G is None or len(G) < 2 or rounds > 6:
                k = max(1, min(len(y), cap - task.labels_used))
                Xn, yn = task.sample(k)            # fall back: just gather more data
                X, y = np.vstack([X, Xn]), np.concatenate([y, yn])
                continue
            for f in self._pieces(G, feats):
                if f not in extra:
                    extra.append(f)
        return dict(feats=None, table=None, labels=task.labels_used, rounds=rounds)

    def _best_partial(self, B, y, feats):
        """Features (up to 2) that best predict y now: the witness pairs must agree on them."""
        best, be = (), np.mean(y != (y.mean() > 0.5))
        F = feat_matrix(B, feats)
        for k in (1, 2):
            for c in itertools.combinations(range(len(feats)), k):
                code = (F[:, list(c)] << np.arange(k)).sum(1)
                e = 0
                for v in range(1 << k):
                    s = code == v
                    if s.any():
                        e += min(y[s].sum(), s.sum() - y[s].sum())
                e /= len(y)
                if e < be - 0.02:
                    best, be = c, e
        return [feats[c] for c in best]

    def _witness_group(self, task, X, y, feats):
        w, B = self.w, self.w.bits(X)
        keep = self._best_partial(B, y, feats) if feats else []
        key = feat_matrix(B, keep)
        known = set().union(*keep) if keep else set()
        order = self.rng.permutation(len(y))
        tries = 0
        for a in order:
            same = np.flatnonzero((key == key[a]).all(1) & (y != y[a]))
            if len(same) == 0:
                continue
            b = self.rng.choice(same)
            tries += 1
            if tries > 8:
                return None
            ya, yb = self.ask(task, np.vstack([X[a], X[b]]))
            if ya == yb:
                continue                              # was label noise
            D = [i for i in self.rng.permutation(w.n) if B[a, i] != B[b, i]]
            lo, hi = 0, len(D)                        # label(hybrid lo)=ya, label(hybrid hi)=yb
            while hi - lo > 1:
                mid = (lo + hi) // 2
                ym = self.ask(task, w.flip(X[a], D[:mid]))[0]
                if ym == ya:
                    lo = mid
                else:
                    hi = mid
            i = D[lo]
            if i in known:
                continue
            u = w.flip(X[a], D[:lo])
            grp = self._group_at(task, u, ya, i)
            for _ in range(2):                        # confirm at two more bases where bit i matters
                v = self._base_where(task, i)
                if v is None:
                    break
                grp &= self._group_at(task, v[0], v[1], i)
            return frozenset({i} | grp)
        return None

    def _group_at(self, task, u, yu, i):
        w = self.w
        C = [j for j in range(w.n) if j != i]
        yj = self.ask(task, np.vstack([w.flip(u, [j]) for j in C]))
        cand = [j for j, v in zip(C, yj) if v != yu]
        if not cand:
            return set()
        yij = self.ask(task, np.vstack([w.flip(u, [i, j]) for j in cand]))
        return {j for j, v in zip(cand, yij) if v == yu}

    def _base_where(self, task, i, tries=6):
        w = self.w
        for _ in range(tries):
            x = w.draw(self.rng, 1)[0]
            yx, yf = self.ask(task, np.vstack([x, w.flip(x, [i])]))
            if yx != yf:
                return x, yx
        return None

    def _pieces(self, G, feats):
        out = [G]
        if self.mode == "contradiction":            # refinement: split against what is already known
            for f in list(self.library):
                for p in (f & G, f - G, G - f):
                    if len(p) >= 2 and p != f and p != G:
                        out.append(frozenset(p))
        return out

    def _update(self, used, extra):
        self.t += 1
        if self.mode == "none":
            return
        if self.mode == "success":
            for f in used:
                if len(f) > 1:
                    self.counts[f] = self.counts.get(f, 0) + 1
                    if self.counts[f] >= 2:
                        self.library[f] = self.t
            return
        # contradiction mode: offer everything found; keep what is reused
        for f in used:
            if len(f) > 1:
                self.library[f] = self.t
        for f in extra:
            if len(f) > 1 and f not in self.library:
                self.library[f] = self.t - self.probation // 2   # shorter probation if never used
        for f in [f for f, last in self.library.items() if self.t - last > self.probation]:
            del self.library[f]


def evaluate(world, task, sol, m=2000, seed=123):
    if sol["feats"] is None:
        return 0.0
    X = world.draw(np.random.default_rng(seed), m)
    feats = sol["feats"]
    return float(np.mean(predict(world.bits(X), feats, tuple(range(len(feats))), sol["table"]) == task.true_label(X)))
