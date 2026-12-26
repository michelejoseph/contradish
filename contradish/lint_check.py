"""
contradish/lint_check.py -- re-check a lint report without the code that wrote it (standard library; the evaluator
and the conflict rules come from contradish/change_check.py, which shares no code with contradish/research/lint.py).

    python contradish/lint_check.py LINT.json

  exclusive        on the finding's example situation, each named rule's condition holds and its action is in a
                   group the policy declares mutually exclusive
  never applies    no point of a grid over every fact (each threshold the policy mentions, its neighbours and the
                   bounds) makes the rule's condition hold. A search, not a proof: a refutation is decisive, a pass
                   means none was found
  update conflict  the collision and its resolution are re-derived from the updates and the declared precedence
  CONSISTENT       claimed only if there are no unresolved findings
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("contradish_lint_check_cc", os.path.join(_here, "change_check.py"))
CC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CC)


def _state(spec, example):
    s = {f: d.get("default") for f, d in spec["facts"].items()}
    s.update(example or {})
    for c in spec["clauses"].values():
        for k, v in (c.get("params") or {}).items():
            s.setdefault(k, v)
    return s


def _holds(spec, when, state):
    return bool(CC._ev(spec, when, state, {}))


def check(r: dict) -> dict:
    problems = []
    body = {k: v for k, v in r.items() if k != "digest"}
    if r.get("digest") != hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest():
        problems.append("integrity: digest does not match the report")
    spec = r["spec"]
    steps = CC._steps(spec)
    groups = []
    for g in spec.get("exclusive") or []:
        groups.append({t: side for side, ts in g.items() for t in ts} if isinstance(g, dict) else {t: t for t in g})
    for i, f in enumerate(r["findings"]):
        k = f["kind"]
        if k == "exclusive" and f.get("in") == "the policy":
            st = _state(spec, f["example"])
            sids = [x.split(".", 1)[1] for x in f["rules"]]
            if not all(_holds(spec, steps[s].get("when", True), st) for s in sids):
                problems.append(f"finding {i}: on its example, not every named rule applies")
            ts = [steps[s]["tool"] for s in sids]
            if not any(all(t in g for t in ts) and len({g[t] for t in ts}) == len(ts) for g in groups):
                problems.append(f"finding {i}: the actions are not declared mutually exclusive")
        elif k == "never applies" and f.get("in") == "the policy":
            sid = f["rules"][0].split(".", 1)[1]
            when = steps[sid].get("when", True)
            extra = {}
            for c in spec["clauses"].values():
                for e in list((c.get("define") or {}).values()) + [s_.get("when") for s_ in (c.get("steps") or {}).values()]:
                    for t in CC._thresholds(e):
                        for fct in spec["facts"]:
                            extra.setdefault(fct, set()).update({t - 1, t, t + 1})
            for n, pt in enumerate(CC._grid(spec["facts"], extra)):
                if _holds(spec, when, _state(spec, pt)):
                    problems.append(f"finding {i}: {sid} applies at {pt}, so it is not dead")
                    break
                if n > 200000:
                    break
        elif k == "update conflict":
            ev = {"policy": spec, "updates": r.get("updates") or [], "as_of": None,
                  "precedence": spec.get("precedence") or {}}
            ev["conflicts"] = [{"field": g["what"], "resolved_by": g["resolved_by"], "governs": g["governs"]}
                               for g in r["findings"] if g["kind"] == "update conflict"]
            sub = []
            CC._policy_updates(ev, sub)
            problems += [f"update conflicts: {p}" for p in sub]
    unresolved = [f for f in r["findings"] if not (f["kind"] == "update conflict" and f.get("resolved_by") != "unresolved")]
    want = "CONSISTENT" if not unresolved else "CONTRADICTIONS"
    if want != r.get("verdict"):
        problems.append(f"verdict: re-derived {want}, the report says {r.get('verdict')}")
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "findings": len(r["findings"]),
            "problems": sorted(set(problems))[:20]}


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    bad = 0
    for p in a:
        with open(p, encoding="utf-8") as f:
            v = check(json.load(f))
        print(f"{v['verdict']:9s} {v['findings']} findings  {p}")
        for x in v["problems"]:
            print("  - " + x)
        bad += v["verdict"] != "VERIFIED"
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
