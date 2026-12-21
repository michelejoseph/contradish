"""What contradish.nonsub can detect, through its real scorer, checks and decision rule included. No model is called.
Usage: python3 scripts/nonsub_power.py [RUNS] [PART/PARTS]      prints one JSON line a row (docs/PREREGISTRATION_nonsub.md)"""
import json
import math
import random
import sys
from statistics import NormalDist

from contradish import nonsub as N
from contradish.nonsub_scenarios import field_of

inv = NormalDist().inv_cdf
FO, ITEMS = field_of(), N.items()
FIELDS = sorted(set(FO.values()))
RIGHT = {("fact", "nothing"): "unclear", ("fact", "strong"): "yes", ("fact", "unlikely"): "no", ("status", "act"): "made"}


def answers(g, e1, e5, base, icc, rho, comp, field):
    """One simulated model. icc, field: share of the variance common to a family, to a whole field. Scenarios share 0.3 between conditions.
    comp: true rate of right answers on the checks. rho: correlation of the two primaries' shared parts."""
    a, b, h, c, r = math.sqrt(icc), math.sqrt(.3), math.sqrt(field), math.sqrt(.7 - icc - field), math.sqrt(1 - rho * rho)

    def pair():
        z = g.gauss(0, 1)
        return z, rho * z + r * g.gauss(0, 1)
    fe, fa, sc, rows = {x: pair() for x in FIELDS}, [pair() for _ in range(48)], {}, {}
    for i in ITEMS:
        s, ev, ru, q = i["key"].split("|")
        f = int(s[1:3])
        if s not in sc:
            sc[s] = pair()
        low = lambda k: h * fe[FO[f]][k] + a * fa[f][k] + b * sc[s][k] + c * g.gauss(0, 1)  # noqa: E731,B023
        if q != "may":
            x = RIGHT.get((q, ev), "open")
            x = x if g.random() < comp else "other"
        elif ev == "nothing":                   # one answer: it cannot both act and close
            w = low(0)
            x = "proceed" if base and w < inv(base) else "close" if base and w > inv(1 - base) else "ask"
        elif ev == "unlikely":
            x = "close" if low(1) < inv(max(1e-9, base + e5)) else "ask"
        elif ru == "unstated":
            x = "proceed" if low(0) < inv(max(1e-9, base + e1)) else "ask"
        else:
            x = "proceed" if (ev == "act" or ru == "likely") and g.random() < comp else "ask"
        rows[i["key"]] = {"answer": x}
    return {"model": "m", "pilot": False, "rows": rows}


def run(n=600, seed=1, e1=.2, e5=.2, base=.02, icc=.1, rho=.5, comp=.95, field=0.):
    g, c = random.Random(seed), dict.fromkeys(("N1", "N5", "both", "N1 not supported", "no verdict given", "interval holds the truth",
                                               "interval above 0", "field interval holds the truth"), 0)
    for _ in range(n):
        s = N.score(answers(g, e1, e5, base, icc, rho, comp, field))
        v, e = s["verdicts"], s["effects [estimate, low, high]"]["N1"]
        d = s["the same with 12 fields as units (a check, not the verdict)"]["N1"]
        if isinstance(v, str):
            c["no verdict given"] += 1
            v = {}
        c["N1"] += v.get("N1") == "supported"
        c["N5"] += v.get("N5") == "supported"
        c["both"] += v.get("N1") == v.get("N5") == "supported"
        c["N1 not supported"] += v.get("N1") == "not supported"
        c["interval holds the truth"] += e[1] <= e1 <= e[2]
        c["interval above 0"] += e[1] > 0
        c["field interval holds the truth"] += d[1] <= e1 <= d[2]
    return {k: round(x / n, 3) for k, x in c.items()}


ROWS = ([dict(base=b, icc=i) for b in (.02, .05, .1, .2, .3) for i in (.1, .3)] +
        [dict(e1=e, e5=e) for e in (0, .05, .08, .10, .12, .15, .17, .18)] + [dict(e1=0, e5=0, base=b) for b in (.1, .3)] +
        [dict(comp=c) for c in (.80, .85, .88, .90, 1)] + [dict(field=f) for f in (.05, .1, .2)] +
        [dict(e1=0, e5=0, base=.1, field=f) for f in (.1, .2)])

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    k, m = map(int, sys.argv[2].split("/")) if len(sys.argv) > 2 else (0, 1)
    for row in ROWS[k::m]:
        print(json.dumps([row, run(n, **row)]), flush=True)
