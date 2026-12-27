"""Learners that only see random labelled samples (Step 6 baselines).

  finetune   one ReLU network carried across tasks, fresh output head per task
  cbp        finetune + continual backpropagation (Dohare et al. 2024): replace a
             small fraction of mature, low-utility hidden units each step
  snp        finetune + shrink-and-perturb at each task switch (Ash & Adams 2020)
  anil       body trained on the whole curriculum at once (one head per task),
             then frozen; a new task trains only its head (Raghu et al. 2020)
  randfeat   a fixed library of random 2- and 3-bit parities, same budget of
             features as hidden units; a new task trains a linear head on them
  reptile    first-order meta-learning (Nichol et al. 2018): an initialization of the
             whole network (body and head) moved toward weights adapted on each
             curriculum task; a new task fine-tunes everything from it
             (10 inner Adam steps of 64 labels, outer step 0.1: my pick)

Settings marked "my pick" are not taken from the papers.
"""
import numpy as np

H, BS, LR = 256, 64, 1e-3          # my pick


class Adam:
    def __init__(self, params, lr=LR):
        self.p, self.lr, self.t = params, lr, 0
        self.m = [np.zeros_like(x) for x in params]
        self.v = [np.zeros_like(x) for x in params]

    def step(self, grads):
        self.t += 1
        for i, g in enumerate(grads):
            self.m[i] = 0.9 * self.m[i] + 0.1 * g
            self.v[i] = 0.999 * self.v[i] + 0.001 * g * g
            self.p[i] -= self.lr * (self.m[i] / (1 - 0.9 ** self.t)) / (np.sqrt(self.v[i] / (1 - 0.999 ** self.t)) + 1e-8)


def inputs(world, X):
    return np.asarray(X, dtype=np.float32)


class Net:
    def __init__(self, n, rng, kind):
        self.rng, self.kind = rng, kind
        self.W1 = (rng.standard_normal((n, H)) / np.sqrt(n)).astype(np.float32)
        self.b1 = np.zeros(H, np.float32)
        self.util = np.zeros(H, np.float32)
        self.age = np.zeros(H, np.int64)

    def new_head(self):
        self.W2 = (self.rng.standard_normal(H) / np.sqrt(H)).astype(np.float32)
        self.b2 = np.zeros(1, np.float32)

    def task_switch(self):
        if self.kind == "snp":                     # shrink 0.5, noise sd 0.01: my pick
            self.W1 = (0.5 * self.W1 + 0.01 * self.rng.standard_normal(self.W1.shape)).astype(np.float32)
            self.b1 *= 0.5
        self.new_head()

    def features(self, Z):
        return np.maximum(Z @ self.W1 + self.b1, 0)

    def train_steps(self, Z, y, opt, body=True):
        h = self.features(Z)
        p = 1 / (1 + np.exp(-(h @ self.W2 + self.b2[0])))
        g = (p - y) / len(y)
        grads_head = [h.T @ g, np.array([g.sum()], np.float32)]
        if not body:
            opt.step(grads_head)
            return
        gh = np.outer(g, self.W2) * (h > 0)
        opt.step([Z.T @ gh, gh.sum(0)] + grads_head)
        if self.kind == "cbp":                     # rate 1e-4, maturity 100, decay 0.99 (Dohare-style values)
            self.age += 1
            self.util = 0.99 * self.util + 0.01 * (np.abs(h).mean(0) * np.abs(self.W2))
            mature = np.flatnonzero(self.age > 100)
            self._acc = getattr(self, "_acc", 0.0) + 1e-4 * len(mature)
            while self._acc >= 1 and len(mature):
                self._acc -= 1
                j = mature[np.argmin(self.util[mature])]
                self.W1[:, j] = self.rng.standard_normal(self.W1.shape[0]) / np.sqrt(self.W1.shape[0])
                self.b1[j] = 0
                self.W2[j] = 0
                self.util[j] = 0
                self.age[j] = 0
                for st in (opt.m, opt.v):
                    st[0][:, j] = 0; st[1][j] = 0; st[2][j] = 0
                mature = mature[mature != j]

    def accuracy(self, Z, y):
        return float(np.mean(((self.features(Z) @ self.W2 + self.b2[0]) > 0) == (y > 0.5)))


def rand_parity_body(world, rng):
    """Random-feature library as a fixed body: H random 2- or 3-bit parities, as +-1."""
    sups = [rng.choice(world.n, 2 + (rng.random() < 0.5), replace=False) for _ in range(H)]

    def feats(Z):
        S = (Z < 0).astype(np.int8)
        return np.stack([1.0 - 2.0 * (S[:, s].sum(1) % 2) for s in sups], 1).astype(np.float32)
    return feats


def train_task(net, task, world, budget, opt, body=True, eval_set=None, check=1000):
    """Online training on fresh samples; returns labels used when held-out accuracy first reaches 0.9."""
    seen = 0
    while seen < budget:
        X, y = task.sample(BS)
        seen += BS
        net.train_steps(inputs(world, X), y.astype(np.float32), opt, body=body)
        if eval_set is not None and seen % check < BS:
            if net.accuracy(*eval_set) >= 0.9:
                return task.labels_used
    return None


class Passive:
    def __init__(self, world, kind, seed=0, train_budget=20_000):
        self.w, self.kind, self.budget = world, kind, train_budget
        self.rng = np.random.default_rng([seed, 11, ["finetune", "cbp", "snp", "anil", "randfeat", "reptile"].index(kind)])
        self.net = Net(world.n, self.rng, kind)

    def curriculum(self, stream=1):
        w = self.w
        if self.kind == "randfeat":
            self.body = rand_parity_body(w, self.rng)
            return
        if self.kind == "reptile":
            tasks = [w.task(s, stream) for s in w.train_specs]
            self.net.new_head()
            theta = [self.net.W1, self.net.b1, self.net.W2, self.net.b2]
            inner, eps = 10, 0.1
            iters = self.budget * len(tasks) // (BS * inner)
            for it in range(iters):
                t = tasks[it % len(tasks)]
                fast = [p.copy() for p in theta]
                self.net.W1, self.net.b1, self.net.W2, self.net.b2 = fast
                opt = Adam(fast)
                for _ in range(inner):
                    X, y = t.sample(BS)
                    self.net.train_steps(inputs(w, X), y.astype(np.float32), opt)
                for p, q in zip(theta, fast):
                    p += eps * (q - p)
            self.net.W1, self.net.b1, self.net.W2, self.net.b2 = theta
            self.meta_head = (self.net.W2.copy(), self.net.b2.copy())
            return
        if self.kind == "anil":                       # joint multi-task training, interleaved batches
            tasks = [w.task(s, stream) for s in w.train_specs]
            heads = [((self.rng.standard_normal(H) / np.sqrt(H)).astype(np.float32), np.zeros(1, np.float32)) for _ in tasks]
            opt_b = Adam([self.net.W1, self.net.b1])
            opts_h = [Adam(list(h)) for h in heads]
            steps = self.budget * len(tasks) // BS
            for s in range(steps):
                k = s % len(tasks)
                X, y = tasks[k].sample(BS)
                Z = inputs(w, X)
                self.net.W2, self.net.b2 = heads[k]
                h = self.net.features(Z)
                p = 1 / (1 + np.exp(-(h @ self.net.W2 + self.net.b2[0])))
                g = (p - y) / BS
                gh = np.outer(g, self.net.W2) * (h > 0)
                opt_b.step([Z.T @ gh, gh.sum(0)])
                opts_h[k].step([h.T @ g, np.array([g.sum()], np.float32)])
            return
        for spec in w.train_specs:
            t = w.task(spec, stream)
            self.net.task_switch()
            opt = Adam([self.net.W1, self.net.b1, self.net.W2, self.net.b2])
            train_task(self.net, t, w, self.budget, opt)

    def test(self, spec, cap=100_000, stream=2):
        import copy
        w = self.w
        t = w.task(spec, stream)
        Xe = w.draw(np.random.default_rng(123), 2000)
        ye = t.true_label(Xe).astype(np.float32)
        if self.kind == "randfeat":
            body = self.body
            Wh, bh = np.zeros(H, np.float32), np.zeros(1, np.float32)
            opt = Adam([Wh, bh], lr=1e-2)
            Fe = body(inputs(w, Xe))
            while t.labels_used < cap:
                X, y = t.sample(BS)
                F = body(inputs(w, X))
                p = 1 / (1 + np.exp(-(F @ Wh + bh[0])))
                g = (p - y) / BS
                opt.step([F.T @ g, np.array([g.sum()], np.float32)])
                if t.labels_used % 1000 < BS and np.mean(((Fe @ Wh + bh[0]) > 0) == (ye > 0.5)) >= 0.9:
                    return t.labels_used
            return None
        net = copy.deepcopy(self.net)
        net.rng = np.random.default_rng([self.w.seed, 99])
        if self.kind == "reptile":
            net.W2, net.b2 = self.meta_head[0].copy(), self.meta_head[1].copy()   # keep the meta-learned head
        else:
            net.task_switch()
        body = self.kind != "anil"
        params = [net.W1, net.b1, net.W2, net.b2] if body else [net.W2, net.b2]
        return train_task(net, t, w, cap, Adam(params, lr=LR if body else 1e-2), body=body, eval_set=(inputs(w, Xe), ye))
