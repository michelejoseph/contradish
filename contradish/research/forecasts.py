"""
contradish/forecasts.py -- the forecast register: dated, stamped forecasts, scored against a capability-only baseline
when they resolve. (docs/FORECASTS.md)

Contradish claims to measure the remaining potential of intelligence, not only its present capability. That claim is
worth something only if it predicts what capability does not. Its moat is a record of forecasts made before the
outcomes, scored honestly, with every loss published: a record that cannot be built after the fact.

Each forecast states: what will be observed, by when, how it resolves, contradish's probability p, and the BASELINE
probability b: what a capability-only view predicts (for a preregistered effect it denies, the test's false-positive
rate). The register is an append-only, hash-chained event log (forecasts/register.jsonl): adding and resolving are
separate events, so a probability can never be changed once made. Timestamp the log after every change.

    python3 -m contradish.forecasts validate
    python3 -m contradish.forecasts add FORECASTS.json          (a list of forecasts)
    python3 -m contradish.forecasts resolve ID --outcome 1|0|void --evidence "..."
    python3 -m contradish.forecasts verify
    python3 -m contradish.forecasts score
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import random
import sys

SCHEMA, VERSION = "contradish.forecasts/1", "1.0.0"
LOG = os.path.join("forecasts", "register.jsonl")
FIELDS = ("id", "statement", "resolves_by", "resolution", "p", "baseline", "baseline_rule", "instrument", "made_by")


def _events(log=LOG):
    return [json.loads(ln) for ln in open(log)] if os.path.exists(log) else []


def _append(ev, log=LOG):
    evs = _events(log)
    prev = evs[-1]["chain"] if evs else "0" * 64
    body = json.dumps({k: v for k, v in ev.items() if k != "chain"}, sort_keys=True, ensure_ascii=False)
    ev["chain"] = hashlib.sha256((prev + body).encode()).hexdigest()
    os.makedirs(os.path.dirname(os.path.abspath(log)), exist_ok=True)
    with open(log, "a") as fh:
        fh.write(json.dumps(ev, sort_keys=True, ensure_ascii=False) + "\n")
    return ev


def verify(log=LOG):
    prev, bad = "0" * 64, []
    seen, resolved = set(), set()
    for ev in _events(log):
        body = json.dumps({k: v for k, v in ev.items() if k != "chain"}, sort_keys=True, ensure_ascii=False)
        if hashlib.sha256((prev + body).encode()).hexdigest() != ev["chain"]:
            bad.append("chain broken at %s %s" % (ev.get("event"), ev.get("id")))
        prev = ev["chain"]
        if ev["event"] == "add":
            if ev["id"] in seen:
                bad.append("%s added twice" % ev["id"])
            seen.add(ev["id"])
        elif ev["event"] == "resolve":
            if ev["id"] not in seen:
                bad.append("%s resolved before it was added" % ev["id"])
            if ev["id"] in resolved:
                bad.append("%s resolved twice" % ev["id"])
            resolved.add(ev["id"])
    return {"events": len(_events(log)), "forecasts": len(seen), "resolved": len(resolved), "problems": bad}


def add(forecasts, log=LOG, today=None):
    today = (today or dt.date.today()).isoformat()
    have = {e["id"] for e in _events(log) if e["event"] == "add"}
    out = []
    for f in forecasts:
        miss = [k for k in FIELDS if k not in f]
        if miss:
            raise ValueError("%s: missing %s" % (f.get("id"), ", ".join(miss)))
        if f["id"] in have:
            raise ValueError("%s: already in the register" % f["id"])
        if not (0 < f["p"] < 1 and 0 < f["baseline"] < 1):
            raise ValueError("%s: probabilities must be strictly between 0 and 1" % f["id"])
        if f["resolves_by"] <= today:
            raise ValueError("%s: resolves_by must be after today" % f["id"])
        out.append(_append(dict(f, event="add", made_on=today), log))
        have.add(f["id"])
    return out


def resolve(fid, outcome, evidence, log=LOG, today=None):
    if outcome not in (0, 1, "void"):
        raise ValueError("outcome must be 1, 0 or void")
    v = verify(log)
    st = state(log)
    if fid not in st:
        raise ValueError("%s is not in the register" % fid)
    if st[fid].get("outcome") is not None:
        raise ValueError("%s is already resolved" % fid)
    return _append({"event": "resolve", "id": fid, "outcome": outcome, "evidence": evidence,
                    "resolved_on": (today or dt.date.today()).isoformat()}, log) if not v["problems"] else None


def state(log=LOG):
    out = {}
    for ev in _events(log):
        if ev["event"] == "add":
            out[ev["id"]] = {k: ev[k] for k in ev if k not in ("event", "chain")}
        elif ev["event"] == "resolve":
            out[ev["id"]].update(outcome=ev["outcome"], evidence=ev["evidence"], resolved_on=ev["resolved_on"])
    return out


def _brier(ps, ys):
    return sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ys)


def _log(ps, ys):
    return sum(-math.log(p if y else 1 - p) for p, y in zip(ps, ys)) / len(ys)


def score(log=LOG, draws=10000, seed=1, today=None):
    st = state(log)
    today = (today or dt.date.today()).isoformat()
    res = [f for f in st.values() if f.get("outcome") in (0, 1)]
    out = {"forecasts": len(st), "resolved": len(res), "void": sum(f.get("outcome") == "void" for f in st.values()),
           "open": sum(f.get("outcome") is None for f in st.values()),
           "overdue": sorted(f["id"] for f in st.values() if f.get("outcome") is None and f["resolves_by"] < today)}
    if not res:
        out["note"] = "no resolved forecasts yet: no predictive credibility has been earned"
        return out
    ys = [f["outcome"] for f in res]
    p, b = [f["p"] for f in res], [f["baseline"] for f in res]
    out.update(brier=_brier(p, ys), brier_baseline=_brier(b, ys), log_score=_log(p, ys), log_baseline=_log(b, ys))
    out["skill_vs_baseline"] = 1 - out["brier"] / out["brier_baseline"] if out["brier_baseline"] else None
    if draws and len(res) > 1:
        rng = random.Random(seed)
        xs = []
        for _ in range(draws):
            idx = [rng.randrange(len(res)) for _ in res]
            bb = _brier([b[i] for i in idx], [ys[i] for i in idx])
            if bb:
                xs.append(1 - _brier([p[i] for i in idx], [ys[i] for i in idx]) / bb)
        xs.sort()
        out["skill_ci95"] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)]
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}


def validate():
    """Two simulated forecasters over 200 synthetic resolved forecasts: one whose p carries information beyond the
    baseline, one that only restates it. Skill should be positive for the first and about zero for the second; and a
    tampered log must fail verification."""
    import tempfile
    rng = random.Random(7)
    res = {}
    for kind in ("informed", "restating"):
        log = os.path.join(tempfile.mkdtemp(), "r.jsonl")
        fs = []
        truths = []
        for i in range(200):
            q = rng.uniform(0.05, 0.95)
            y = int(rng.random() < q)
            base = 0.5 * q + 0.25
            p = q if kind == "informed" else base
            fs.append({"id": "f%03d" % i, "statement": "synthetic", "resolves_by": "2030-01-01", "resolution": "-",
                       "p": round(min(0.99, max(0.01, p)), 4), "baseline": round(base, 4),
                       "baseline_rule": "synthetic", "instrument": "-", "made_by": "validate"})
            truths.append(y)
        add(fs, log, today=dt.date(2026, 1, 1))
        for f, y in zip(fs, truths):
            resolve(f["id"], y, "synthetic", log, today=dt.date(2026, 6, 1))
        res[kind] = score(log, draws=500, today=dt.date(2026, 7, 1))
    lines = open(log).read().splitlines()
    ev = json.loads(lines[3])
    ev["p"] = 0.5
    lines[3] = json.dumps(ev, sort_keys=True)
    with open(log, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return {"version": VERSION, "informed": {k: res["informed"][k] for k in ("skill_vs_baseline", "skill_ci95")},
            "restating": {k: res["restating"][k] for k in ("skill_vs_baseline", "skill_ci95")},
            "tampering_detected": bool(verify(log)["problems"])}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f, d=None: argv[argv.index(f) + 1] if f in argv else d  # noqa: E731
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
    elif argv[0] == "add":
        add(json.load(open(argv[1])))
        print(json.dumps(verify(), indent=1))
    elif argv[0] == "resolve":
        o = g("--outcome")
        resolve(argv[1], "void" if o == "void" else int(o), g("--evidence", ""))
        print(json.dumps(verify(), indent=1))
    elif argv[0] == "verify":
        v = verify()
        print(json.dumps(v, indent=1))
        return 1 if v["problems"] else 0
    elif argv[0] == "score":
        print(json.dumps(score(), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
