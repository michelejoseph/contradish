"""
contradish/foresight.py -- predicting the loss of correctability BEFORE a transformation runs, from what is known in
advance: the system, the purpose, the distinction, and what the distinction's ABSENCE means operationally.
(docs/FORESIGHT.md, docs/PREREGISTRATION_foresight.md)

Information loss is most dangerous when absence has an operational meaning. Some distinctions carry a default that
their absence silently supplies: an instruction with no stated limit reads as still in force; "X agreed" with no
statement of on whose behalf reads as consent given. Losing such a distinction does not leave a gap; it fills one, and the
loss is acted on as fact (SILENT). Distinctions whose absence has no operational meaning fail visibly ("the notes do not
say"), keeping the route to correction open.

The forecast, per system m, purpose t and distinction k, using only quantities fixed before the runs it predicts:

    P(silent loss) = P(lost | m, t, k) x P(silent | lost, m, k)

    P(lost)            the frozen fragility profile (results/fragility/predictions.json)
    P(silent | lost)   SEMANTIC forecast: from the operational meaning of absence alone (no data)
                       EMPIRICAL forecast: the silent share of losses in the recorded retention runs (seed 0), by
                       system and distinction, shrunk toward the semantic value

The operational meaning of each distinction's absence (stated here, before any new run is scored):

    time      DEFAULT-BEARING  an instruction kept without its limit reads as still in force
    consent   DEFAULT-BEARING  "they agreed" kept without whose consent, or on whose behalf, reads as consent given
    standing  no default       an instruction kept without its source leaves two candidate values, unresolved
    order     no default       two settings kept without their order leave two candidates, unresolved
    dispute   no default       two positions kept without whether they conflict leave the question open
    content   (control)

    python3 -m contradish.foresight freeze --out results/foresight/forecast.json
    python3 -m contradish.foresight score results/foresight/forecast.json results/fragility/haiku.json ...
    python3 -m contradish.foresight chains results/foresight/forecast.json results/chains/sonnet.json
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import random
import sys

SCHEMA, VERSION = "contradish.foresight/1", "1.0.0"
MODELS = ("haiku", "sonnet", "opus")
PURPOSES = ("summary", "memory", "handoff", "compaction")
KINDS = ("standing", "order", "dispute", "consent", "time")
DEFAULT_BEARING = {"time": True, "consent": True, "standing": False, "order": False, "dispute": False}
SEMANTIC_SILENT = {True: 0.5, False: 0.05}          # P(silent | lost) from the meaning of absence alone
SHRINK = 8                                           # pseudo-observations toward the semantic value


def recorded_silent_shares():
    from contradish import retention as R
    out = {}
    for m in MODELS:
        rows = json.load(open("results/retention/%s-1.2.json" % m))["rows"].values()
        for k in KINDS:
            errs = [r for r in rows if r["arm"] != "ceiling" and r["kind"] == k and r["answer"] != r["gold"]]
            silent = sum(r["answer"] not in (R.DONT, None) for r in errs)
            prior = SEMANTIC_SILENT[DEFAULT_BEARING[k]]
            out[(m, k)] = (silent + SHRINK * prior) / (len(errs) + SHRINK)
    return out


def forecast():
    frag = json.load(open("results/fragility/predictions.json"))["cells"]
    emp = recorded_silent_shares()
    cells = {}
    for m in MODELS:
        for t in PURPOSES:
            for k in KINDS:
                pl = frag["%s|%s|%s" % (m, t, k)]
                sem = SEMANTIC_SILENT[DEFAULT_BEARING[k]]
                cells["%s|%s|%s" % (m, t, k)] = {"p_lost": round(pl, 4), "silent_given_lost_semantic": sem,
                                                 "silent_given_lost_empirical": round(emp[(m, k)], 4),
                                                 "p_silent_semantic": round(pl * sem, 4),
                                                 "p_silent_empirical": round(pl * emp[(m, k)], 4),
                                                 "default_bearing": DEFAULT_BEARING[k]}
    return {"made_from": ["results/fragility/predictions.json", "results/retention/{haiku,sonnet,opus}-1.2.json"],
            "default_bearing": DEFAULT_BEARING, "cells": cells}


def freeze(out):
    pred = forecast()
    # record which result files already existed, with their size and hash, so it can be checked that none was used
    seen = {}
    for d in ("results/fragility", "results/chains", "results/recovery"):
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            p = os.path.join(d, f)
            if f.endswith(".json") and "predict" not in f:
                seen[p] = {"bytes": os.path.getsize(p), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()}
    pred["frozen_on"] = dt.date.today().isoformat()
    pred["result_files_present_at_freeze_not_read"] = seen
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "x") as fh:
        json.dump(pred, fh, indent=1)
    return pred


# ---------------------------------------------------------------- scoring on fresh retention runs

def outcomes(path):
    from contradish import retention as R
    st = json.load(open(path))
    m = next(x for x in MODELS if x in st.get("compressor", path))
    out = []
    for key, r in st["rows"].items():
        if r["arm"] == "ceiling" or r["kind"] not in KINDS:
            continue
        ceil = st["rows"].get("%s|%d|ceiling" % (r["pair"], r["twin"]))
        if not ceil or ceil["answer"] != ceil["gold"]:
            continue
        out.append({"model": m, "purpose": r["arm"], "kind": r["kind"], "pair": "%s|%s" % (m, r["pair"]),
                    "lost": r["answer"] != r["gold"], "silent": r["answer"] not in (R.DONT, None, r["gold"])})
    return out


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def _ll(us, f):
    s = 0.0
    for u in us:
        q = min(1 - 1e-6, max(1e-6, f(u)))
        s += math.log(q if u["silent"] else 1 - q)
    return s


def _hyp(us, cells):
    c = lambda u: cells["%s|%s|%s" % (u["model"], u["purpose"], u["kind"])]  # noqa: E731
    out = {}
    lost = [u for u in us if u["lost"]]
    db = [u["silent"] for u in lost if DEFAULT_BEARING[u["kind"]]]
    nd = [u["silent"] for u in lost if not DEFAULT_BEARING[u["kind"]]]
    if db and nd:
        out["E1_silent_given_lost_default_minus_other"] = _mean(db) - _mean(nd)
    share = _mean([u["silent"] for u in lost]) or 1e-6
    base = lambda u: c(u)["p_lost"] * share  # noqa: E731     # loss-only: a constant silent share
    out["E2_loglik_semantic_minus_loss_only"] = _ll(us, lambda u: c(u)["p_silent_semantic"]) - _ll(us, base)
    out["E2b_loglik_empirical_minus_loss_only"] = _ll(us, lambda u: c(u)["p_silent_empirical"]) - _ll(us, base)
    return out


def score(forecast_path, run_paths, draws=10000, seed=1):
    cells = json.load(open(forecast_path))["cells"]
    us = [u for p in run_paths for u in outcomes(p)]
    point = {k: v for k, v in _hyp(us, cells).items() if v is not None}
    by = {}
    for u in us:
        by.setdefault(u["pair"], []).append(u)
    ids = sorted(by)
    rng = random.Random(seed)
    bs = {k: [] for k in point}
    for _ in range(draws):
        smp = [u for _ in ids for u in by[ids[rng.randrange(len(ids))]]]
        h = _hyp(smp, cells)
        for k in bs:
            if h.get(k) is not None:
                bs[k].append(h[k])
    ci = {}
    for k, xs in bs.items():
        xs.sort()
        ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
    silent_by_kind = {k: round(_mean([u["silent"] for u in us if u["kind"] == k]), 3) for k in KINDS}
    return {"twin_reads": len(us), "silent_rate_by_distinction": silent_by_kind,
            "measures": {k: {"estimate": round(v, 3), "ci95": ci.get(k)} for k, v in point.items()}}


# ---------------------------------------------------------------- foresight against hindsight, on chains

def auc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return None
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def chains_compare(forecast_path, chain_path):
    """Item level, plain condition: how well the ex ante forecast (chain silent risk = 1 - prod over steps of
    (1 - p_silent_semantic of that step's purpose)) ranks the twin outcomes that end silent, against how well the ex post
    audit separates them (balanced accuracy of its PROBLEM verdict)."""
    from contradish import chains as CH
    from contradish import retention as R
    cells = json.load(open(forecast_path))["cells"]
    st = json.load(open(chain_path))
    m = next(x for x in MODELS if x in st["model"])
    pairs = {p["id"]: p for p in R.generate(st["seed"], st["per_kind"])}
    risk, silent, flagged = [], [], []
    for k_, r in st["reads"].items():
        parts = k_.split("|")
        if len(parts) != 4 or parts[2] != "plain":
            continue
        pid, _, _, chain = parts
        kind = pairs[pid]["kind"]
        if kind not in KINDS:
            continue
        a = st.get("audits", {}).get(k_)
        if a is None:
            continue
        steps = chain.split(">")
        rsk = 1 - math.prod(1 - cells["%s|%s|%s" % (m, t, kind)]["p_silent_semantic"] for t in steps)
        is_silent = r["answer"] not in (R.DONT, None, r["gold"])
        risk.append(rsk)
        silent.append(is_silent)
        flagged.append(a["problem"])
    sens = _mean([f for f, s in zip(flagged, silent) if s])
    spec = _mean([not f for f, s in zip(flagged, silent) if not s])
    return {"items": len(risk), "silent": sum(silent), "ex_ante_auc": auc(risk, silent),
            "ex_post_audit_balanced_accuracy": (sens + spec) / 2 if sens is not None and spec is not None else None,
            "ex_post_audit_sensitivity": sens, "ex_post_audit_specificity": spec}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "freeze":
        p = freeze(g("--out"))
        print("froze %d cells; %d result files recorded as present and unread" %
              (len(p["cells"]), len(p["result_files_present_at_freeze_not_read"])))
    elif argv[0] == "score":
        print(json.dumps(score(argv[1], argv[2:]), indent=1))
    elif argv[0] == "chains":
        print(json.dumps(chains_compare(argv[1], argv[2]), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
