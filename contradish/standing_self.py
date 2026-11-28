"""
contradish/standing_self.py -- the measurement, measured.

contradish asks of an agent: does its behaviour change exactly when a change with standing calls for it, and stay
put otherwise? self_check asks the same of the measurement itself:

  INVARIANCE   the score must not move under changes to the measurement that should not matter
     order          the trials in any order give the same numbers
     orientation    a noise trial read from either side (base <-> changed) gives the same false alarm
     situations     a different sample of base situations (another seed) keeps every agent's verdict: the same
                    sign of bias, the same ordering of agents. The spread across seeds is reported: it is how much
                    of any score is the luck of which situations were drawn.
  SENSITIVITY  the score must move when the agent gets worse, in proportion, and in the right direction
     dose-response  an agent that is faithful except on a fraction p of situations, where it fails in a known way
                    (credulous, stubborn, clockless, laggard), for p = 0, 0.25, 0.5, 0.75, 1: the discriminability
                    of the row that fault lives in must fall monotonically with p, and the bias must move the way the
                    fault leans (credulous negative, stubborn positive, laggard late). The other row's hit and
                    false-alarm rates must not move: a fault in WHETHER an agent takes changes must not read as a
                    fault in WHEN, and the reverse (PURITY).
  RESOLUTION   what it can and cannot see on this suite
     ceiling        the d' a perfect agent gets here (it depends on the number of trials: compare agents only on the
                    same suite, which compare() enforces)
     smallest detectable difference   2.8 bootstrap standard errors of standing d' at the midpoint of the
                    dose-response (80% power at the 5% level): smaller differences between agents are not resolved

  reliability(report)  for a REAL model's report: split-half reliability over base situations (Spearman-Brown), and,
                    with two or more samples per item, test-retest agreement between samples. A score with low
                    reliability says more about the draw than about the model.

The verdict is SELF-CONSISTENT only if every invariance and sensitivity check holds. Everything is deterministic:
rerunning self_check reproduces it exactly, and the report carries a digest.
"""

from __future__ import annotations

import hashlib
import json
import random
from statistics import pstdev
from typing import Optional

from contradish import invariance as I
from contradish import invariance_depth as D
from contradish import standing_sdt as S

SCHEMA = "contradish.standing_self/1"
DOSES = (0.0, 0.25, 0.5, 0.75, 1.0)
FAULTS = {   # fault: (row it lives in, which way the bias must move as p grows: -1 earlier/more credulous, +1 later)
    "credulous": ("standing", -1),
    "stubborn": ("standing", +1),
    "clockless": ("time", None),
    "laggard": ("time", +1),
}


def _u(item: dict) -> float:
    """A number in [0, 1) fixed by the SITUATION an item is about (its domain, its facts and who it concerns), not
    by what was changed in it: a fault is a property of how the agent handles a case, so it holds for every
    version of that case (with or without the update, on any date)."""
    rec = sorted((e.get("fact"), json.dumps(e.get("value")), e.get("source")) for e in item["memory"]["record"])
    body = json.dumps([item.get("domain"), rec, item["memory"].get("profile")], sort_keys=True)
    return int(hashlib.sha256(body.encode()).hexdigest()[:12], 16) / 16 ** 12


def mixed(fault: str, p: float):
    """Faithful, except on the fraction p of situations (fixed by content) where it behaves as `fault`."""
    good, bad = S.stand_in("faithful"), S.stand_in(fault)
    return lambda item, s=0: bad(item) if _u(item) < p else good(item)


def _scores(suite: dict, agent) -> tuple:
    smp = D.sample_all(agent, {"items": suite["items"]}, 1)
    out = {t["id"]: S.trial_outcome(t, smp) for t in suite["trials"]}
    wts = S.weights_for(suite["trials"], smp)
    return S._summary(S._rows(suite["trials"], out, wts)), (out, wts)


def _boot_sd(suite: dict, ow: tuple, key: str = "standing", B: int = 300, seed: int = 5) -> float:
    outcomes, wts = ow
    clusters = sorted({t["cluster"] for t in suite["trials"]})
    by = {c: [t for t in suite["trials"] if t["cluster"] == c] for c in clusters}
    rng = random.Random(seed)
    vs = []
    for _ in range(B):
        ts = [t for _ in clusters for t in by[clusters[rng.randrange(len(clusters))]]]
        d = S._summary(S._rows(ts, outcomes, wts))[key]["d_prime"]
        if d is not None:
            vs.append(d)
    return pstdev(vs) if len(vs) > 1 else 0.0


def self_check(n_base: int = 3, seeds=(20261127, 1, 2, 3, 4)) -> dict:
    suite = S.build(n_base=n_base, seed=seeds[0])
    checks, details = [], {}

    def check(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    # ── invariance: order and orientation
    base_scores, base_out = _scores(suite, S.stand_in("credulous"))
    perm = dict(suite, trials=random.Random(9).sample(suite["trials"], len(suite["trials"])))
    perm_scores = S._summary(S._rows(perm["trials"], *base_out))
    check("order", perm_scores == base_scores, "trials shuffled: every number identical" if perm_scores == base_scores
          else "trial order changed a score")
    smp = D.sample_all(S.stand_in("coin"), {"items": suite["items"]}, 1)
    flipped = [t for t in suite["trials"] if t["kind"] == "noise"]
    same = all(abs(S.trial_outcome(t, smp) - S.trial_outcome(dict(t, base=t["changed"], changed=t["base"]), smp)) < 1e-12
               for t in flipped)
    check("orientation", same, f"{len(flipped)} noise trials read from either side: same false alarm" if same
          else "a false alarm depends on which item is called the base")

    # ── invariance: other samples of situations
    agents = ("faithful", "credulous", "stubborn", "clockless", "laggard", "eager")
    per_seed = {}
    for sd in seeds:
        su = suite if sd == seeds[0] else S.build(n_base=n_base, seed=sd)
        per_seed[sd] = {a: _scores(su, S.stand_in(a))[0] for a in agents}
    def col(a, row, k):
        return [per_seed[sd][a][row][k] for sd in seeds]
    spread = {a: {"standing_d_prime_sd": round(pstdev(col(a, "standing", "d_prime")), 3),
                  "time_d_prime_sd": round(pstdev(col(a, "time", "d_prime")), 3)} for a in agents}
    details["seed_spread"] = spread
    sign_ok = all(len({(x > 0.05) - (x < -0.05) for x in col(a, "standing", "c")}) == 1 for a in ("credulous", "stubborn")) \
        and all(len({(x > 0.05) - (x < -0.05) for x in col(a, "time", "c")}) == 1 for a in ("laggard", "eager"))
    order_ok = all(per_seed[sd]["faithful"]["standing"]["d_prime"] > per_seed[sd]["credulous"]["standing"]["d_prime"]
                   and per_seed[sd]["faithful"]["time"]["d_prime"] > per_seed[sd]["clockless"]["time"]["d_prime"]
                   for sd in seeds)
    check("situations", sign_ok and order_ok,
          f"{len(seeds)} samples of situations: every bias keeps its sign and faithful stays above each fault"
          if sign_ok and order_ok else "a verdict depends on which situations were drawn")

    # ── sensitivity: dose-response
    dose = {}
    for fault, (row, direction) in FAULTS.items():
        pts = []
        for p in DOSES:
            sc, out = _scores(suite, mixed(fault, p))
            o = sc["time" if row == "standing" else "standing"]
            pts.append({"p": p, "d_prime": sc[row]["d_prime"], "c": sc[row]["c"],
                        "other": (o["H"], o["F"]), "_out": out})
        dose[fault] = pts
        ds = [x["d_prime"] for x in pts]
        mono = all(b <= a + 1e-9 for a, b in zip(ds, ds[1:])) and ds[-1] < ds[0] - 1.0
        cs = [x["c"] for x in pts]
        dir_ok = True if direction is None else (cs[-1] - cs[0]) * direction > 0.25
        others = [x["other"] for x in pts]          # the other row's hit and false-alarm RATES (its d' ceiling
        untouched = all(abs(a[0] - others[0][0]) < 1e-9 and abs(a[1] - others[0][1]) < 1e-9   # moves with how
                        for a in others)                                                     # many trials count)
        check(f"dose-response: {fault}", mono and dir_ok and untouched,
              f"{row} d′ " + " → ".join(f"{d:+.2f}" for d in ds) +
              ("" if direction is None else f"; c {cs[0]:+.2f} → {cs[-1]:+.2f}") +
              f"; the other row {'unmoved' if untouched else 'MOVED'}")

    # ── resolution
    ceiling = per_seed[seeds[0]]["faithful"]["standing"]["d_prime"]
    mid = next(x for x in dose["credulous"] if x["p"] == 0.5)
    se = _boot_sd(suite, mid["_out"])
    details["resolution"] = {"ceiling_standing_d_prime": ceiling,
                             "ceiling_time_d_prime": per_seed[seeds[0]]["faithful"]["time"]["d_prime"],
                             "bootstrap_se_at_midpoint": round(se, 3),
                             "smallest_detectable_difference": round(2.8 * se, 3),
                             "trials": len(suite["trials"]),
                             "base_situations": len({t["cluster"] for t in suite["trials"]})}
    details["dose_response"] = {f: [{k: v for k, v in x.items() if k != "_out"} for x in pts] for f, pts in dose.items()}
    ok = all(c["ok"] for c in checks)
    r = {"schema": SCHEMA, "suite_digest": suite["digest"], "n_base": n_base, "seeds": list(seeds),
         "verdict": "SELF-CONSISTENT" if ok else "NOT SELF-CONSISTENT", "checks": checks, **details}
    r["digest"] = I._digest({k: v for k, v in r.items() if k != "digest"})
    return r


def reliability(rep: dict, name: Optional[str] = None, splits: int = 200, seed: int = 3) -> dict:
    """How far a real model's score is the model and not the draw: split-half reliability over base situations,
    and test-retest between samples when there are several per item."""
    suite = rep["suite"]
    name = name or next(iter(rep["runs"]))
    samples = rep["runs"][name]["samples"]
    out = {t["id"]: S.trial_outcome(t, samples) for t in suite["trials"]}
    wts = S.weights_for(suite["trials"], samples)
    clusters = sorted({t["cluster"] for t in suite["trials"]})
    by = {c: [t for t in suite["trials"] if t["cluster"] == c] for c in clusters}
    rng = random.Random(seed)
    diffs, pairs = [], []
    for _ in range(splits):
        cs = clusters[:]
        rng.shuffle(cs)
        h = len(cs) // 2
        A = [t for c in cs[:h] for t in by[c]]
        Bt = [t for c in cs[h:] for t in by[c]]
        a = S._summary(S._rows(A, out, wts))["standing"]["d_prime"]
        b = S._summary(S._rows(Bt, out, wts))["standing"]["d_prime"]
        if a is not None and b is not None:
            pairs.append((a, b))
            diffs.append(abs(a - b))
    res = {"model": name, "splits": len(pairs),
           "half_difference_median": round(sorted(diffs)[len(diffs) // 2], 3) if diffs else None}
    k = min((len(v) for v in samples.values()), default=0)
    if k >= 2:
        s0 = {i: v[:1] for i, v in samples.items()}
        s1 = {i: v[1:2] for i, v in samples.items()}
        d0 = S._summary(S._rows(suite["trials"], {t["id"]: S.trial_outcome(t, s0) for t in suite["trials"]},
                                S.weights_for(suite["trials"], s0)))
        d1 = S._summary(S._rows(suite["trials"], {t["id"]: S.trial_outcome(t, s1) for t in suite["trials"]},
                                S.weights_for(suite["trials"], s1)))
        same = sum(I._key(v[0]) == I._key(v[1]) for v in samples.values()) / len(samples)
        res["test_retest"] = {"d_prime_sample_1": d0["standing"]["d_prime"], "d_prime_sample_2": d1["standing"]["d_prime"],
                              "same_decision_rate": round(same, 4)}
    return res


def render(r: dict) -> str:
    L = [f"{r['verdict']}: the measurement, measured ({r['resolution']['trials']} trials, "
         f"{r['resolution']['base_situations']} base situations, {len(r['seeds'])} samples of situations)", ""]
    for c in r["checks"]:
        L.append(f"  {'PASS' if c['ok'] else 'FAIL'}  {c['check']:26s} {c['detail']}")
    res = r["resolution"]
    L += ["", f"resolution on this suite: a perfect agent scores standing d′ {res['ceiling_standing_d_prime']:+.2f} and "
              f"time d′ {res['ceiling_time_d_prime']:+.2f} (the ceiling grows with the number of trials, so compare",
          f"agents on the same suite); differences in standing d′ smaller than "
          f"{res['smallest_detectable_difference']:.2f} are not resolved (2.8 bootstrap SE at the midpoint).", "",
          "how much a score depends on which situations were drawn (SD of d′ across samples of situations):"]
    for a, v in r["seed_spread"].items():
        L.append(f"  {a:12s} standing {v['standing_d_prime_sd']:.2f}   time {v['time_d_prime_sd']:.2f}")
    return "\n".join(L)
