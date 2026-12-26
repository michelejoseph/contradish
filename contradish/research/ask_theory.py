"""
The necessary-questions theorem, checked on every decision function of small worlds (docs/ASK.md).

For open questions q1..qk with finite answer sets and ANY decision function f of their answers, with N the questions
ask.analyze() calls necessary:
  T1  ACT exactly when f is constant (no answer changes the decision);
  T2  N is sufficient: fixing the answers to N fixes the decision;
  T3  a set of questions is sufficient exactly when it contains N (so N is the unique smallest);
  T4  each preview is right: what f does once one necessary question is answered.

Two shortcuts are run on the same functions as controls:
  every_open   ask every open question the decision reads: always sufficient, but asks more than needed
  one_at_a_time  from the current best guess, flip one answer at a time and ask about those that change the decision
               (the usual what-if probe): asks less, and is not sufficient when answers matter only together
"""
from __future__ import annotations

import itertools

from contradish import ask as A

SHAPES = [((2, 2), 4), ((2, 3), 3), ((2, 2, 2), 3), ((3, 3), 2), ((2, 2, 2, 2), 2)]


def _sufficient(f, doms, idx):
    groups = {}
    for p, v in f.items():
        groups.setdefault(tuple(p[i] for i in idx), set()).add(v)
    return all(len(s) == 1 for s in groups.values())


def check() -> dict:
    counts = {"functions": 0, "T1": 0, "T2": 0, "T3": 0, "T4": 0}
    fails = []
    ctl = {"every_open_asks_more": 0, "one_at_a_time_insufficient": 0, "witness": None}
    for sizes, outs in SHAPES:
        names = [f"q{i + 1}" for i in range(len(sizes))]
        doms = [list(range(s)) for s in sizes]
        points = list(itertools.product(*doms))
        for values in itertools.product(range(outs), repeat=len(points)):
            f = dict(zip(points, values))
            counts["functions"] += 1
            qs = [{"id": n, "answers": d} for n, d in zip(names, doms)]
            r = A.analyze(lambda x: f[tuple(x[n] for n in names)], {}, qs)
            const = len(set(values)) == 1
            counts["T1"] += 1
            if (r["verdict"] == "ACT") != const:
                fails.append(("T1", sizes, values))
                continue
            nec = [] if const else [names.index(n) for n in r["necessary"]]
            counts["T2"] += 1
            if not _sufficient(f, doms, nec):
                fails.append(("T2", sizes, values))
            for k in range(len(names) + 1):
                for sub in itertools.combinations(range(len(names)), k):
                    counts["T3"] += 1
                    if _sufficient(f, doms, list(sub)) != (set(nec) <= set(sub)):
                        fails.append(("T3", sizes, values, sub))
            for n, prev in (r.get("preview") or {}).items():
                i = names.index(n)
                for p in prev:
                    counts["T4"] += 1
                    got = {v for pt, v in f.items() if pt[i] == p["answer"]}
                    if (p["decision"] is not None) != (len(got) == 1) or (len(got) == 1 and p["decision"] not in got):
                        fails.append(("T4", sizes, values, n))
            if not const:
                if len(nec) < len(names):
                    ctl["every_open_asks_more"] += 1
                guess = points[0]
                probe = [i for i in range(len(names)) if any(f[guess[:i] + (j,) + guess[i + 1:]] != f[guess]
                                                             for j in doms[i])]
                if not _sufficient(f, doms, probe):
                    ctl["one_at_a_time_insufficient"] += 1
                    if ctl["witness"] is None and len(names) == 2 and sizes == (2, 2):
                        ctl["witness"] = {"decisions": {str(k): v for k, v in f.items()}, "probe_asks":
                                          [names[i] for i in probe], "necessary": [names[i] for i in nec]}
    return {"verdict": "HOLDS" if not fails else "FAILS", "checks": counts, "failures": fails[:10], "control": ctl}


def render(r: dict) -> str:
    c, ctl = r["checks"], r["control"]
    L = ["contradish ask theory: the necessary questions, on every decision function of small worlds", "",
         f"  {c['functions']:,} decision functions over 2 to 4 open questions",
         f"  T1 acts exactly when no answer changes the decision   {c['T1']:>8,} checks",
         f"  T2 the necessary questions decide it                  {c['T2']:>8,} checks",
         f"  T3 sufficient exactly when it contains them           {c['T3']:>8,} checks",
         f"  T4 what each answer would do                          {c['T4']:>8,} checks", "",
         "  controls, on the same functions:",
         f"    ask every open question it reads: asks more than needed for {ctl['every_open_asks_more']:,} of them",
         f"    flip one answer at a time from the current guess: not enough to decide for "
         f"{ctl['one_at_a_time_insufficient']:,} of them"]
    w = ctl.get("witness")
    if w:
        L.append(f"      e.g. decisions {w['decisions']}: the probe asks {w['probe_asks'] or 'nothing'}, "
                 f"but {w['necessary']} are needed")
    L += ["", f"  verdict: {r['verdict']}"]
    return "\n".join(L)


if __name__ == "__main__":
    print(render(check()))
