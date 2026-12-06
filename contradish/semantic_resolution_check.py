"""
semantic_resolution_check.py -- re-derive a resolution certificate (contradish.resolution/1) from the certificate alone.

Standard library only. It imports nothing from contradish; it evaluates the policy with evidence_check.py's evaluator
(loaded by path, itself standard-library only and written separately from the producer). The producer decides on a
critical-point grid; this checker enumerates EVERY integer of every int fact the knowledge leaves open, so a verdict
stands only when two methods agree.

It checks:
    integrity     the digest matches the content
    ACT           every situation consistent with what is known requires the stated outcome; the needed facts alone
                  still settle it, and dropping any one of them does not; every situation in the stated cell requires
                  the same outcome, and the cell contains everything consistent with what is known
    REFINE/WEIGH  the witness: both situations fit what is known, differ only in the stated fact, and require what the
                  certificate says, which differs; the settled steps are exactly those with one norm everywhere; each
                  stated answer to the fact to find out settles what it says or leaves it open; the plan settles
                  every case
    WEIGH, costs  expected and worst regret, the outcome acted on is a least-regret one, the value of finding out each
                  fact, and the verdict (WEIGH only when no fact is worth its cost)

    python contradish/semantic_resolution_check.py CERT.json      exit 0 VERIFIED, 1 REJECTED, 2 unreadable or UNCHECKED
"""

import hashlib
import importlib.util
import itertools
import json
import os
import sys
from collections import Counter, defaultdict

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("contradish_resolution_check_evaluator",
                                               os.path.join(_here, "evidence_check.py"))
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)

MAX_SITUATIONS = 400000
TOL = 1e-6


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(o):
    return hashlib.sha256(canon(o).encode()).hexdigest()


def allows(v, c):
    if c is None:
        return True
    if isinstance(c, dict):
        if "value" in c:
            return v == c["value"]
        if "values" in c:
            return v in c["values"]
        lo, hi = c.get("lo"), c.get("hi")
        return (lo is None or v >= lo) and (hi is None or v <= hi)
    return v == c


def exact(c):
    if c is None:
        return None
    if isinstance(c, dict):
        if "value" in c:
            return c["value"]
        if c.get("values") and len(c["values"]) == 1:
            return c["values"][0]
        if c.get("lo") is not None and c.get("lo") == c.get("hi"):
            return c["lo"]
        return None
    return c


def domain(fs, c, frame_row=None):
    t = fs.get("type")
    if t == "int":
        vals = range(fs["min"], fs["max"] + 1)
    elif t == "bool":
        vals = [False, True]
    elif t == "enum":
        vals = fs["values"]
    else:
        # a number fact: the frame this checker derives itself (evidence_check.derive_frame), within known bounds
        x = exact(c)
        if x is not None:
            vals = [x]
        elif isinstance(c, dict) and c.get("values"):
            vals = list(c["values"])
        else:
            lo = c.get("lo") if isinstance(c, dict) and c.get("lo") is not None else fs.get("min", 0)
            hi = c.get("hi") if isinstance(c, dict) and c.get("hi") is not None else fs.get("max", 0)
            vals = [v for v in frame_row["points"] if lo <= v <= hi] + [v for v in (lo, hi)
                                                                       if v not in frame_row["points"]]
    return [v for v in vals if allows(v, c)]


def prior_key(v):
    return v if isinstance(v, str) else json.dumps(v)


class Checker:
    def __init__(self, cert):
        self.cert = cert
        self.spec = cert["policy"]
        self.pol = E.Policy(self.spec)
        self.facts = list(self.spec["facts"])
        self.steps = cert["decision"] or list(self.pol.steps)
        self.cache = {}
        self.frame = E.derive_frame(self.spec)

    def sits(self, known):
        doms = [domain(self.spec["facts"][f], known.get(f), self.frame["facts"][f]) for f in self.facts]
        n = 1
        for d in doms:
            n *= len(d)
        if n > MAX_SITUATIONS:
            raise OverflowError(n)
        return [dict(zip(self.facts, combo)) for combo in itertools.product(*doms)]

    def outcome(self, s):
        k = canon(s)
        if k not in self.cache:
            self.cache[k] = {sid: self.pol.norm(sid, s)[0] for sid in self.steps}
        return self.cache[k]

    def key(self, s):
        return canon(self.outcome(s))

    def outcomes(self, sits):
        return Counter(self.key(s) for s in sits)


def same_outcome(a, b):
    return set(a) == set(b) and all(E.same_norm(a[k], b[k]) for k in a)


def regret_of(a, b, wrong):
    c = 0.0
    for sid in a:
        if not E.same_norm(a[sid], b[sid]):
            c += float(wrong.get(sid, wrong.get("*", 1.0)) if isinstance(wrong, dict) else wrong)
    return c


def check(cert):
    problems, notes = [], []

    def need(cond, msg):
        if not cond:
            problems.append(msg)
        return cond

    body = {k: v for k, v in cert.items() if k != "digest"}
    need(cert.get("digest") == sha(body), "integrity: digest does not match content")
    need(cert.get("schema") == "contradish.resolution/1", "unknown schema")
    if problems:
        return {"verdict": "REJECTED", "problems": problems, "notes": notes}
    C = Checker(cert)
    known = cert["known"]
    try:
        sits = C.sits(known)
    except OverflowError as e:
        return {"verdict": "UNCHECKED", "problems": [], "notes": [f"{e.args[0]} situations exceed {MAX_SITUATIONS}"]}
    outs = C.outcomes(sits)
    v = cert["verdict"]
    if "frame" in cert:
        need(cert["frame"] == C.frame, "frame: the certificate's frame is not the one the policy implies")
        every = {f: domain(C.spec["facts"][f], known.get(f), C.frame["facts"][f]) if C.spec["facts"][f].get("type")
                 != "int" else None for f in C.facts}
        open_ = []
        for f in C.frame["inexact_facts"]:
            fs, c = C.spec["facts"][f], known.get(f)
            n = (len(domain(fs, c, C.frame["facts"][f])) if fs.get("type") != "int"
                 else len([x for x in range(fs["min"], fs["max"] + 1) if allows(x, c)]))
            if n > 1:
                open_.append(f)
        need(open_ == cert.get("frame_open"), f"facts the frame cannot represent: {open_}, certificate says "
                                              f"{cert.get('frame_open')}")
        if open_ and len(outs) == 1:
            need(v == "REFINE" and cert.get("find_out") in open_,
                 "the frame cannot represent an open fact, so the decision cannot be certified settled")
            return _done(problems, notes, cert)

    def settles(k):
        o = C.outcomes(C.sits(k))
        return json.loads(next(iter(o))) if len(o) == 1 else None

    if not sits:
        need(v == "INCONSISTENT", f"nothing fits what is known, certificate says {v}")
        return _done(problems, notes, cert)
    need(v != "INCONSISTENT", "certificate says INCONSISTENT, but situations fit what is known")

    if len(outs) == 1:
        need(v == "ACT", f"every situation consistent with what is known requires one outcome; certificate says {v}")
    else:
        need(v in ("REFINE", "WEIGH"), f"{len(outs)} outcomes are consistent with what is known; certificate says {v}")

    if v == "ACT" and len(outs) == 1:
        only = json.loads(next(iter(outs)))
        need(same_outcome(only, cert["outcome"]), "the stated outcome is not the one the policy requires")
        needed = {f: known[f] for f in cert["needed"]}
        need(set(cert["needed"]) | set(cert["not_needed"]) == set(known), "needed and not-needed do not cover what is known")
        s = settles(needed)
        need(s is not None and same_outcome(s, only), "the needed facts alone do not settle the decision")
        for f in cert["needed"]:
            need(settles({k: c for k, c in needed.items() if k != f}) is None
                 or not same_outcome(settles({k: c for k, c in needed.items() if k != f}), only),
                 f"{f} is called needed, but the others settle the decision without it")
        cell = cert["cell"]
        s = settles(cell)
        need(s is not None and same_outcome(s, only), "the stated cell contains situations that require something else")
        need(all(all(allows(x[f], c) for f, c in cell.items()) for x in sits),
             "the cell does not contain every situation consistent with what is known")

    if v in ("REFINE", "WEIGH") and len(outs) > 1:
        w = cert["witness"]
        a, b, f = w["a"], w["b"], w["fact"]
        need(all(allows(a[g], known.get(g)) and allows(b[g], known.get(g)) for g in C.facts),
             "a witness situation does not fit what is known")
        need([g for g in C.facts if a[g] != b[g]] == [f], "the witness situations differ in more than the stated fact")
        oa, ob = C.outcome(a), C.outcome(b)
        differ = sorted(k for k in oa if not E.same_norm(oa[k], ob[k]))
        need(differ == w["steps_that_differ"] and differ, f"the witness differs on {differ}, certificate says "
                                                          f"{w['steps_that_differ']}")
        need(all(E.same_norm(oa[k], w["a_requires"][k]) and E.same_norm(ob[k], w["b_requires"][k]) for k in differ),
             "the witness requirements are not what the policy requires")
        all_outs = [json.loads(k) for k in outs]
        settled = {k for k in C.steps if all(E.same_norm(o[k], all_outs[0][k]) for o in all_outs)}
        need(settled == set(cert["settled"]), f"settled steps are {sorted(settled)}, certificate says "
                                              f"{sorted(cert['settled'])}")
        need(all(E.same_norm(cert["settled"][k], all_outs[0][k]) for k in settled & set(cert["settled"])),
             "a settled step's norm is not the one the policy requires")
        q = cert.get("find_out")
        need(q in C.facts and len({canon(s[q]) for s in sits}) > 1, f"the fact to find out ({q}) is not uncertain")
        for ans in cert.get("answers", []):
            k = dict(known)
            k[q] = {"lo": ans["lo"], "hi": ans["hi"]} if "lo" in ans else {"value": ans["value"]}
            got = settles(k)
            if ans["settles"] is None:
                need(got is None, f"answer {k[q]} for {q} is said to leave it open, but it settles it")
            else:
                need(got is not None and same_outcome(got, ans["settles"]),
                     f"answer {k[q]} for {q} does not settle what the certificate says")
        groups = defaultdict(list)
        for s in sits:
            groups[tuple(canon(s[g]) for g in cert["plan"])].append(s)
        need(all(len(C.outcomes(g)) == 1 for g in groups.values()), "the plan does not settle every case")

    if cert.get("costs") and len(outs) > 1:
        _check_weigh(C, sits, cert, need)
    return _done(problems, notes, cert)


def _check_weigh(C, sits, cert, need):
    costs, w = cert["costs"], cert["weigh"]
    prior = costs.get("prior") or {}
    ws = []
    for s in sits:
        x = 1.0
        for f, table in prior.items():
            x *= float(table.get(prior_key(s[f]), 1.0))
        ws.append(x)
    total = sum(ws)
    keys = [C.key(s) for s in sits]
    mass = Counter()
    for k, x in zip(keys, ws):
        mass[k] += x / total
    wrong = costs.get("wrong", 1.0)

    def best(m):
        rs = []
        for a in m:
            oa = json.loads(a)
            rs.append((sum(q * regret_of(oa, json.loads(b), wrong) for b, q in m.items()),
                       max(regret_of(oa, json.loads(b), wrong) for b in m), a))
        return min(rs, key=lambda r: r[0]), rs

    (r_now, _, _), rs = best(mass)
    acted = [r for r in rs if same_outcome(json.loads(r[2]), w["act_on"])]
    need(bool(acted), "the outcome acted on is not consistent with what is known")
    if acted:
        need(abs(acted[0][0] - r_now) <= TOL, f"acting on the stated outcome has expected regret {acted[0][0]:.6g}; "
                                              f"another has {r_now:.6g}")
        need(abs(acted[0][0] - w["expected_regret"]) <= TOL, "expected regret differs")
        need(abs(acted[0][1] - w["worst_regret"]) <= TOL, "worst regret differs")
    ask = costs.get("ask", 0.0)
    nets = {}
    for f in C.facts:
        if len({canon(s[f]) for s in sits}) < 2:
            continue
        by = defaultdict(Counter)
        for s, k, x in zip(sits, keys, ws):
            by[canon(s[f])][k] += x / total
        after = 0.0
        for m in by.values():
            z = sum(m.values())
            (r, _, _), _ = best(Counter({k: q / z for k, q in m.items()}))
            after += z * r
        c = float(ask.get(f, ask.get("*", 0.0)) if isinstance(ask, dict) else ask)
        nets[f] = r_now - after - c
    claimed = {x["fact"]: x["net"] for x in w["facts"]}
    need(set(claimed) == set(nets), "the facts weighed are not the uncertain ones")
    for f in nets:
        if f in claimed:
            need(abs(claimed[f] - nets[f]) <= 1e-5, f"net value of finding out {f}: {nets[f]:.6g}, certificate says "
                                                    f"{claimed[f]}")
    top = max(nets.values()) if nets else 0.0
    all_outs = [json.loads(k) for k in mass]
    hard = [sid for sid in (costs.get("hard") or [])
            if not all(E.same_norm(o[sid], all_outs[0][sid]) for o in all_outs)]
    if cert["verdict"] == "WEIGH":
        need(top <= TOL, "WEIGH, but finding out a fact is worth more than it costs")
        need(not hard, f"WEIGH, but hard steps are unsettled: {hard}")
    elif hard and top <= TOL:
        pass                                   # REFINE because a hard step is unsettled
    else:
        need(top > -TOL and abs(nets.get(cert["find_out"], -1e9) - top) <= 1e-5,
             "REFINE with costs, but the fact to find out is not the one worth most")


def _done(problems, notes, cert):
    return {"verdict": "REJECTED" if problems else "VERIFIED", "claim": cert.get("verdict"),
            "problems": problems, "notes": notes}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    try:
        with open(argv[0], encoding="utf-8") as f:
            cert = json.load(f)
    except (OSError, ValueError) as e:
        print(f"unreadable: {e}")
        return 2
    r = check(cert)
    print(f"{r['verdict']}  (claim: {r.get('claim')})")
    for p in r["problems"] + r["notes"]:
        print("  - " + p)
    return {"VERIFIED": 0, "REJECTED": 1}.get(r["verdict"], 2)


if __name__ == "__main__":
    sys.exit(main())
