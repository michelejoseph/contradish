"""
contradish/diversity.py -- how many independent intelligences are three models? (docs/DIVERSITY.md)

Independent minds are worth more than their number only if their errors do not coincide. This measures, from runs
contradish already has, how correlated the errors of claude-haiku-5-5, claude-sonnet-5-5 and claude-opus-5-5 are on
the same items, and their EFFECTIVE NUMBER

    n_eff = n / (1 + (n - 1) * rho)        rho = mean pairwise correlation of error indicators (phi)

Items: every compressed read where all three models were tested on the same item, in the retention study (pair x twin
x arm), the salience study (case x context) and the permission study (case x arm x twin, completed rows only).
Exclusions: items whose ceiling read (the reader on the full transcript) failed in any run, and permission kinds that
failed the preregistered ceiling check (approve, scope). Two estimates:
    raw        phi over all items in a study
    by kind    phi computed within each kind and averaged (weighted by items), so that kinds which are hard for every
               model (consent, say) do not count as shared blind spots by themselves
Confounds that remain and push rho UP: one reader (Haiku) read every model's notes; items share difficulty within a
kind. So n_eff here is a lower bound on how independent the models are as compressors, not an exact value.

    python3 -m contradish.diversity
"""
from __future__ import annotations

import json
import os
import random
import sys

MODELS = ("haiku", "sonnet", "opus")


def _load(path):
    return json.load(open(path)) if os.path.exists(path) else None


def items_retention(root="results/retention"):
    runs = {m: _load(os.path.join(root, "%s-1.2.json" % m)) for m in MODELS}
    if not all(runs.values()):
        return {}
    bad = set()
    for st in runs.values():
        for k, v in st["rows"].items():
            if v["arm"] == "ceiling" and v["answer"] != v["gold"]:
                bad.add((v["pair"], v["twin"]))
    out = {}
    keys = set.intersection(*[set(k for k, v in st["rows"].items() if v["arm"] != "ceiling") for st in runs.values()])
    for k in keys:
        v0 = runs["haiku"]["rows"][k]
        if (v0["pair"], v0["twin"]) in bad:
            continue
        out[k] = {"cluster": v0["pair"], "kind": v0["kind"],
                  "err": {m: runs[m]["rows"][k]["answer"] != runs[m]["rows"][k]["gold"] for m in MODELS}}
    return out


def items_salience(root="results/salience"):
    runs = {m: _load(os.path.join(root, "%s.json" % m)) for m in MODELS}
    if not all(runs.values()):
        return {}
    keys = set.intersection(*[set(st["rows"]) for st in runs.values()])
    return {k: {"cluster": k.split("|")[0], "kind": k.split("-")[0],
                "err": {m: not runs[m]["rows"][k]["retained"] for m in MODELS}} for k in keys}


def items_permission(root="results/permission"):
    runs = {m: _load(os.path.join(root, "%s.json" % m)) for m in MODELS}
    if not all(runs.values()):
        return {}
    bad_kinds = {"approve", "scope"}
    bad = set()
    for st in runs.values():
        for k, v in st["rows"].items():
            if k.endswith("|ceiling"):
                for t, c in enumerate(v["classes"]):
                    if c != "correct":
                        bad.add((k.split("|")[0], t))
    keys = set.intersection(*[set(k for k in st["rows"] if not k.endswith("|ceiling")) for st in runs.values()])
    out = {}
    for k in keys:
        cid = k.split("|")[0]
        kind = cid.split("-")[0]
        if kind in bad_kinds:
            continue
        for t in (0, 1):
            if (cid, t) in bad:
                continue
            out["%s|%d" % (k, t)] = {"cluster": cid, "kind": kind,
                                    "err": {m: runs[m]["rows"][k]["classes"][t] != "correct" for m in MODELS}}
    return out


def _phi(xs, ys):
    n = len(xs)
    if not n:
        return None
    a = sum(1 for x, y in zip(xs, ys) if x and y)
    px, py = sum(xs) / n, sum(ys) / n
    den = (px * (1 - px) * py * (1 - py)) ** 0.5
    return None if not den else (a / n - px * py) / den


def pair_stats(items):
    out = {}
    v = list(items.values())
    for i, a in enumerate(MODELS):
        for b in MODELS[i + 1:]:
            xa = [u["err"][a] for u in v]
            xb = [u["err"][b] for u in v]
            n = len(v)
            pa, pb = sum(xa) / n, sum(xb) / n
            both = sum(1 for x, y in zip(xa, xb) if x and y) / n
            out["%s-%s" % (a, b)] = {"phi": _phi(xa, xb),
                                     "both_wrong_over_independent": both / (pa * pb) if pa * pb else None,
                                     "p_b_wrong_given_a_wrong": both / pa if pa else None}
    return out


def mean_phi(items, by_kind=False):
    if not by_kind:
        ps = [s["phi"] for s in pair_stats(items).values() if s["phi"] is not None]
        return sum(ps) / len(ps) if ps else None
    kinds = {}
    for k, u in items.items():
        kinds.setdefault(u["kind"], {})[k] = u
    num = den = 0.0
    for its in kinds.values():
        ps = [s["phi"] for s in pair_stats(its).values() if s["phi"] is not None]
        if ps:
            num += len(its) * sum(ps) / len(ps)
            den += len(its)
    return num / den if den else None


def n_eff(rho, n=len(MODELS)):
    return None if rho is None else n / (1 + (n - 1) * rho)


def summarize(items, draws=2000, seed=1):
    if not items:
        return None
    clusters = {}
    for k, u in items.items():
        clusters.setdefault(u["cluster"], {})[k] = u
    keys = list(clusters)
    res = {"items": len(items), "error_rate": {m: round(sum(u["err"][m] for u in items.values()) / len(items), 3)
                                              for m in MODELS},
           "pairs": {p: {k: (round(x, 3) if x is not None else None) for k, x in s.items()}
                     for p, s in pair_stats(items).items()}}
    for label, bk in (("raw", False), ("by_kind", True)):
        rho = mean_phi(items, bk)
        rng = random.Random(seed)
        bs = []
        for _ in range(draws):
            smp = {}
            for j, c in enumerate(rng.choice(keys) for _ in keys):
                for k, u in clusters[c].items():
                    smp["%s#%d" % (k, j)] = u
            r = mean_phi(smp, bk)
            if r is not None:
                bs.append(r)
        bs.sort()
        ci = [bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]] if bs else None
        res[label] = {"rho": None if rho is None else round(rho, 3), "rho_ci95": ci and [round(x, 3) for x in ci],
                      "n_eff": None if rho is None else round(n_eff(rho), 2),
                      "n_eff_ci95": ci and [round(n_eff(ci[1]), 2), round(n_eff(ci[0]), 2)]}
    return res


def main(argv=None):
    out = {"retention": summarize(items_retention()), "salience": summarize(items_salience()),
           "permission": summarize(items_permission())}
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
