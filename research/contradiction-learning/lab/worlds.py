"""Task worlds with held-out mechanisms (Step 4).

Two families share one interface so every learner runs unchanged on both.

A mechanism is a hidden binary variable h_j = parity of the sign bits of the
inputs in a support set S_j. A task's label is a Boolean function g of two or
three mechanisms. Tasks in the training curriculum use only the "seen"
mechanisms; test set R recombines seen mechanisms in new ways; test set H uses
at least one mechanism that never appears in training.

Family A: Boolean inputs, disjoint supports of size 3, noiseless labels.
Family B: continuous inputs in [-1, 1], disjoint supports of size 2,
          10% label noise on every sample and every query.
A learner works on bits b = (x < 0) for both: flipping bit i is negating x_i.
"""
import zlib
import numpy as np

G2 = {  # Boolean functions of 2 arguments that depend on both
    "and": lambda a, b: a & b, "or": lambda a, b: a | b, "xor": lambda a, b: a ^ b,
    "andnot": lambda a, b: a & (1 - b), "nand": lambda a, b: 1 - (a & b),
}
G3 = {
    "maj": lambda a, b, c: ((a + b + c) >= 2).astype(int),
    "xor3": lambda a, b, c: a ^ b ^ c,
    "mux": lambda a, b, c: np.where(a == 1, b, c),
    "and_or": lambda a, b, c: a & (b | c),
}


class Task:
    def __init__(self, world, mechs, gname, rng):
        self.world, self.mechs, self.gname = world, tuple(mechs), gname
        self.g = (G2 if len(mechs) == 2 else G3)[gname]
        self._rng = rng
        self.labels_used = 0

    def hidden(self, B):
        return np.stack([B[:, list(self.world.supports[j])].sum(1) % 2 for j in self.mechs], 1)

    def true_label(self, X):
        H = self.hidden(self.world.bits(X))
        return self.g(*[H[:, k] for k in range(H.shape[1])]).astype(int)

    def _noisy(self, y):
        if self.world.noise == 0:
            return y
        flip = self._rng.random(len(y)) < self.world.noise
        return np.where(flip, 1 - y, y)

    def sample(self, m):
        X = self.world.draw(self._rng, m)
        self.labels_used += m
        return X, self._noisy(self.true_label(X))

    def query(self, X):
        X = np.atleast_2d(X)
        self.labels_used += len(X)
        return self._noisy(self.true_label(X))


class World:
    def __init__(self, family, seed, n=40, m=10, n_seen=7, n_train=24, n_test=10, xor_frac=None):
        """xor_frac: if set, training tasks use xor/xor3 with this probability (the 'entangled' condition)."""
        self.family, self.seed, self.n, self.m = family, seed, n, m
        rng = np.random.default_rng([seed, 0 if family == "A" else 1] + ([] if xor_frac is None else [int(round(xor_frac * 100))]))
        perm = rng.permutation(n)
        if family == "A":
            self.noise, size = 0.0, 3
            self.supports = [tuple(sorted(perm[3 * j: 3 * j + 3])) for j in range(m)]
        else:
            self.noise, size = 0.10, 2
            self.supports = [tuple(sorted(perm[2 * j: 2 * j + 2])) for j in range(m)]
        self.seen = list(range(n_seen))
        self.held = list(range(n_seen, m))
        used = set()

        def make(pool_fn, k, xf=None):
            out = []
            while len(out) < k:
                r = 2 if rng.random() < 0.6 else 3
                mechs = tuple(sorted(pool_fn(r)))
                if len(set(mechs)) < r:
                    continue
                gname = rng.choice(sorted((G2 if r == 2 else G3)))
                if xf is not None:
                    gname = ("xor" if r == 2 else "xor3") if rng.random() < xf else gname
                key = (mechs, gname)
                if key in used:
                    continue
                used.add(key)
                out.append((mechs, gname))
            return out

        seen_only = lambda r: rng.choice(self.seen, r, replace=False)

        def with_held(r):
            h = rng.choice(self.held, 1 + (rng.random() < 0.3 and r == 3), replace=False)
            rest = rng.choice(self.seen, r - len(h), replace=False)
            return list(h) + list(rest)

        self.train_specs = make(seen_only, n_train, xor_frac)
        self.R_specs = make(seen_only, n_test)
        self.H_specs = make(with_held, n_test)
        self._task_rng = np.random.default_rng([seed, 7, 0 if family == "A" else 1])

    def draw(self, rng, m):
        if self.family == "A":
            return 1 - 2 * rng.integers(0, 2, (m, self.n))        # +-1 inputs
        return rng.uniform(-1, 1, (m, self.n))

    @staticmethod
    def bits(X):
        return (np.asarray(X) < 0).astype(int)

    def flip(self, X, idx):
        """Return a copy of X with bit(s) idx flipped (sign negated)."""
        Y = np.array(X, dtype=float, copy=True)
        Y[..., idx] *= -1
        return Y

    def task(self, spec, stream):
        """A fresh task object; `stream` separates the random streams of different learners."""
        mechs, gname = spec
        rng = np.random.default_rng([self.seed, zlib.crc32(repr((tuple(int(j) for j in mechs), str(gname))).encode()), stream])
        return Task(self, mechs, gname, rng)
