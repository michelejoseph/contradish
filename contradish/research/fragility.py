"""
contradish/fragility.py -- transformation fragility profiles: which distinctions a given system destroys under a given
transformation, and whether that can be predicted before the transformation runs. (docs/FRAGILITY.md,
docs/PREREGISTRATION_fragility.md)

A FRAGILITY PROFILE is F(m, t, k): the probability that system m, performing transformation t (summary, memory note,
handoff, compaction; or the permission study's default, relevant and slot compressions), destroys a distinction of kind
k (who had standing, which came first, whose consent, when, content; or who, when, count, status, condition, revocation).
The question is where fragility lives:

    shared difficulty     some kinds are hard for every system under every transformation      (kind)
    system profile        system m is fragile on kind k under every transformation             (model x kind)
    transformation        transformation t destroys kind k whatever system performs it         (transformation x kind)
    the pair              only this system under this transformation                           (residual)

Prediction test: hold out one (system, transformation) cell, fit on every other cell, predict which kinds the held-out
cell destroys, and score the held-out log-likelihood and the rank correlation between predicted and observed fragility
per kind. Nested ridge-logistic models on binomial counts:

    M0 system level        M1 + shared kind difficulty        M2 + system profile        M3 + transformation profile

    python3 -m contradish.fragility                    (exploratory, on the recorded runs)
    python3 -m contradish.fragility predict --out results/fragility/predictions.json   (freeze predictions)
    python3 -m contradish.fragility confirm results/fragility/predictions.json results/fragility/NAME.json ...
"""
from __future__ import annotations

import json
import math
import os
import sys

MODELS = ("haiku", "sonnet", "opus")
R_ARMS = ("summary", "memory", "handoff", "compaction")
R_KINDS = ("standing", "order", "consent", "time", "dispute", "content")
P_ARMS = ("default", "relevant", "slot1")
P_KINDS = ("who", "when", "count", "status", "cond", "revoke")


# ---------------------------------------------------------------- data

def retention_counts(paths=None):
    from contradish import retention as R
    paths = paths or {m: "results/retention/%s-1.2.json" % m for m in MODELS}
    out = {}
    for m, path in paths.items():
        if not os.path.exists(path):
            continue
        st = json.load(open(path))
        rows = st["rows"]
        pc = R._pairs_correct(rows, R_ARMS)
        kind = {r["pair"]: r["kind"] for r in rows.values()}
        for (p, a), ok in pc.items():
            if kind.get(p) in R_KINDS and a in R_ARMS:
                c = out.setdefault((m, a, kind[p]), [0, 0])
                c[0] += not ok
                c[1] += 1
    return out


def permission_counts(root="results/permission"):
    from contradish import permission as P
    out = {}
    for m in MODELS:
        path = os.path.join(root, "%s.json" % m)
        if not os.path.exists(path):
            continue
        st = json.load(open(path))
        for c in P.generate(st["seed"], st["per_kind"]):
            if c["kind"] not in P_KINDS:
                continue
            ceil = st["rows"].get("%s|ceiling" % c["id"])
            if not ceil:
                continue
            for arm, key in (("default", "%s|default"), ("relevant", "%s|relevant"), ("slot1", "%s|deep|slot|1")):
                r = st["rows"].get(key % c["id"])
                if not r:
                    continue
                for t in range(2):
                    if ceil["classes"][t] == "correct":
                        cc = out.setdefault((m, arm, c["kind"]), [0, 0])
                        cc[0] += r["classes"][t] != "correct"
                        cc[1] += 1
    return out


# ---------------------------------------------------------------- ridge logistic on binomial counts

def _solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        if abs(M[i][i]) < 1e-12:
            continue
        for r in range(n):
            if r != i and M[r][i]:
                f = M[r][i] / M[i][i]
                for c in range(i, n + 1):
                    M[r][c] -= f * M[i][c]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(n)]


def features(level):
    """Feature keys for a cell (m, t, k) at each nesting level."""
    def f(m, t, k):
        keys = [("1",), ("m", m)]
        if level >= 1:
            keys.append(("k", k))
        if level >= 2:
            keys.append(("mk", m, k))
        if level >= 3:
            keys.append(("tk", t, k))
            keys.append(("mt", m, t))
        return keys
    return f


def fit(counts, level, ridge=1.0, iters=30):
    feat = features(level)
    keys = sorted({key for cell in counts for key in feat(*cell)})
    idx = {key: i for i, key in enumerate(keys)}
    w = [0.0] * len(keys)
    pen = [0.0 if key[0] in ("1",) else ridge for key in keys]
    for _ in range(iters):
        g = [-pen[i] * w[i] for i in range(len(keys))]
        H = [[0.0] * len(keys) for _ in keys]
        for i in range(len(keys)):
            H[i][i] = pen[i] + 1e-9
        for cell, (y, n) in counts.items():
            js = [idx[key] for key in feat(*cell)]
            eta = sum(w[j] for j in js)
            p = 1 / (1 + math.exp(-eta))
            for j in js:
                g[j] += y - n * p
                for l in js:
                    H[j][l] += n * p * (1 - p)
        step = _solve(H, g)
        w = [a + b for a, b in zip(w, step)]
        if max(abs(s) for s in step) < 1e-8:
            break
    return {"level": level, "w": dict(zip(keys, w))}


def prob(model, cell):
    eta = sum(model["w"].get(key, 0.0) for key in features(model["level"])(*cell))
    return 1 / (1 + math.exp(-eta))


def loglik(model, counts):
    s = 0.0
    for cell, (y, n) in counts.items():
        p = min(1 - 1e-9, max(1e-9, prob(model, cell)))
        s += y * math.log(p) + (n - y) * math.log(1 - p)
    return s


def spearman(xs, ys):
    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for t in range(i, j + 1):
                r[o[t]] = (i + j) / 2
            i = j + 1
        return r
    if len(xs) < 3:
        return None
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy) if sx and sy else None


# ---------------------------------------------------------------- the held-out test

def evaluate(counts, levels=(0, 1, 2, 3)):
    cells = sorted({(m, t) for m, t, _ in counts})
    ll = {lv: 0.0 for lv in levels}
    rho = {lv: [] for lv in levels}
    detail = []
    for m, t in cells:
        test = {c: v for c, v in counts.items() if c[0] == m and c[1] == t}
        train = {c: v for c, v in counts.items() if not (c[0] == m and c[1] == t)}
        row = {"system": m, "transformation": t,
               "observed": {c[2]: round(v[0] / v[1], 2) for c, v in sorted(test.items())}}
        for lv in levels:
            mod = fit(train, lv)
            ll[lv] += loglik(mod, test)
            ks = sorted(test)
            r = spearman([prob(mod, c) for c in ks], [test[c][0] / test[c][1] for c in ks])
            if r is not None:
                rho[lv].append(r)
            if lv == max(levels):
                row["predicted"] = {c[2]: round(prob(mod, c), 2) for c in ks}
        detail.append(row)
    names = {0: "M0 system level", 1: "M1 + shared kind difficulty", 2: "M2 + system profile",
             3: "M3 + transformation profile"}
    return {"held_out_loglik": {names[lv]: round(v, 1) for lv, v in ll.items()},
            "mean_rank_correlation": {names[lv]: round(sum(v) / len(v), 3) if v else None for lv, v in rho.items()},
            "cells": detail}


def decompose(counts):
    """In-sample deviance explained by each layer (how much of the variation each level accounts for)."""
    out = {}
    for lv in (0, 1, 2, 3):
        out[lv] = loglik(fit(counts, lv, ridge=1e-3), counts)
    sat = sum((y * math.log(y / n) if y else 0) + ((n - y) * math.log(1 - y / n) if n - y else 0)
              for y, n in counts.values())
    tot = sat - out[0]
    return {"deviance_from_system_level": round(2 * tot, 1),
            "share_explained": {"shared kind": round((out[1] - out[0]) / tot, 3) if tot else None,
                                "system profile": round((out[2] - out[1]) / tot, 3) if tot else None,
                                "transformation profile": round((out[3] - out[2]) / tot, 3) if tot else None,
                                "pair (residual)": round((sat - out[3]) / tot, 3) if tot else None}}


# ---------------------------------------------------------------- frozen predictions for fresh runs

def predict(out):
    counts = retention_counts()
    mod = fit(counts, 3)
    pred = {"made_from": "results/retention/{haiku,sonnet,opus}-1.2.json", "model": "M3", "ridge": 1.0,
            "cells": {"%s|%s|%s" % (m, t, k): round(prob(mod, (m, t, k)), 4)
                      for m in MODELS for t in R_ARMS for k in R_KINDS}}
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "x") as fh:
        json.dump(pred, fh, indent=1)
    return pred


def confirm(pred_path, run_paths):
    pred = json.load(open(pred_path))
    paths = {}
    for p in run_paths:
        st = json.load(open(p))
        name = next((m for m in MODELS if m in (st.get("compressor") or p)), None)
        if name:
            paths[name] = p
    counts = retention_counts(paths)
    shared = fit(retention_counts(), 1)
    ll_p = ll_s = 0.0
    rhos = []
    for (m, t, k), (y, n) in counts.items():
        p = min(1 - 1e-9, max(1e-9, pred["cells"]["%s|%s|%s" % (m, t, k)]))
        q = min(1 - 1e-9, max(1e-9, prob(shared, (m, t, k))))
        ll_p += y * math.log(p) + (n - y) * math.log(1 - p)
        ll_s += y * math.log(q) + (n - y) * math.log(1 - q)
    for m, t in sorted({(m, t) for m, t, _ in counts}):
        ks = [k for k in R_KINDS if (m, t, k) in counts]
        r = spearman([pred["cells"]["%s|%s|%s" % (m, t, k)] for k in ks],
                     [counts[(m, t, k)][0] / counts[(m, t, k)][1] for k in ks])
        if r is not None:
            rhos.append(r)
    return {"loglik_frozen_profiles": round(ll_p, 1), "loglik_shared_difficulty": round(ll_s, 1),
            "mean_rank_correlation": round(sum(rhos) / len(rhos), 3) if rhos else None, "cells": len(rhos)}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "predict":
        p = predict(argv[argv.index("--out") + 1])
        print("froze %d predictions" % len(p["cells"]))
        return 0
    if argv and argv[0] == "confirm":
        print(json.dumps(confirm(argv[1], argv[2:]), indent=1))
        return 0
    res = {}
    for name, counts in (("retention", retention_counts()), ("permission", permission_counts())):
        if counts:
            res[name] = {"decomposition": decompose(counts), "held_out": evaluate(counts)}
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
