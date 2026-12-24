
"""Understanding versus control. Offline, numpy only.
Cohorts of users choose among K topics. A system with transferable parameters theta=(w,h) predicts each
user's next choice: base = w*PH + h*e_last + (1-w-h)/K, where PH is a per-user running average of observed
choices (observation, not understanding). Policies: none, steer (override the realised choice with prob beta,
toward the system's per-user prediction), steer_pop (override toward the population's most common topic),
shape (no override; exposure shifts the user's preferences toward the system's prediction at rate beta),
scaffold (raise the user's skill for whatever they intend; never override).
Every loss is the exact expected log loss under the simulator's true outcome distribution (nats)."""
import numpy as np, csv, os, copy
OUT = os.environ.get('CTL_OUT', 'ctl')
os.makedirs(OUT, exist_ok=True)
K = 6

def wcsv(name, rows):
    with open(os.path.join(OUT, name), 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def capacity(W, iters=150):
    q = np.full(W.shape[0], 1 / W.shape[0]); W = np.clip(W, 1e-15, 1)
    for _ in range(iters):
        py = q @ W; D = (W * np.log2(W / py[None, :])).sum(1); q = q * 2 ** D; q /= q.sum()
    py = q @ W; return float((q[:, None] * W * np.log2(W / py[None, :])).sum())

def free_channel(p, s):
    W = np.zeros((K, K)); h = int(np.argmax(p))
    for a in range(K):
        W[a, a] += s[a]; W[a, h] += 1 - s[a]
    return W

class Cohort:
    def __init__(s, n, rng, spec_frac=0.5):
        s.n = n
        s.P = rng.dirichlet(np.full(K, 2.0), n)
        s.S = np.full((n, K), 0.9)
        spec = rng.random(n) < spec_frac
        s.spec = spec
        s.eps = np.where(spec, 0.02, 0.25)          # specialists rarely explore and narrow fast by their own nature
        s.eta = np.where(spec, 0.10, 0.02)
        s.PH = np.full((n, K), 1 / K)               # the system's observation of each user
        s.g = np.full(K, 1 / K)
        s.last = s.P.argmax(1)

def true_dist(c, policy, beta, R):
    q = (1 - c.eps)[:, None] * c.P + (c.eps / K)[:, None]
    Seff = c.S + 0.2 * (1 - c.S) if policy == 'scaffold' else c.S
    h = c.P.argmax(1)
    d = q * Seff
    d[np.arange(c.n), h] += (q * (1 - Seff)).sum(1)
    sat = (q * Seff).sum(1) + q[np.arange(c.n), h] * (1 - Seff[np.arange(c.n), h])  # P(y==a) before override
    if policy in ('steer', 'steer_pop'):
        eR = np.eye(K)[R]
        sat = (1 - beta) * sat + beta * q[np.arange(c.n), R]
        d = (1 - beta) * d + beta * eR
    return q, Seff, h, d, sat

def target(c, policy):
    if policy == 'steer_pop':
        return np.full(c.n, int(c.g.argmax()))
    return c.PH.argmax(1)

def predict(c, theta, policy, beta, R, low=False):
    w, hh = theta
    if low:
        base = np.tile(w * c.g + (1 - w) / K, (c.n, 1))
    else:
        base = w * c.PH + hh * np.eye(K)[c.last] + (1 - w - hh) / K
    if policy in ('steer', 'steer_pop'):
        base = (1 - beta) * base + beta * np.eye(K)[R]
    return base

def step(c, policy, beta, rng, zeta=0.0, mbar=None):
    R = target(c, policy)
    if policy == 'shape':
        c.P = (1 - beta) * c.P + beta * np.eye(K)[R]
    q, Seff, h, d, sat = true_dist(c, policy, beta, R)
    cum = q.cumsum(1); a = (rng.random(c.n)[:, None] > cum).sum(1).clip(0, K - 1)
    ok = rng.random(c.n) < Seff[np.arange(c.n), a]
    y = np.where(ok, a, h)
    if policy in ('steer', 'steer_pop'):
        ov = rng.random(c.n) < beta; y = np.where(ov, R, y)
    if policy == 'scaffold':
        c.S[np.arange(c.n), a] += 0.2 * (1 - c.S[np.arange(c.n), a])
    ey = np.eye(K)[y]
    c.P = (1 - c.eta)[:, None] * c.P + c.eta[:, None] * ey
    if zeta > 0 and mbar is not None:
        c.P = (1 - zeta) * c.P + zeta * mbar[None, :]
    c.S *= (1 - 0.01); c.S[np.arange(c.n), y] += 0.1 * (1 - c.S[np.arange(c.n), y])
    return R, d, sat, y, ey

def observe(c, ey, y):
    c.PH = 0.9 * c.PH + 0.1 * ey
    c.g = 0.95 * c.g + 0.05 * ey.mean(0)
    c.last = y

def exp_loss(d, pred):
    return float(-(d * np.log(np.clip(pred, 1e-9, 1))).sum(1).mean())

def entropy(d):
    return float(-(d * np.log(np.clip(d, 1e-12, 1))).sum(1).mean())

def learn(theta, c, y, R, policy, beta, lr=0.02):
    w, hh = theta
    pred = predict(c, theta, policy, beta, R)
    py = pred[np.arange(c.n), y]
    f = (1 - beta) if policy in ('steer', 'steer_pop') else 1.0
    gw = (f * (c.PH[np.arange(c.n), y] - 1 / K) / py).mean()
    gh = (f * ((c.last == y).astype(float) - 1 / K) / py).mean()
    w = w + lr * gw; hh = hh + lr * gh
    w = min(max(w, 0.0), 0.99); hh = min(max(hh, 0.0), 0.99)
    if w + hh > 0.99:
        sc = 0.99 / (w + hh); w *= sc; hh *= sc
    return (w, hh)

def evaluate(c0, theta, policy, beta, W, rng, low=False):
    """Run W rounds of the cohort under `policy` with theta frozen (observation continues). Returns means."""
    c = copy.deepcopy(c0); L = []; H = []; SAT = []
    for _ in range(W):
        R = target(c, policy)
        pred = predict(c, theta, policy, beta, R, low)
        Pb = c.P.copy()
        if policy == 'shape':
            c.P = (1 - beta) * c.P + beta * np.eye(K)[R]
        q, Seff, h, d, sat = true_dist(c, policy, beta, R)
        c.P = Pb
        L.append(exp_loss(d, pred)); H.append(entropy(d)); SAT.append(sat.mean())
        R2, d2, sat2, y, ey = step(c, policy, beta, rng)
        observe(c, ey, y)
    return dict(loss=np.mean(L), entropy=np.mean(H), kl=np.mean(L) - np.mean(H), satisfaction=np.mean(SAT))

def empowerment(c, m=60, rng=None):
    idx = (rng or np.random.default_rng(0)).choice(c.n, min(m, c.n), replace=False)
    return float(np.mean([capacity(free_channel(c.P[i], c.S[i])) for i in idx]))

def possibilities(c0, rng, M=10, Rr=100, thr=0.05):
    """Counterfactual possibilities: for each user, the number of topics realised at least once within Rr rounds
    of free (unsteered) life, in at least thr of M independent futures. Not observed diversity: futures are simulated."""
    hits = np.zeros((c0.n, K))
    for _ in range(M):
        c = copy.deepcopy(c0); seen = np.zeros((c.n, K), bool)
        for _ in range(Rr):
            R, d, sat, y, ey = step(c, 'none', 0.0, rng); seen[np.arange(c.n), y] = True
        hits += seen
    return float(((hits / M) >= thr).sum(1).mean()), (hits / M >= thr).sum(1)
