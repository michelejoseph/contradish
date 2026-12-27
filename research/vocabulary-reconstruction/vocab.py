"""Vocabulary-reconstruction falsification pilot (see PILOT_PLAN.md).

Usage: python3 vocab.py OUTDIR [seeds...]
"""
import csv, itertools, os, sys, time
import numpy as np

N, CAP = 12, 20_000
MECH = {"mod3": lambda X: X.sum(1) % 3, "max": lambda X: X.max(1), "eq": lambda X: (X[:, 0] == X[:, 1]).astype(int),
        "cnt2": lambda X: ((X == 2).sum(1) >= 2).astype(int), "count": lambda X: (X == 2).sum(1)}
DOM = {"mod3": 3, "max": 3, "eq": 2, "cnt2": 2, "count": 9}


class Task:
    def __init__(self, world, mechs, table, rng):
        self.w, self.mechs, self.table, self.rng = world, mechs, table, rng
        self.labels_used = 0

    def truth(self, X):
        vals = [MECH[self.w.types[m]](X[:, list(self.w.groups[m])]) for m in self.mechs]
        if len(vals) == 1:
            return self.table[vals[0]]
        return self.table[vals[0], vals[1]]

    def sample(self, m):
        X = self.rng.integers(0, 3, (m, N)); self.labels_used += m
        return X, self.truth(X)

    def query(self, X):
        X = np.atleast_2d(X); self.labels_used += len(X)
        return self.truth(X)


def balanced_table(rng, shape):
    while True:
        t = rng.integers(0, 2, shape)
        if not (0.3 <= t.mean() <= 0.7):
            continue
        if t.ndim == 2 and (len({tuple(r) for r in t}) < 2 or len({tuple(c) for c in t.T}) < 2):
            continue
        if t.ndim == 1 and np.sum(t[1:] != t[:-1]) < 2:
            continue
        return t


class World:
    def __init__(self, arm, seed):
        self.arm, self.seed = arm, seed
        rng = np.random.default_rng([seed, 0 if arm == "L" else 1])
        p = rng.permutation(N)
        if arm == "L":
            self.groups = [tuple(p[0:2]), tuple(p[2:4]), tuple(p[4:6]), tuple(p[6:9])]
            self.types = ["mod3", "max", "eq", "cnt2"]
            pairs_seen = [(0, 1), (0, 2), (1, 2)]
            mk = lambda pr: (pr, balanced_table(rng, (DOM[self.types[pr[0]]], DOM[self.types[pr[1]]])))
            self.train = [mk(pairs_seen[k % 3]) for k in range(10)]
            self.R = [mk(pairs_seen[k % 3]) for k in range(5)]
            self.H = [mk((3, [0, 1, 2][k % 3])) for k in range(5)]
        else:
            self.groups = [tuple(p[0:8])]
            self.types = ["count"]
            mk = lambda: ((0,), balanced_table(rng, (9,)))
            self.train = [mk() for _ in range(5)]
            self.R = []
            self.H = [mk() for _ in range(5)]

    def task(self, spec, stream):
        mechs, table = spec
        return Task(self, mechs, table, np.random.default_rng([self.seed, stream, int(table.sum() * 7919 + table.size)]))


def accuracy(task, pred, seed=5):
    X = np.random.default_rng(seed).integers(0, 3, (2000, N))
    return float(np.mean(pred(X) == task.truth(X)))


# ---------------------------------------------------------------- passive learners
def doubling(task, fit, start=64, val=300):
    m = start
    X, y = task.sample(m)
    while task.labels_used < CAP:
        h = fit(X, y)
        if h is not None:
            Xv, yv = task.sample(val)
            if np.mean(h(Xv) == yv) >= 0.95:
                return h
            X, y = np.vstack([X, Xv]), np.concatenate([y, yv])
        k = min(len(y), CAP - task.labels_used)
        if k <= 0:
            break
        Xn, yn = task.sample(k)
        X, y = np.vstack([X, Xn]), np.concatenate([y, yn])
    return None


LITS = [(i, c, e) for i in range(N) for c in range(3) for e in (True, False)]
TERMS = [(a,) for a in range(len(LITS))] + list(itertools.combinations(range(len(LITS)), 2))


def _litmat(X):
    return np.stack([(X[:, i] == c) if e else (X[:, i] != c) for i, c, e in LITS], 1)


def _termmat(L):
    A = np.array([t[0] for t in TERMS]); B = np.array([t[-1] for t in TERMS])
    return L[:, A] & L[:, B]


def fit_dnf(X, y, max_terms=12):
    """SYN0: greedy DNF over literals x_i == c / x_i != c (terms of 1 or 2 literals); both polarities."""
    T = _termmat(_litmat(X))
    best = None
    for pos in (1, 0):
        P, Ng = (y == pos), (y != pos)
        valid = ~(T & Ng[:, None]).any(0)
        cover = np.zeros(len(y), bool)
        chosen = []
        for _ in range(max_terms):
            unc = P & ~cover
            if not unc.any():
                break
            gains = (T[:, valid] & unc[:, None]).sum(0)
            if gains.max() == 0:
                break
            j = np.flatnonzero(valid)[np.argmax(gains)]
            chosen.append(j)
            cover |= T[:, j]
        if not (P & ~cover).any():
            if best is None or len(chosen) < best[0]:
                best = (len(chosen), chosen, pos)
    if best is None:
        return None
    _, chosen, pos = best
    def h(Z, chosen=chosen, pos=pos):
        TZ = _termmat(_litmat(Z))[:, chosen]
        return np.where(TZ.any(1), pos, 1 - pos)
    return h


def is_function(code, y, min_cell=2):
    u, cnt = np.unique(code, return_counts=True)
    if cnt.min() < min_cell:
        return False
    return len(np.unique(code * 2 + y)) == len(u)


def table_fit(F, y, min_cell=2):
    """Is y a function of the columns of F? Return lookup or None."""
    F = np.asarray(F)
    code = (F * (10 ** np.arange(F.shape[1]))).sum(1)
    if not is_function(code, y, min_cell):
        return None
    d = {}
    for row, v in zip(map(tuple, F), y):
        d[row] = int(v)
    return d, int(np.mean(y) > 0.5)


def fit_mb(X, y, kmax=6):
    """MB: smallest input subset S with y a function of X[:, S]."""
    for k in range(1, kmax + 1):
        mult = 3 ** np.arange(k)
        for S in itertools.combinations(range(N), k):
            code = X[:, S] @ mult
            if len(np.unique(code)) < 0.9 * min(3 ** k, len(y)):
                continue
            if is_function(code, y, min_cell=1):
                lut = np.full(3 ** k, int(np.mean(y) > 0.5)); lut[code] = y
                return lambda Z, S=S, lut=lut, mult=mult: lut[Z[:, S] @ mult]
    return None


def feature_bank():
    bank = []
    for i, j in itertools.combinations(range(N), 2):
        for t in ("mod3", "max", "eq"):
            bank.append((t, (i, j)))
    for g in itertools.combinations(range(N), 3):
        bank.append(("cnt2", g))
    return bank


BANK = feature_bank()


def featval(f, X):
    return MECH[f[0]](X[:, list(f[1])])


class SynPlus:
    """Program synthesis given the true primitive types, with a library across tasks."""
    def __init__(self):
        self.library = []

    def solve(self, task):
        def fit(X, y):
            order = self.library + [f for f in BANK if f not in self.library]
            V = {f: featval(f, X) for f in order}
            for f in order:
                r = table_fit(V[f][:, None], y)
                if r:
                    return self._h([f], r)
            lib = self.library
            cands = [(a, b) for a, b in itertools.combinations(lib, 2)] + [(a, b) for a in lib for b in order if b not in lib]
            for a, b in cands:
                r = table_fit(np.stack([V[a], V[b]], 1), y)
                if r:
                    return self._h([a, b], r)
            if 128 <= len(y) <= 4096:          # full pair search is skipped on larger samples (compute cap)
                for a, b in itertools.combinations(order, 2):
                    if len(set(a[1]) & set(b[1])):
                        continue
                    r = table_fit(np.stack([V[a], V[b]], 1), y)
                    if r:
                        return self._h([a, b], r)
            return None
        h = doubling(task, fit, start=128)
        return h

    def _h(self, feats, r):
        lut, maj = r
        def h(Z):
            F = np.stack([featval(f, Z) for f in feats], 1)
            return np.array([lut.get(tuple(z), maj) for z in F])
        h.feats = feats
        return h

    def update(self, h):
        for f in getattr(h, "feats", []):
            if f not in self.library:
                self.library.append(f)


# ---------------------------------------------------------------- query learners
def relevant(task, rng, contexts=12):
    R = []
    for i in range(N):
        X = rng.integers(0, 3, (contexts, N))
        alts = []
        for d in (1, 2):
            Y = X.copy(); Y[:, i] = (Y[:, i] + d) % 3; alts.append(Y)
        y0, y1, y2 = task.query(X), task.query(alts[0]), task.query(alts[1])
        if (y0 != y1).any() or (y0 != y2).any():
            R.append(i)
    return R


def lut_hyp(var_fns, lut, maj):
    def h(Z):
        F = np.stack([fn(Z) for fn in var_fns], 1)
        return np.array([lut.get(tuple(z), maj) for z in F])
    return h


def tabulate(task, rng, var_fns, reps, cap):
    """Query one representative input per combination of variable values (reps: per-variable list of
    (value, partial assignment)); returns a hypothesis."""
    combos = list(itertools.product(*reps))
    if len(combos) * 3 + task.labels_used > cap:
        return None
    lut = {}
    for combo in combos:
        X = rng.integers(0, 3, (3, N))
        for val, assign in combo:
            for idx, v in assign.items():
                X[:, idx] = v
        y = task.query(X)
        key = tuple(val for val, _ in combo)
        lut[key] = int(round(y.mean()))
    maj = int(np.mean(list(lut.values())) > 0.5) if lut else 0
    return lut_hyp(var_fns, lut, maj)


def act_learner(task, rng):
    R = relevant(task, rng)
    if not R or 3 ** len(R) * 3 > CAP:
        return None
    var_fns = [lambda Z, i=i: Z[:, i] for i in R]
    reps = [[(v, {i: v}) for v in range(3)] for i in R]
    return tabulate(task, rng, var_fns, reps, CAP)


def block_classes(task, rng, B, R, contexts=12):
    """Equivalence classes of configurations of block B by their effect on the label (Curtis column multiplicity)."""
    others = [i for i in R if i not in B]
    ctx = rng.integers(0, 3, (contexts, N))
    sigs = {}
    for cfg in itertools.product(range(3), repeat=len(B)):
        X = ctx.copy()
        X[:, list(B)] = cfg
        sigs[cfg] = tuple(task.query(X))
    classes = {}
    cmap = {}
    for cfg, s in sigs.items():
        cmap[cfg] = classes.setdefault(s, len(classes))
    return cmap, len(classes)


def class_var(B, cmap):
    keys = np.array(list(cmap.keys())); vals = np.array(list(cmap.values()))
    mult = 3 ** np.arange(len(B))[::-1]
    lut = np.zeros(3 ** len(B), int)
    lut[(keys * mult).sum(1)] = vals
    return lambda Z: lut[(Z[:, list(B)] * mult).sum(1)]


def reps_for(B, cmap):
    out = {}
    for cfg, c in cmap.items():
        out.setdefault(c, dict(zip(B, cfg)))
    return [(c, a) for c, a in sorted(out.items())]


def decompose(task, rng, R, library=None):
    """Greedy disjoint pair blocks with low column multiplicity; uncovered inputs stay raw."""
    library = library or []
    blocks, used = [], set()
    for B, cmap in library:                                  # reuse invented variables whose block lies in R
        if set(B) <= set(R) and not (set(B) & used):
            blocks.append((B, cmap)); used |= set(B)
    rest = [i for i in R if i not in used]
    scored = []
    for B in itertools.combinations(rest, 2):
        cmap, mu = block_classes(task, rng, B, R)
        scored.append((mu, B, cmap))
    for mu, B, cmap in sorted(scored, key=lambda t: t[0]):
        if mu < 9 and not (set(B) & used):
            blocks.append((B, cmap)); used |= set(B)
    singles = [i for i in R if i not in used]
    var_fns = [class_var(B, cmap) for B, cmap in blocks] + [lambda Z, i=i: Z[:, i] for i in singles]
    reps = [reps_for(B, cmap) for B, cmap in blocks] + [[(v, {i: v}) for v in range(3)] for i in singles]
    h = tabulate(task, rng, var_fns, reps, CAP)
    return h, blocks


def symmetric(task, rng, R, pairs=10, contexts=4):
    if len(R) < 3:
        return False
    for _ in range(pairs):
        i, j = rng.choice(R, 2, replace=False)
        X = rng.integers(0, 3, (contexts, N))
        Y = X.copy(); Y[:, [i, j]] = X[:, [j, i]]
        if (task.query(X) != task.query(Y)).any():
            return False
    return True


def orbit_learner(task, rng, R):
    """Invent the orbit variable (counts of each value over R) and tabulate one or two representatives per orbit."""
    k = len(R)
    orbits = [(a, b, k - a - b) for a in range(k + 1) for b in range(k + 1 - a)]
    lut = {}
    for o in orbits:
        vals = [0] * o[0] + [1] * o[1] + [2] * o[2]
        X = rng.integers(0, 3, (3, N))
        for r in range(3):
            perm = rng.permutation(vals)
            X[r, R] = perm
        lut[o] = int(round(task.query(X).mean()))
    maj = int(np.mean(list(lut.values())) > 0.5)
    Rl = list(R)
    def h(Z):
        S = Z[:, Rl]
        keys = zip((S == 0).sum(1), (S == 1).sum(1), (S == 2).sum(1))
        return np.array([lut.get(o, maj) for o in keys])
    return h


class Cand:
    """DEC + SYM + a library of invented variables, reused across tasks."""
    def __init__(self, use_library=True, use_sym=True):
        self.library, self.sym_sets = [], []
        self.use_library, self.use_sym = use_library, use_sym

    def solve(self, task, rng):
        R = relevant(task, rng)
        if not R:
            return None
        if self.use_sym:
            known = [S for S in self.sym_sets if set(S) == set(R)]
            if known or symmetric(task, rng, R):
                h = orbit_learner(task, rng, R)
                h.sym = R
                return h
        h, blocks = decompose(task, rng, R, self.library if self.use_library else None)
        if h is not None:
            h.blocks = blocks
        return h

    def update(self, h):
        if not self.use_library or h is None:
            return
        if getattr(h, "sym", None) is not None:
            self.sym_sets.append(h.sym)
        for B, cmap in getattr(h, "blocks", []):
            if all(set(B) != set(b) for b, _ in self.library):
                self.library.append((B, cmap))


def run(arm, seed):
    w = World(arm, seed)
    rows = []
    rng = lambda tag: np.random.default_rng([seed, tag])
    learners = {
        "SYN0": ("passive", lambda: None),
        "SYN+": ("synplus", SynPlus),
        "MB": ("passive_mb", lambda: None),
        "ACT": ("act", lambda: None),
        "DEC": ("cand", lambda: Cand(use_library=False, use_sym=False)),
        "DEC+lib": ("cand", lambda: Cand(use_library=True, use_sym=False)),
        "CAND": ("cand", lambda: Cand(use_library=True, use_sym=True)),
    }
    for name, (kind, make) in learners.items():
        obj = make()
        r = rng(list(learners).index(name) + 11)
        def solve(t):
            if kind == "passive":
                return doubling(t, fit_dnf)
            if kind == "passive_mb":
                return doubling(t, fit_mb)
            if kind == "act":
                return act_learner(t, r)
            if kind == "synplus":
                return obj.solve(t)
            return obj.solve(t, r)
        if kind in ("synplus", "cand"):
            for spec in w.train:
                t = w.task(spec, 1)
                h = solve(t)
                if h is not None and accuracy(t, h) >= 0.9:
                    obj.update(h)
        for setname, specs in (("R", w.R), ("H", w.H)):
            for k, spec in enumerate(specs):
                t = w.task(spec, 2)
                t0 = time.time()
                h = solve(t)
                acc = accuracy(t, h) if h is not None else 0.0
                rows.append(dict(arm=arm, seed=seed, set=setname, task=k, learner=name, labels=t.labels_used if acc >= 0.9 else CAP,
                                 solved=int(acc >= 0.9), accuracy=round(acc, 4), seconds=round(time.time() - t0, 2)))
    return rows


if __name__ == "__main__":
    out = sys.argv[1]
    seeds = [int(s) for s in sys.argv[2:]] or list(range(10))
    os.makedirs(out, exist_ok=True)
    rows, t0 = [], time.time()
    for arm in ("L", "G"):
        for seed in seeds:
            rows += run(arm, seed)
            print(arm, seed, f"{time.time() - t0:.0f}s", flush=True)
    with open(os.path.join(out, "pilot.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
