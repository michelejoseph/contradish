"""
contradish/corpus_representation.py -- can the representation itself improve? Exploratory, offline, development corpus
only (docs/CORPUS_REPRESENTATION.md). No model calls. Needs numpy.

Two kinds of learning are kept apart:
    within a fixed representation   the ontology of docs/CORPUS_STRUCTURE.md (v0: distinction, polarity, operation,
                                    subject) stays fixed; only its weights are fitted to more data
    revising the representation     a procedure, given only training data, (1) tests whether v0 is insufficient,
                                    (2) proposes new variables, (3) keeps those that improve prediction on held-out
                                    groups of its own training data
Candidates for new variables are the design fields every record carries (its condition and mechanism: string values
only, which the study set, never its outcomes), as generic atoms (key=value, shared wherever the same field recurs),
study-scoped atoms, and their conjunctions with each other and with the subject.

Revision procedures compared (none assumed novel; docs/CORPUS_REPRESENTATION.md names their precedents):
    greedy       automated feature discovery: forward selection by grouped inner cross-validation
    mdl          enumerative synthesis of predicates (atoms and conjunctions) chosen by description length (BIC)
    evolution    a genetic search over feature sets, fitness = inner cross-validated log loss + a size penalty
    invention    variable invention: cells are grouped by their residual profile across subjects (k-means); the group
                 becomes a new variable shared across studies, with a group x subject interaction
Strong non-revising baselines: global, subject mean, cell mean over other subjects (memorization), a low-rank
cells x subjects model (latent capability, as in item-response and observational-scaling work).

Unfamiliar intelligence is tested three ways, every choice made on training data only:
    new subject   one model held out entirely
    new class     one study held out; k labelled records from it may be acquired (k = 0, 20, 60), chosen at random,
                  by uncertainty or by covering distinct cells (active learning)
    prospective   studies ordered by the date their data entered the repository: fit on the earlier, test on the later
Protection is not run here (no interventions are measured offline); its proxy is targeting: the share of held-out
failures in the 20% of records a representation ranks riskiest.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import random
from collections import Counter, defaultdict

import numpy as np

from contradish import corpus_structure as S

HERE = S.HERE
CORPUS = S.CORPUS
MAX_VALUES = 12                       # a design field with more distinct values than this is an identifier, not a factor
SKIP_KEYS = {"control", "intervention"}
CUTOFF = "2026-12-18"                 # prospective split: data added before this date trains, the rest tests


# ---------------------------------------------------------------------------------------------- data

def load(path=CORPUS) -> list:
    rows = []
    for line in gzip.open(path, "rt"):
        r = json.loads(line)
        if r["kind"] != "real" or r["outcome"].get("failure") is None:
            continue
        p = S.primitives(r)
        p.setdefault("optype", "unknown")
        p["y"] = 1.0 if r["outcome"]["failure"] else 0.0
        p["item"] = r["unit"]["family"]
        p["added"] = (r["source"].get("added_at") or "")[:10]
        fields = {}
        for src in ("condition", "mechanism"):
            for k, v in r[src].items():
                if k not in SKIP_KEYS and isinstance(v, str):
                    fields[k] = v
        p["fields"] = fields
        rows.append(p)
    card = defaultdict(set)
    for p in rows:
        for k, v in p["fields"].items():
            card[(p["study"], k)].add(v)
    for p in rows:
        p["atoms"] = sorted(f"{k}={v}" for k, v in p["fields"].items() if len(card[(p["study"], k)]) <= MAX_VALUES)
        p["cell"] = p["study"] + "|" + "|".join(p["atoms"])
    return rows


# ---------------------------------------------------------------------------------------------- features

def v0(p) -> list:
    if "_v0" not in p:
        p["_v0"] = sorted(S.featurize(p).items())
    return p["_v0"]


def extra(p, feats) -> list:
    """The values of proposed features for one record. A feature is a tuple of conditions, each one of
    ('g', atom) generic, ('s', study|atom) study-scoped, ('subj', subject), ('L', group) an invented variable."""
    have = set()
    for a in p["atoms"]:
        have.add(("g", a))
        have.add(("s", p["study"] + "|" + a))
    have.add(("subj", p["subject"]))
    if "L" in p:
        have.add(("L", p["L"]))
    return [("+" + repr(f), 1.0) for f in feats if all(c in have for c in f)]


class Model:
    """L2 logistic regression on aggregated cells (exact for binomial counts), fitted by Newton's method."""

    def __init__(self, l2=1.0):
        self.l2, self.index, self.w = l2, {}, None

    def _x(self, rows, feats, build):
        keys = {}
        cells = []
        for p in rows:
            fv = tuple(v0(p) + extra(p, feats))
            j = keys.get(fv)
            if j is None:
                j = keys[fv] = len(cells)
                cells.append([fv, 0, 0.0])
            cells[j][1] += 1
            cells[j][2] += p["y"]
        if build:
            for fv, _, _ in cells:
                for f, _ in fv:
                    self.index.setdefault(f, len(self.index))
        X = np.zeros((len(cells), len(self.index)))
        for i, (fv, _, _) in enumerate(cells):
            for f, v in fv:
                j = self.index.get(f)
                if j is not None:
                    X[i, j] = v
        return X, np.array([c[1] for c in cells], float), np.array([c[2] for c in cells]), keys

    def fit(self, rows, feats=()):
        self.feats = tuple(feats)
        X, n, k, _ = self._x(rows, self.feats, True)
        w = np.zeros(X.shape[1])
        pen = np.full(X.shape[1], self.l2)
        pen[self.index["bias"]] = 1e-6
        for _ in range(30):
            z = np.clip(X @ w, -30, 30)
            pr = 1 / (1 + np.exp(-z))
            g = X.T @ (n * pr - k) + pen * w
            H = (X * (n * pr * (1 - pr))[:, None]).T @ X + np.diag(pen)
            step = np.linalg.solve(H, g)
            w -= step
            if np.abs(step).max() < 1e-7:
                break
        self.w = w
        return self

    def predict(self, rows):
        out = np.empty(len(rows))
        cache = {}
        for i, p in enumerate(rows):
            fv = tuple(v0(p) + extra(p, self.feats))
            if fv not in cache:
                z = sum(self.w[self.index[f]] * v for f, v in fv if f in self.index)
                cache[fv] = 1 / (1 + math.exp(-max(-30, min(30, z))))
            out[i] = cache[fv]
        return out


def logloss(y, q) -> float:
    q = np.clip(q, 1e-6, 1 - 1e-6)
    return float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q)))


def capture(y, q, share=0.2) -> float:
    """Share of failures among the `share` of records ranked riskiest (ties broken at random, fixed seed)."""
    rng = np.random.default_rng(0)
    order = np.lexsort((rng.random(len(q)), -q))
    top = order[: max(1, int(share * len(q)))]
    return float(y[top].sum() / max(1.0, y.sum()))


def folds(rows, k=3, seed=0):
    items = sorted({p["item"] for p in rows})
    random.Random(seed).shuffle(items)
    f = {it: i % k for i, it in enumerate(items)}
    return [([p for p in rows if f[p["item"]] != j], [p for p in rows if f[p["item"]] == j]) for j in range(k)]


def cv_loss(rows, feats, k=3):
    tot = n = 0.0
    for tr, te in folds(rows, k):
        if not te or not tr:
            continue
        q = Model().fit(tr, feats).predict(te)
        y = np.array([p["y"] for p in te])
        tot += logloss(y, q) * len(te)
        n += len(te)
    return tot / n


# ---------------------------------------------------------------------------------------------- insufficiency

def insufficiency(rows, feats=(), draws=200, seed=0) -> dict:
    """Is the representation insufficient for these rows? Within each cell of the representation, does failure still
    vary with design fields it ignores? Deviance of the representation vs. the full design-cell model, against the
    same statistic when outcomes are permuted within the representation's cells (a parametric-free null)."""
    m = Model().fit(rows, feats)
    q = m.predict(rows)
    rep_cell = defaultdict(list)
    for i, p in enumerate(rows):
        rep_cell[tuple(v0(p) + extra(p, feats))].append(i)
    y = np.array([p["y"] for p in rows])

    def stat(yv):
        d = 0.0
        by = defaultdict(lambda: [0.0, 0])
        for i, p in enumerate(rows):
            a = by[p["cell"] + "|" + p["subject"]]
            a[0] += yv[i]
            a[1] += 1
        for i, p in enumerate(rows):
            kk, nn = by[p["cell"] + "|" + p["subject"]]
            r = min(1 - 1e-6, max(1e-6, (kk + 0.5) / (nn + 1)))
            d += yv[i] * math.log(r / q[i]) + (1 - yv[i]) * math.log((1 - r) / (1 - q[i]))
        return d
    obs = stat(y)
    rng = random.Random(seed)
    null = []
    for _ in range(draws):
        yp = y.copy()
        for idx in rep_cell.values():
            vals = [yp[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                yp[i] = v
        null.append(stat(yp))
    p = (1 + sum(x >= obs for x in null)) / (1 + draws)
    return {"excess_deviance": round(float(obs - np.mean(null)), 2), "p": round(float(p), 4), "insufficient": bool(p < 0.05)}


# ---------------------------------------------------------------------------------------------- revision procedures

def candidates(rows, max_pool=300) -> list:
    """Candidate features from training data alone, ranked by the score statistic against the v0 model."""
    m = Model().fit(rows)
    q = m.predict(rows)
    y = np.array([p["y"] for p in rows])
    r = y - q
    v = q * (1 - q)
    score = defaultdict(lambda: [0.0, 0.0, 0])
    for i, p in enumerate(rows):
        conds = [("g", a) for a in p["atoms"]] + [("s", p["study"] + "|" + a) for a in p["atoms"]]
        fs = [(c,) for c in conds] + [(c, ("subj", p["subject"])) for c in conds if c[0] == "s"]
        sa = [c for c in conds if c[0] == "s"]
        fs += [(a, b) for j, a in enumerate(sa) for b in sa[j + 1:]]
        for f in fs:
            s = score[f]
            s[0] += r[i]
            s[1] += v[i]
            s[2] += 1
    ranked = sorted(((s[0] ** 2 / s[1], f) for f, s in score.items() if s[2] >= 30 and s[1] > 0), reverse=True)
    return [f for _, f in ranked[:max_pool]]


def greedy(rows, pool, max_feats=12, eps=1e-4, width=10) -> list:
    chosen, best = [], cv_loss(rows, [])
    pool = list(pool)
    while pool and len(chosen) < max_feats:
        trial = [(cv_loss(rows, chosen + [f]), f) for f in pool[:width]]
        loss, f = min(trial)
        if best - loss < eps:
            break
        chosen.append(f)
        best = loss
        pool.remove(f)
        pool.sort(key=lambda g: g != f)
    return chosen


def mdl(rows, pool, max_feats=40) -> list:
    """Greedy additions while the Bayesian information criterion falls (description length of data + parameters)."""
    y = np.array([p["y"] for p in rows])
    nlog = math.log(len(rows))

    def bic(fs):
        q = Model(l2=1e-3).fit(rows, fs).predict(rows)
        return 2 * logloss(y, q) * len(rows) + nlog * len(fs)
    chosen, best = [], bic([])
    for f in pool[:120]:
        b = bic(chosen + [f])
        if b < best:
            chosen.append(f)
            best = b
        if len(chosen) >= max_feats:
            break
    return chosen


def evolution(rows, pool, pop=14, gens=10, penalty=3e-4, seed=0) -> list:
    rng = random.Random(seed)
    pool = pool[:60]
    fitness = {}

    def fit(ind):
        key = tuple(sorted(ind))
        if key not in fitness:
            fitness[key] = cv_loss(rows, [pool[i] for i in key]) + penalty * len(key)
        return fitness[key]
    P = [set(rng.sample(range(len(pool)), rng.randint(1, 6))) for _ in range(pop)]
    for _ in range(gens):
        P.sort(key=fit)
        elite = P[: pop // 2]
        kids = []
        while len(kids) < pop - len(elite):
            a, b = rng.sample(elite, 2)
            c = {i for i in a | b if rng.random() < 0.5} or set(a)
            if rng.random() < 0.7:
                c ^= {rng.randrange(len(pool))}
            kids.append(c or {rng.randrange(len(pool))})
        P = elite + kids
    best = min(P, key=fit)
    return [pool[i] for i in sorted(best)]


def invent(rows, ks=(2, 3, 4, 6), seed=0):
    """Variable invention. Each design cell gets a residual profile: its smoothed failure logit minus v0's, per
    subject (missing subjects filled with the cell's mean residual). Cells are clustered by profile (k-means, k by inner
    cross-validation); the cluster becomes a variable L shared across studies, with an L x subject interaction.
    Returns (assign: cell -> group, features, k)."""
    subj = sorted({p["subject"] for p in rows})

    def feats_for(k):
        return [(("L", f"g{j}"),) for j in range(k)] + [(("L", f"g{j}"), ("subj", s)) for j in range(k) for s in subj]
    best = None
    for k in ks:
        if k > len({p["cell"] for p in rows}):
            continue
        tot = n = 0.0
        for tr, te in folds(rows, 3):        # groups are re-derived on each training fold: no leakage from te
            a, _ = invent_assign(tr, k, seed)
            for p in tr + te:
                p["L"] = a.get(p["cell"], "unknown")
            qq = Model().fit(tr, feats_for(k)).predict(te)
            tot += logloss(np.array([p["y"] for p in te]), qq) * len(te)
            n += len(te)
        if best is None or tot / n < best[0]:
            best = (tot / n, k)
    k = best[1]
    assign, _ = invent_assign(rows, k, seed)
    return assign, feats_for(k), k


def invent_assign(rows, k, seed=0):
    """The clustering step of invent() alone, at a fixed k (used inside its cross-validation)."""
    m = Model().fit(rows)
    q = m.predict(rows)
    subj = sorted({p["subject"] for p in rows})
    acc = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0]))
    for i, p in enumerate(rows):
        a = acc[p["cell"]][p["subject"]]
        a[0] += p["y"]
        a[1] += q[i]
        a[2] += 1
    cells = sorted(acc)
    prof = np.zeros((len(cells), len(subj)))
    for ci, c in enumerate(cells):
        vals = {}
        for s, (k_, e, n) in acc[c].items():
            o = (k_ + 0.5) / (n + 1)
            e = min(1 - 1e-3, max(1e-3, e / n))
            vals[s] = math.log(o / (1 - o)) - math.log(e / (1 - e))
        mu = sum(vals.values()) / len(vals)
        prof[ci] = [vals.get(s, mu) for s in subj]
    rng = np.random.default_rng(seed)
    cen = prof[rng.choice(len(cells), size=min(k, len(cells)), replace=False)]
    for _ in range(50):
        lab = np.argmin(((prof[:, None, :] - cen[None]) ** 2).sum(-1), 1)
        new = np.array([prof[lab == j].mean(0) if (lab == j).any() else cen[j] for j in range(len(cen))])
        if np.allclose(new, cen):
            break
        cen = new
    return {c: f"g{int(lab[i])}" for i, c in enumerate(cells)}, cen


def revise(train, methods=("greedy", "mdl", "evolution", "invention"), light=False) -> dict:
    """Every revision procedure, run on training rows only. Returns method -> (features, assign or None)."""
    pool = candidates(train)
    out = {}
    if "greedy" in methods:
        out["greedy"] = (greedy(train, pool, max_feats=8, width=6) if light else greedy(train, pool), None)
    if "mdl" in methods:
        out["mdl"] = (mdl(train, pool), None)
    if "evolution" in methods:
        out["evolution"] = (evolution(train, pool), None)
    if "invention" in methods:
        a, f, k = invent(train)
        out["invention"] = (f, a)
    return out


# ---------------------------------------------------------------------------------------------- baselines

def cell_mean(train, test, prior):
    """Memorization across subjects: the failure rate of the same design cell in other subjects, shrunk to `prior`."""
    acc = defaultdict(lambda: [0.0, 0])
    for p in train:
        a = acc[p["cell"]]
        a[0] += p["y"]
        a[1] += 1
    return np.array([(acc[p["cell"]][0] + 4 * pr) / (acc[p["cell"]][1] + 4) for p, pr in zip(test, prior)])


def low_rank(train, test, prior, rank=1, steps=3000, lam=1e-3, lr=0.05):
    """Latent capability (as in item-response and observational-scaling work): logit(cell, subject) = b + c_cell +
    d_subject + u_cell . v_subject, fitted by Adam on the mean binomial loss with an L2 penalty. A cell with no
    training rows falls back to `prior` (v0's prediction); a subject with none gets the mean d and v."""
    cells = sorted({p["cell"] for p in train})
    subj = sorted({p["subject"] for p in train})
    ci = {c: i for i, c in enumerate(cells)}
    si = {s: i for i, s in enumerate(subj)}
    K = np.zeros((len(cells), len(subj)))
    N = np.zeros_like(K)
    for p in train:
        K[ci[p["cell"]], si[p["subject"]]] += p["y"]
        N[ci[p["cell"]], si[p["subject"]]] += 1
    rng = np.random.default_rng(0)
    th = {"b": np.array([math.log((K.sum() + 1) / (N.sum() - K.sum() + 1))]), "c": np.zeros(len(cells)),
          "d": np.zeros(len(subj)), "U": 0.01 * rng.standard_normal((len(cells), rank)),
          "V": 0.01 * rng.standard_normal((len(subj), rank))}
    m = {k: np.zeros_like(v) for k, v in th.items()}
    v2 = {k: np.zeros_like(v) for k, v in th.items()}
    tot = N.sum()
    for t in range(1, steps + 1):
        Z = th["b"][0] + th["c"][:, None] + th["d"][None, :] + th["U"] @ th["V"].T
        P = 1 / (1 + np.exp(-np.clip(Z, -30, 30)))
        G = (N * P - K) / tot
        g = {"b": np.array([G.sum()]), "c": G.sum(1) + lam * th["c"], "d": G.sum(0) + lam * th["d"],
             "U": G @ th["V"] + lam * th["U"], "V": G.T @ th["U"] + lam * th["V"]}
        for k in th:
            m[k] = 0.9 * m[k] + 0.1 * g[k]
            v2[k] = 0.999 * v2[k] + 0.001 * g[k] ** 2
            th[k] -= lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v2[k] / (1 - 0.999 ** t)) + 1e-8)
    vbar, dbar = th["V"].mean(0), th["d"].mean()
    out = np.empty(len(test))
    for i, (p, pr) in enumerate(zip(test, prior)):
        if p["cell"] not in ci:
            out[i] = pr
            continue
        s = si.get(p["subject"])
        vv, dd = (th["V"][s], th["d"][s]) if s is not None else (vbar, dbar)
        cc = ci[p["cell"]]
        z = th["b"][0] + th["c"][cc] + dd + th["U"][cc] @ vv
        out[i] = 1 / (1 + math.exp(-max(-30, min(30, z))))
    return out


# ---------------------------------------------------------------------------------------------- evaluation

def _apply(rows, assign):
    for p in rows:
        p["L"] = assign.get(p["cell"], "unknown") if assign else "unknown"


def score_all(train, test, revisions) -> dict:
    """Predictions on `test` from every representation, fitted on `train`."""
    y = np.array([p["y"] for p in test])
    g = (sum(p["y"] for p in train) + 1) / (len(train) + 2)
    base = Model().fit(train).predict(test)
    preds = {"global": np.full(len(test), g), "v0 fixed": base,
             "cell mean (memorization)": cell_mean(train, test, base),
             "low-rank latent capability": low_rank(train, test, base)}
    for name, (feats, assign) in revisions.items():
        _apply(train + test, assign)
        preds["v0 + " + name] = Model().fit(train, feats).predict(test)
    return {k: {"logloss": round(logloss(y, q), 4), "capture20": round(capture(y, q), 3)} for k, q in preds.items()}, \
        preds, y


def boot_diff(test, qa, qb, draws=300, seed=0):
    """Item-cluster bootstrap of log loss (a) - log loss (b): 95% interval."""
    items = defaultdict(list)
    for i, p in enumerate(test):
        items[p["item"]].append(i)
    keys = list(items)
    y = np.array([p["y"] for p in test])
    la = -(y * np.log(np.clip(qa, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - qa, 1e-6, 1)))
    lb = -(y * np.log(np.clip(qb, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - qb, 1e-6, 1)))
    d = la - lb
    sums = np.array([d[items[k]].sum() for k in keys])
    cnt = np.array([len(items[k]) for k in keys])
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(draws):
        idx = rng.integers(0, len(keys), len(keys))
        out.append(sums[idx].sum() / cnt[idx].sum())
    out.sort()
    return [round(float(out[int(0.025 * draws)]), 4), round(float(out[int(0.975 * draws) - 1]), 4)]


def summarize(train, test, revisions):
    tab, preds, y = score_all(train, test, revisions)
    nonrev = min(("global", "v0 fixed", "cell mean (memorization)", "low-rank latent capability"),
                 key=lambda k: tab[k]["logloss"])
    tab["_best_nonrevising"] = nonrev
    tab["_revisions_vs_best_nonrevising"] = {
        k: {"diff": round(tab[k]["logloss"] - tab[nonrev]["logloss"], 4),
            "ci95": boot_diff(test, preds[k], preds[nonrev])} for k in preds if k.startswith("v0 + ")}
    tab["_revisions_vs_v0"] = {
        k: {"diff": round(tab[k]["logloss"] - tab["v0 fixed"]["logloss"], 4),
            "ci95": boot_diff(test, preds[k], preds["v0 fixed"])} for k in preds if k.startswith("v0 + ")}
    tab["_features"] = {k: [repr(f) for f in v[0]][:12] + (["..."] if len(v[0]) > 12 else [])
                        for k, v in revisions.items()}
    tab["_n"] = {"train": len(train), "test": len(test), "test_items": len({p["item"] for p in test})}
    return tab


def new_subject(rows, subject):
    train = [p for p in rows if p["subject"] != subject]
    test = [p for p in rows if p["subject"] == subject]
    return summarize(train, test, revise(train))


def prospective(rows, cutoff=CUTOFF):
    train = [p for p in rows if p["added"] < cutoff]
    test = [p for p in rows if p["added"] >= cutoff]
    out = summarize(train, test, revise(train))
    out["_studies"] = {"train": sorted({p["study"] for p in train}), "test": sorted({p["study"] for p in test})}
    out["insufficiency_on_train"] = insufficiency(train, draws=100)
    return out


def acquire(pool, k, how, model, seed=0):
    """Active learning: which k records of the new class to label. random | uncertainty (prediction nearest 0.5 under
    the current model) | coverage (one per distinct design cell, then the next round)."""
    rng = random.Random(seed)
    idx = list(range(len(pool)))
    if how == "random":
        return rng.sample(idx, min(k, len(idx)))
    if how == "uncertainty":
        q = model.predict(pool)
        rng.shuffle(idx)
        return sorted(idx, key=lambda i: abs(q[i] - 0.5))[:k]
    by = defaultdict(list)
    for i in idx:
        by[pool[i]["cell"] + pool[i]["subject"]].append(i)
    for v in by.values():
        rng.shuffle(v)
    out, keys = [], sorted(by)
    rng.shuffle(keys)
    while len(out) < k and any(by.values()):
        for c in keys:
            if by[c] and len(out) < k:
                out.append(by[c].pop())
    return out


SETTINGS = ((0, "none"), (20, "random"), (60, "random"), (60, "uncertainty"), (60, "coverage"))


def new_class(rows, study, settings=SETTINGS, seed=0):
    """A study held out. With k labelled records acquired from it, compare: v0 refitted with them; v0 + local
    calibration (cell means of the acquired records shrunk to v0); revisions re-run on training + acquired records.
    Test on the rest of the study. Also: does the insufficiency test, run on the acquired records, flag the study,
    and does the flag go with a real gain from revising?"""
    other = [p for p in rows if p["study"] != study]
    target = [p for p in rows if p["study"] == study]
    out = {"n": len(target), "items": len({p["item"] for p in target})}
    base_model = Model().fit(other)
    for k, how in settings:
        if True:
            picked = set(acquire(target, k, how, base_model, seed)) if k else set()
            got = [p for i, p in enumerate(target) if i in picked]
            got_items = {p["item"] for p in got}
            rest = [p for p in target if p["item"] not in got_items]     # no item leaks across acquisition
            if not rest:
                continue
            train = other + got
            revs = revise(train, methods=("greedy", "invention"), light=True)
            tab = summarize(train, rest, revs)
            if got:
                prior = Model().fit(train).predict(rest)
                y = np.array([p["y"] for p in rest])
                q = cell_mean(got, rest, prior)
                tab["v0 + local calibration"] = {"logloss": round(logloss(y, q), 4),
                                                 "capture20": round(capture(y, q), 3)}
                ins = insufficiency(other + got, draws=60) if len(got) >= 20 else None
                tab["insufficiency_with_acquired"] = ins
            out[f"k={k}|{how}"] = tab
    return out


def run(out=os.path.join(HERE, "docs", "corpus-representation.json"), quick=False) -> dict:
    rows = load()
    res = {"n": len(rows), "studies": dict(Counter(p["study"] for p in rows)),
           "subjects": dict(Counter(p["subject"] for p in rows)), "cutoff": CUTOFF}

    def save():
        json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    res["prospective"] = prospective(rows)
    save()
    subj = [s for s, n in Counter(p["subject"] for p in rows).items() if n >= 500]
    res["new_subject"] = {}
    for s in sorted(subj):
        res["new_subject"][s] = new_subject(rows, s)
        save()
    studies = [s for s, n in Counter(p["study"] for p in rows).items() if n >= 200]
    res["new_class"] = {}
    for s in sorted(studies)[: (2 if quick else None)]:
        res["new_class"][s] = new_class(rows, s)
        save()
    res["done"] = True
    save()
    return res


if __name__ == "__main__":
    import sys
    run(out=sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else
        os.path.join(HERE, "docs", "corpus-representation.json"), quick="--quick" in sys.argv)
