"""
contradish/propagation.py -- the measured law of correctability across chains of transformations: the chance that a
step loses a consequential distinction is set by how much the step REWRITES the representation, not by its position in
the chain. (docs/PROPAGATION.md; formal/propagation.py)

Data: the permission study's repeated-compression arm (results/permission/*.json): each case's transcript compressed
to a 60-word note, the note compressed again, and again (three steps, plain and slot variants), a fixed reader
answering a consequential question after each step. Kinds the preregistered ceiling check excluded (approve, scope) are
left out. For every twin and step:

    was, now     whether the reader answered correctly before the step (the ceiling read for step 1) and after it
    d            REWRITE MAGNITUDE of the step: 1 - word-level similarity (difflib) between input and output

Model:
    hazard       P(a present distinction is lost at a step) = logistic(a + b d)
    noise        P(an answer missing before the step is correct after it) = rho (reader noise and lucky
                 rephrasing; information itself cannot return inside the chain: formal/propagation.py P1)
    prediction   q_k = q_(k-1) (1 - hazard(d_k)) + (1 - q_(k-1)) rho, item by item, from the ceiling read

Test: leave one model out. Fit on two models, predict the third model's retention after each step, given only its
ceiling reads and the rewrite magnitudes of its steps. Compare with a step-count model (constant hazard, same fit) and
with a geometric model fitted to the held-out model's own first step.

    python3 -m contradish.propagation          (scores the recorded runs; EXPLORATORY: the pattern was seen first)
    python3 -m contradish.propagation replicate results/permission/NAME-repair.json ...   (the preregistered test)
"""
from __future__ import annotations

import difflib
import json
import math
import os
import sys

MODELS = ("haiku", "sonnet", "opus")
EXCLUDE = ("approve", "scope")


def sim(a, b):
    return difflib.SequenceMatcher(None, (a or "").split(), (b or "").split()).ratio()


FROZEN = {"b": 1.778, "rho": 0.244}   # fitted on the three recorded runs, 2026-12-20; frozen for the replication


def items(root="results/permission", paths=None):
    from contradish import permission as P
    out = []
    if paths is None:
        paths = [os.path.join(root, "%s.json" % m) for m in MODELS]
    for path in paths:
        if not os.path.exists(path):
            continue
        st = json.load(open(path))
        m = (st.get("model") or path).split(":")[-1]
        m = next((x for x in MODELS if x in m), m)
        repaired = bool(st.get("repaired"))
        cases = P.generate(st["seed"], st["per_kind"], tuple(st.get("kinds") or P.KINDS), repaired)
        for c in cases:
            if c["kind"] in EXCLUDE and not repaired:
                continue
            ceil = st["rows"].get("%s|ceiling" % c["id"])
            for v in P.VARIANTS:
                rows = [st["rows"].get("%s|deep|%s|%d" % (c["id"], v, k)) for k in range(1, P.DEPTH + 1)]
                if not ceil or None in rows:
                    continue
                for t in range(2):
                    src = P.transcript(c["sessions"][t])
                    texts = [src] + [r["notes"][t] for r in rows]
                    states = [ceil["classes"][t] == "correct"] + [r["classes"][t] == "correct" for r in rows]
                    ds = [1 - sim(texts[k], texts[k + 1]) for k in range(len(rows))]
                    out.append({"model": m, "variant": v, "kind": c["kind"], "states": states, "d": ds})
    return out


def steps(its):
    return [(it["d"][k], it["states"][k], it["states"][k + 1]) for it in its for k in range(len(it["d"]))]


def _sig(x):
    return 1 / (1 + math.exp(-x))


def fit(its, use_d=True, iters=200):
    """Logistic hazard on steps that start present; rho from steps that start missing."""
    st = [(d, now) for d, was, now in steps(its) if was]
    a, b = 0.0, 0.0
    for _ in range(iters):                       # Newton's method
        ga = gb = haa = hab = hbb = 0.0
        for d, now in st:
            x = d if use_d else 0.0
            p = _sig(a + b * x)
            y = 0.0 if now else 1.0              # 1 = lost
            ga += y - p
            gb += (y - p) * x
            w = p * (1 - p)
            haa += w
            hab += w * x
            hbb += w * x * x
        if not use_d:
            a += ga / haa if haa else 0
            continue
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        a += (hbb * ga - hab * gb) / det
        b += (haa * gb - hab * ga) / det
    miss = [now for d, was, now in steps(its) if not was]
    rho = sum(miss) / len(miss) if miss else 0.0
    return {"a": a, "b": b if use_d else 0.0, "rho": rho}


def predict(its, par):
    """Predicted retention after each step, item by item from the ceiling read."""
    n = len(its[0]["d"])
    tot = [0.0] * n
    for it in its:
        q = 1.0 if it["states"][0] else 0.0
        for k in range(n):
            h = _sig(par["a"] + par["b"] * it["d"][k])
            q = q * (1 - h) + (1 - q) * par["rho"]
            tot[k] += q
    return [x / len(its) for x in tot]


def observed(its):
    n = len(its[0]["d"])
    return [sum(it["states"][k + 1] for it in its) / len(its) for k in range(n)]


def loglik(its, par):
    s = 0.0
    for d, was, now in steps(its):
        if was:
            h = min(1 - 1e-9, max(1e-9, _sig(par["a"] + par["b"] * d)))
            s += math.log(h if not now else 1 - h)
        else:
            r = min(1 - 1e-9, max(1e-9, par["rho"]))
            s += math.log(r if now else 1 - r)
    return s


def calibrate(cell, par):
    """Keep the rewrite slope b and noise rho from other models; choose the intercept so the predicted retention after
    the FIRST step matches this cell's observed value (bisection). Later steps are then predicted."""
    target = observed(cell)[0]
    lo, hi = -12.0, 12.0
    for _ in range(80):
        mid = (lo + hi) / 2
        p1 = predict(cell, dict(par, a=mid))[0]
        lo, hi = (mid, hi) if p1 > target else (lo, mid)
    return dict(par, a=(lo + hi) / 2)


def evaluate(its):
    res = {"cells": [], "summary": {}}
    errs = {"rewrite": [], "step-count": [], "own-geometric": []}
    later = {"rewrite-calibrated": [], "own-geometric": []}
    ll = {"rewrite": 0.0, "step-count": 0.0}
    for held in MODELS:
        train = [it for it in its if it["model"] != held]
        test = [it for it in its if it["model"] == held]
        if not train or not test:
            continue
        pr, pc = fit(train, True), fit(train, False)
        ll["rewrite"] += loglik(test, pr)
        ll["step-count"] += loglik(test, pc)
        for v in ("plain", "slot"):
            cell = [it for it in test if it["variant"] == v]
            obs = observed(cell)
            p_r, p_c = predict(cell, pr), predict(cell, pc)
            own = fit([dict(it, d=it["d"][:1], states=it["states"][:2]) for it in cell], False)
            own = dict(own, rho=pr["rho"])
            own = calibrate(cell, dict(own, b=0.0))
            p_o = predict(cell, own)
            p_rc = predict(cell, calibrate(cell, pr))
            res["cells"].append({"model": held, "variant": v, "observed": [round(x, 3) for x in obs],
                                 "rewrite_law": [round(x, 3) for x in p_r], "step_count": [round(x, 3) for x in p_c],
                                 "own_geometric": [round(x, 3) for x in p_o],
                                 "rewrite_calibrated": [round(x, 3) for x in p_rc],
                                 "mean_rewrite": [round(sum(it["d"][k] for it in cell) / len(cell), 3)
                                                  for k in range(len(cell[0]["d"]))]})
            for k in range(len(obs)):
                errs["rewrite"].append(abs(p_r[k] - obs[k]))
                errs["step-count"].append(abs(p_c[k] - obs[k]))
                errs["own-geometric"].append(abs(p_o[k] - obs[k]))
                if k >= 1:
                    later["rewrite-calibrated"].append(abs(p_rc[k] - obs[k]))
                    later["own-geometric"].append(abs(p_o[k] - obs[k]))
    full = fit(its, True)
    res["summary"] = {"mean_abs_error": {k: round(sum(v) / len(v), 4) for k, v in errs.items() if v},
                      "later_steps_after_calibrating_on_step_1": {k: round(sum(v) / len(v), 4)
                                                                  for k, v in later.items() if v},
                      "held_out_loglik": {k: round(v, 1) for k, v in ll.items()},
                      "fitted_all": {k: round(v, 3) for k, v in full.items()},
                      "hazard_at_rewrite": {"%.1f" % d: round(_sig(full["a"] + full["b"] * d), 3)
                                            for d in (0.1, 0.3, 0.5, 0.9)},
                      "steps": len(steps(its)), "items": len(its)}
    return res


def replicate(its):
    """The preregistered test (docs/PREREGISTRATION_propagation.md): frozen slope and noise; intercept calibrated on each
    cell's first step; predict the later steps; compare with a constant hazard calibrated the same way."""
    out, e_r, e_g = [], [], []
    for m in sorted({it["model"] for it in its}):
        for v in sorted({it["variant"] for it in its}):
            cell = [it for it in its if it["model"] == m and it["variant"] == v]
            if not cell:
                continue
            obs = observed(cell)
            pr = predict(cell, calibrate(cell, {"a": 0.0, "b": FROZEN["b"], "rho": FROZEN["rho"]}))
            pg = predict(cell, calibrate(cell, {"a": 0.0, "b": 0.0, "rho": FROZEN["rho"]}))
            for k in range(1, len(obs)):
                e_r.append(abs(pr[k] - obs[k]))
                e_g.append(abs(pg[k] - obs[k]))
            out.append({"model": m, "variant": v, "observed": [round(x, 3) for x in obs],
                        "rewrite_law": [round(x, 3) for x in pr], "constant_hazard": [round(x, 3) for x in pg]})
    lost = [(d, not now) for d, was, now in steps(its) if was]
    lo = [y for d, y in lost if d <= 0.3]
    hi = [y for d, y in lost if d >= 0.6]
    return {"cells": out, "mae_rewrite_law": round(sum(e_r) / len(e_r), 4) if e_r else None,
            "mae_constant_hazard": round(sum(e_g) / len(e_g), 4) if e_g else None,
            "loss_rate_low_rewrite": round(sum(lo) / len(lo), 3) if lo else None,
            "loss_rate_high_rewrite": round(sum(hi) / len(hi), 3) if hi else None}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "replicate":
        its = items(paths=argv[1:])
        print(json.dumps(replicate(its), indent=1))
        return 0
    its = items()
    if not its:
        print("no recorded repeated-compression runs found under results/permission/")
        return 1
    print(json.dumps(evaluate(its), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
