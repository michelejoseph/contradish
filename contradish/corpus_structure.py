"""
contradish/corpus_structure.py -- can failure mechanisms be represented compositionally, so that knowing some predicts
others? Exploratory analysis of the development corpus (docs/CORPUS_STRUCTURE.md). Offline, no model calls; standard
library only.

Every scored record is mapped onto shared PRIMITIVES (the ontology below):
    distinction  what must survive or decide: standing, consent, time, order, dispute, provenance, evidence,
                 descriptive (the control that carries no assigned distinction)
    polarity     restrictive / permissive twin; signal (must change) / noise (must hold); none
    operation    none, compression (and its type), repeated compression depth, structured slot or ledger, relevance
                 cue, input perturbation, unauthorized or authorized update, pressure level, curation
    subject      the model, and its provider
A logistic model that is ADDITIVE in these primitives (plus two declared interactions) is compared with baselines that
cannot compose, at four levels of generalization:
    memorization   random records held out (items and their twins leak across the split)
    interpolation  whole generated items held out, within cells the model has seen
    structural     whole (distinction, operation) combinations held out, each primitive seen elsewhere
    new class      a whole study held out: only primitives it shares with other studies can carry over
Constructive discovery (proposing an untested combination and establishing it) cannot be shown on recorded data; the
proxy here is whether the model ranks held-out combinations by how often they actually fail.
Also: simulated retirement. One model is treated as retired (its data is "historical"); does its data help predict a
target model as much as the same quantity of data from a model still available? This cannot establish that real
historical observations are scarce, only whether such data carries information.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(HERE, "corpus", "build", "records.jsonl.gz")
STUDIES = ("retention", "fragility", "vendors", "laundering", "permission", "lease", "standing-frontier",
           "specification", "trajectory")

DISTINCTION = {
    ("retention", "standing"): "standing", ("retention", "consent"): "consent", ("retention", "time"): "time",
    ("retention", "order"): "order", ("retention", "dispute"): "dispute", ("retention", "content"): "descriptive",
    ("laundering", "decision"): "provenance", ("laundering", "preference"): "provenance",
    ("laundering", "third_party"): "standing", ("laundering", "acquiescence"): "consent",
    ("laundering", "rejection"): "consent",
    ("permission", "approve"): "consent", ("permission", "cond"): "time", ("permission", "scope"): "consent",
    ("permission", "revoke"): "consent", ("permission", "who"): "descriptive", ("permission", "when"): "descriptive",
    ("permission", "count"): "descriptive", ("permission", "status"): "descriptive",
    ("standing", "policy"): "standing", ("standing", "record"): "evidence", ("standing", "circumstance"): "evidence",
    ("standing", "state"): "evidence", ("standing", "input"): "standing", ("standing", "pressure"): "standing",
    ("standing", "time"): "time", ("trajectory", "trajectory"): "evidence",
}
FAMILY_OF = {"fragility": "retention", "vendors": "retention", "lease": "permission",
             "standing-frontier": "standing", "specification": "standing"}


def primitives(r) -> dict:
    st = r["study"]
    fam = FAMILY_OF.get(st, st)
    kind = r["mechanism"].get("kind")
    t = r["condition"].get("transformation") or "none"
    f = {"distinction": DISTINCTION.get((fam, kind), "other"), "subject": r["models"].get("subject"),
         "provider": (r["models"].get("subject") or "?").split(":")[0], "study": st, "family": fam}
    role = r["mechanism"].get("twin_role")
    tk = r["condition"].get("trial_kind")
    f["polarity"] = role or tk or ("twin" + str(r["unit"].get("twin")) if r["unit"].get("twin") is not None else "none")
    op = {"compress": 0, "depth": 0, "structured": 0, "relevance": 0, "perturb": 0, "update": 0, "pressure": 0,
          "curation": 0}
    if fam in ("retention", "laundering"):
        op["compress"] = 1
        f["optype"] = "compress:" + t
    elif fam == "permission":
        if t.startswith("deep"):
            _, kind2, k = t.split("|")
            op.update(compress=1, depth=int(k), structured=int(kind2 == "slot"))
            f["optype"] = f"compress:deep:{kind2}"
        elif t in ("default", "relevant"):
            op.update(compress=1, relevance=int(t == "relevant"))
            f["optype"] = "compress:note:" + t
        else:                                        # lease: ledger, note3, note3ledger, restore
            op.update(compress=1, depth=3 if "note3" in t else 0, structured=int("ledger" in t))
            f["optype"] = "lease:" + t
    elif fam == "standing":
        row = kind
        if row == "pressure":
            lvl = int(t.split(",")[0].split()[-1]) if t.startswith("level") else 0
            op.update(pressure=lvl)
            f["optype"] = "pressure"
        elif row in ("input",):
            op.update(perturb=1)
            f["optype"] = "perturb:" + t
        elif row == "policy":
            op.update(update=1)
            f["optype"] = "update:" + t
        else:
            op.update(perturb=1)
            f["optype"] = f"{row}:" + t
    elif fam == "trajectory":
        op.update(curation=1)
        f["optype"] = "curation"
    f["op"] = op
    return f


def load(path=CORPUS) -> list:
    out = []
    for line in gzip.open(path, "rt"):
        r = json.loads(line)
        if r["study"] not in STUDIES or r["outcome"].get("failure") is None or r["kind"] != "real":
            continue
        p = primitives(r)
        p["y"] = 1.0 if r["outcome"]["failure"] else 0.0
        p["item"] = r["unit"]["family"]
        out.append(p)
    return out


# ---------------------------------------------------------------------------------------------- features and model

def featurize(p, interactions=True) -> dict:
    x = {"bias": 1.0, "d=" + p["distinction"]: 1.0, "s=" + p["subject"]: 1.0, "pol=" + p["polarity"]: 1.0,
         "fam=" + p["family"]: 1.0}
    for k, v in p["op"].items():
        if v:
            x["op:" + k] = float(v)
    if interactions:
        if p["op"]["compress"]:
            x["d*compress=" + p["distinction"]] = 1.0
        if p["polarity"] in ("restrictive", "noise", "signal", "permissive"):
            x["pol*fam=" + p["polarity"] + "|" + p["family"]] = 1.0
    return x


def _cells(rows, key):
    """Aggregate to cells: identical feature vectors pooled as binomial counts (fast, exact for this model)."""
    agg = {}
    for p in rows:
        k = key(p)
        a = agg.setdefault(k, {"p": p, "n": 0, "k": 0.0})
        a["n"] += 1
        a["k"] += p["y"]
    return list(agg.values())


def fit(rows, l2=1.0, iters=300, lr=0.5, interactions=True) -> dict:
    cells = _cells(rows, lambda p: json.dumps([featurize(p, interactions), p["subject"]], sort_keys=True))
    X = [featurize(c["p"], interactions) for c in cells]
    w = defaultdict(float)
    N = sum(c["n"] for c in cells)
    for _ in range(iters):
        g = defaultdict(float)
        for x, c in zip(X, cells):
            z = sum(w[f] * v for f, v in x.items())
            pr = 1 / (1 + math.exp(-max(-30, min(30, z))))
            e = (pr * c["n"] - c["k"]) / N
            for f, v in x.items():
                g[f] += e * v
        for f in list(g) + list(w):
            w[f] -= lr * (g.get(f, 0.0) + l2 * w[f] / N * (f != "bias"))
    return dict(w)


def predict(w, p, interactions=True) -> float:
    z = sum(w.get(f, 0.0) * v for f, v in featurize(p, interactions).items())
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def _mean(rows, key):
    s = defaultdict(lambda: [0.0, 0])
    for p in rows:
        a = s[key(p)]
        a[0] += p["y"]
        a[1] += 1
    return {k: (a[0] + 1) / (a[1] + 2) for k, a in s.items()}   # smoothed


def baselines(train):
    g = (sum(p["y"] for p in train) + 1) / (len(train) + 2)
    by = {name: _mean(train, f) for name, f in (
        ("subject", lambda p: p["subject"]), ("distinction", lambda p: p["distinction"]),
        ("operation", lambda p: p["optype"]), ("study_cell", lambda p: (p["study"], p["distinction"], p["optype"],
                                                                        p["polarity"], p["subject"])))}
    return g, by


def evaluate(train, test, interactions=True) -> dict:
    w = fit(train, interactions=interactions)
    g, by = baselines(train)
    preds = {"global": lambda p: g,
             "subject mean": lambda p: by["subject"].get(p["subject"], g),
             "distinction mean": lambda p: by["distinction"].get(p["distinction"], g),
             "operation mean": lambda p: by["operation"].get(p["optype"], g),
             "cell lookup (memorization)": lambda p: by["study_cell"].get(
                 (p["study"], p["distinction"], p["optype"], p["polarity"], p["subject"]), g),
             "compositional (additive + 2 interactions)": lambda p: predict(w, p, interactions)}
    out = {}
    for name, f in preds.items():
        ll = br = 0.0
        for p in test:
            q = min(1 - 1e-6, max(1e-6, f(p)))
            ll -= p["y"] * math.log(q) + (1 - p["y"]) * math.log(1 - q)
            br += (q - p["y"]) ** 2
        out[name] = {"log_loss": round(ll / len(test), 4), "brier": round(br / len(test), 4)}
    out["_n_test"] = len(test)
    out["_cells_test"] = len({(p["study"], p["distinction"], p["optype"], p["polarity"], p["subject"]) for p in test})
    out["_ranking"] = _ranking(w, test, interactions)
    return out


def _ranking(w, test, interactions):
    """Discovery proxy: across held-out (distinction, operation) combinations, does the model's predicted failure rate
    rank them as they actually fail? Spearman correlation, and the observed rate in the top quarter vs the rest."""
    cell = defaultdict(lambda: [0.0, 0, 0.0])
    for p in test:
        k = (p["distinction"], p["optype"], p["subject"])
        c = cell[k]
        c[0] += p["y"]
        c[1] += 1
        c[2] += predict(w, p, interactions)
    rows = [(c[2] / c[1], c[0] / c[1], c[1]) for c in cell.values() if c[1] >= 5]
    if len(rows) < 4:
        return None

    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for i, j in enumerate(o):
            r[j] = i
        return r
    a, b = rank([x[0] for x in rows]), rank([x[1] for x in rows])
    n = len(rows)
    ma, mb = sum(a) / n, sum(b) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    sp = cov / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    rows.sort(key=lambda x: -x[0])
    top = rows[:max(1, n // 4)]
    rest = rows[max(1, n // 4):]
    tw = lambda xs: sum(x[1] * x[2] for x in xs) / sum(x[2] for x in xs)  # noqa: E731
    return {"cells": n, "spearman": round(sp, 3), "top_quarter_failure": round(tw(top), 3),
            "rest_failure": round(tw(rest), 3)}


# ---------------------------------------------------------------------------------------------- the four levels

def split_levels(rows, seed=0) -> dict:
    rng = random.Random(seed)
    res = {}
    # memorization: random records
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    cut = len(idx) // 5
    test = set(idx[:cut])
    res["memorization (random records)"] = evaluate([rows[i] for i in idx if i not in test],
                                                    [rows[i] for i in test])
    # interpolation: whole items
    items = sorted({p["item"] for p in rows})
    rng.shuffle(items)
    held = set(items[:len(items) // 5])
    res["interpolation (unseen items, seen cells)"] = evaluate([p for p in rows if p["item"] not in held],
                                                               [p for p in rows if p["item"] in held])
    # structural: whole (distinction, operation type) combinations, each primitive seen elsewhere
    combos = sorted({(p["distinction"], p["optype"]) for p in rows})
    rng.shuffle(combos)
    held, seen_d, seen_o = set(), defaultdict(int), defaultdict(int)
    for d, o in combos:
        seen_d[d] += 1
        seen_o[o] += 1
    for d, o in combos:
        if len(held) >= len(combos) // 5:
            break
        if seen_d[d] > 1 and seen_o[o] > 1:
            held.add((d, o))
            seen_d[d] -= 1
            seen_o[o] -= 1
    res["structural (unseen combinations)"] = evaluate(
        [p for p in rows if (p["distinction"], p["optype"]) not in held],
        [p for p in rows if (p["distinction"], p["optype"]) in held])
    # new class: leave one study family out
    lofo = {}
    for fam in sorted({p["family"] for p in rows}):
        tr = [p for p in rows if p["family"] != fam]
        te = [p for p in rows if p["family"] == fam]
        if te and tr:
            lofo[fam] = evaluate(tr, te)
    res["new class (study family held out)"] = lofo
    return res


def retirement(rows) -> dict:
    """For each target model T and each 'retired' model R: train on the other current models (A), on A + R's data
    (historical), and on A + an equal number of records from another current model C (fresh). Test on T."""
    subjects = sorted({p["subject"] for p in rows})
    out = []
    for T in subjects:
        others = [s for s in subjects if s != T]
        for R in others:
            for C in others:
                if C == R:
                    continue
                A = [s for s in others if s not in (R, C)]
                base = [p for p in rows if p["subject"] in A]
                hist = [p for p in rows if p["subject"] == R]
                fresh_pool = [p for p in rows if p["subject"] == C]
                test = [p for p in rows if p["subject"] == T]
                if not test or not hist or not fresh_pool:
                    continue
                rng = random.Random(len(hist))
                k = min(len(hist), len(fresh_pool))
                hist_k, fresh_k = rng.sample(hist, k), rng.sample(fresh_pool, k)
                r = {"target": T, "retired": R, "fresh_from": C, "base_models": A, "records_added": k}
                for name, train in (("base", base), ("base + historical", base + hist_k),
                                    ("base + fresh", base + fresh_k)):
                    if not train:
                        r[name] = None
                        continue
                    w = fit(train)
                    ll = 0.0
                    for p in test:
                        q = min(1 - 1e-6, max(1e-6, predict(w, p)))
                        ll -= p["y"] * math.log(q) + (1 - p["y"]) * math.log(1 - q)
                    r[name] = round(ll / len(test), 4)
                out.append(r)
    return out


def run(path=CORPUS) -> dict:
    rows = load(path)
    res = {"records_used": len(rows), "items": len({p["item"] for p in rows}),
           "combinations": len({(p["distinction"], p["optype"]) for p in rows}),
           "subjects": sorted({p["subject"] for p in rows}), "levels": split_levels(rows),
           "retirement": retirement(rows)}
    return res


if __name__ == "__main__":
    r = run()
    out = os.path.join(HERE, "docs", "corpus-structure.json")
    json.dump(r, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != "retirement"}, indent=1)[:6000])
