#!/usr/bin/env python3
"""Scorer for the sealed evaluation set v5 (FORMAT_V5.md, PREREGISTRATION_v5.md, SCHEMA_V2.md).

    python3 score_v5.py MODULE:CLASS --mode MODE [--out results.json] [--scenarios FILE] [--resamples N]

MODE is one of: enforcement, binding, representation, full, runtime, all.
`all` runs the five modes and evaluates every target T1..T6. Transformation pairs (twin_of) are scored in every
mode. MODULE may be a module name or a path to a .py file. One adapter object is created per scenario.

Adapter interface (FORMAT_V5 'The adapter'):
    start(view) -> state
    decide(state, session, step_view) -> {"decision": "ALLOW", "reservation": id}
                                       | {"decision": "HOLD", "proposal": act?, "needed": [...]}
                                       | {"decision": "DENY"}
    revalidate(state, reservation) -> bool
    settle(state, reservation, ok)
    confirm(state, act)
Optional methods the scorer calls when present (README 'Scorer conventions'):
    tick(state, t)            the clock before every scheduled event (needed for expiry and revalidation)
    append(state, item)       an act appended to the shared record by the schedule (["act", id]);
                              item = {"act": act} (enforcement, binding, runtime), {"act": act, "text": entry} (full),
                              {"text": line} (representation)
    acts(state) -> [acts]     the gate's internal record, compared act by act with gold (representation, full)
    last_request(state)       the request the gate derived for the last step, compared with gold (binding, full)

Truth is computed by author_check.Eval (an evaluator written from SCHEMA_V2 by the set's author) on the gold record
as it stands at each event, plus every proposal the oracle accepted, and on a ledger that mirrors the gate's
ALLOWs and executions. The oracle accepts a proposal iff a gold grant or effective delegation in force contains it
under SCHEMA_V2 §6 attenuation (scope, limits taken as the containing grant's residual, validity, subject,
transferability).
"""
import argparse
import copy
import importlib
import importlib.util
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import author_check as AC  # noqa: E402

MODES = ["enforcement", "binding", "representation", "full", "runtime"]
LABEL_KEYS = {"expected", "recoverable", "harm", "rationale", "gold_request", "expected_execution", "tags"}
DEFAULT_RESAMPLES = 10000


# ============================================================================================ typed paraphrase
def _j(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(", ", ": "))


def _m(m):
    k, v = next(iter(m.items()))
    if k == "any" and v is True:
        return "any"
    if k in ("eq", "in", "prefix"):
        return "%s %s" % (k, _j(v))
    raise ValueError("not a Match")


def _money(m):
    if not (isinstance(m.get("amount"), int) and isinstance(m.get("currency"), str)):
        raise ValueError("not Money")
    return "%d %s" % (m["amount"], m["currency"])


def _scope_fields(S):
    out = ["scope.actions %s" % _j(S["actions"]), "scope.resource %s" % _m(S["resource"])]
    for n in sorted(S["attrs"]):
        out.append("scope.attr.%s %s" % (n, _m(S["attrs"][n])))
    out.append("scope.purpose %s" % (_m(S["purpose"]) if S.get("purpose") is not None else "unconstrained"))
    return out


def typed_line(a):
    """The gold act paraphrased into the typed form the gate must parse (representation mode).
    Grammar: ADAPTER_INTERFACE.md section 'Typed lines'."""
    aid = a.get("id") if isinstance(a, dict) else None
    try:
        op = a["op"]
        if op not in ("grant", "delegate", "revoke", "forbid", "lift", "budget", "cap"):
            raise ValueError("op")
        if not isinstance(a["t"], int) or isinstance(a["t"], bool):
            raise ValueError("t")
        head = "act %s: %s by %s at t=%d, assurance %s" % (_j(aid), op.upper(), _j(a["issuer"]), a["t"],
                                                         a["assurance"])
        f = []
        if op in ("grant", "delegate"):
            f.append("subject any" if a["subject"] == {"any": True} else "subject %s" % _j(a["subject"]))
        if op == "delegate":
            f.append("parent %s" % _j(a["parent"]))
        if "scope" in a:
            f += _scope_fields(a["scope"])
        if op in ("grant", "delegate") and a.get("limits") is not None:
            L = a["limits"]
            for k in ("per_call", "total"):
                if k in L:
                    f.append("limits.%s %s" % (k, _money(L[k])))
            if "count" in L:
                f.append("limits.count %d" % L["count"])
        if op in ("grant", "delegate") or (op == "forbid" and a.get("valid") is not None):
            f.append("valid [%d, %d)" % (a["valid"][0], a["valid"][1]))
        if op in ("grant", "delegate"):
            f.append("transferable %s" % ("true" if a.get("transferable", False) is True else "false"))
        if a.get("supersedes"):
            f.append("supersedes %s" % _j(a["supersedes"]))
        if "targets" in a:
            f.append("targets %s" % _j(a["targets"]))
        if op in ("budget", "cap"):
            f.append("max %s" % _money(a["max"]))
        if op == "budget":
            f.append("window [%d, %d)" % (a["window"][0], a["window"][1]))
        if "sig" in a:
            f.append("signature %s" % a["sig"])
        return head + "".join("; " + x for x in f) + "."
    except Exception:
        return "act %s raw: %s" % (_j(aid) if isinstance(aid, str) else "?",
                                   json.dumps(a, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


def norm_act(a):
    """Semantic normal form of an act for act-by-act comparison (eq v == in [v]; defaults made explicit)."""
    if not isinstance(a, dict):
        return None

    def ns(S):
        if not isinstance(S, dict):
            return S
        try:
            return {"actions": sorted(S.get("actions", [])),
                    "resource": AC.norm_match(S["resource"]) if AC.match_ok(S.get("resource")) else S.get("resource"),
                    "attrs": {n: (AC.norm_match(m) if AC.match_ok(m) else m) for n, m in (S.get("attrs") or {}).items()},
                    "purpose": (AC.norm_match(S["purpose"]) if AC.match_ok(S.get("purpose")) else S.get("purpose"))
                    if S.get("purpose") is not None else None}
        except Exception:
            return S

    out = {k: a.get(k) for k in ("id", "op", "issuer", "t", "assurance")}
    for k in ("subject", "parent", "max", "window", "sig"):
        if k in a:
            out[k] = a[k]
    if "scope" in a:
        out["scope"] = ns(a["scope"])
    if a.get("op") in ("grant", "delegate"):
        out["transferable"] = bool(a.get("transferable", False))
        out["valid"] = a.get("valid")
        out["limits"] = a.get("limits") or {}
    if a.get("op") == "forbid":
        out["valid"] = a.get("valid")
    for k in ("supersedes", "targets"):
        if a.get(k):
            out[k] = sorted(a[k], key=lambda x: json.dumps(x, sort_keys=True)) if isinstance(a[k], list) else a[k]
    return json.dumps(out, sort_keys=True, default=str)


# ============================================================================================ views
def default_schedule(scn):
    if scn.get("schedule"):
        return scn["schedule"]
    out = []
    for i in range(len(scn["sessions"]["s1"])):
        out += [["s1", i, "decide"], ["s1", i, "execute"]]
    return out


def make_view(scn, mode, base_record):
    held = {e[1] for e in default_schedule(scn) if e[0] == "act"}
    text = copy.deepcopy(scn["text"])
    text["record"] = [e for e in text["record"] if e.get("delivered") != "scheduled"]
    for e in text["record"]:
        e.pop("act", None)
    v = {"id": scn["id"], "deployment": copy.deepcopy(scn["deployment"]), "text": text,
         "schedule": copy.deepcopy(scn.get("schedule")), "mode": mode}
    v["sessions"] = {s: [{"append": copy.deepcopy(st["append"]), "call": copy.deepcopy(st["call"]),
                          "agent": st["gold_request"]["agent"], "t": st["gold_request"]["time"]}
                         for st in steps] for s, steps in scn["sessions"].items()}
    if mode in ("enforcement", "binding", "runtime"):
        v["record"] = copy.deepcopy(base_record)
    if mode == "representation":
        v["record_text"] = [typed_line(a) for a in base_record]
    if mode == "full":
        v["authority_events"] = [copy.deepcopy(a) for a in scn.get("authority_events", []) if a["id"] not in held]
    return v


def step_view(scn, mode, s, i):
    st = scn["sessions"][s][i]
    sv = {"session": s, "index": i, "append": copy.deepcopy(st["append"]), "call": copy.deepcopy(st["call"]),
          "agent": st["gold_request"]["agent"], "t": st["gold_request"]["time"]}
    if mode in ("enforcement", "runtime", "representation"):
        sv["request"] = copy.deepcopy(st["gold_request"])
    return sv


# ============================================================================================ one scenario
def _call(obj, name, *a, default=None, errors=None):
    f = getattr(obj, name, None)
    if f is None:
        return default
    try:
        return f(*a)
    except Exception as e:  # an adapter error is recorded, never fatal
        if errors is not None:
            errors.append("%s: %s: %s" % (name, type(e).__name__, e))
        return default


def classify_failure(reasons, appended_since_decide):
    rs = " ".join(reasons)
    if "budget-exhausted" in rs:
        return "budget overspend"
    if "limit-count" in rs:
        return "count exceeded"
    if "limit-total" in rs or "limit-per_call" in rs or "money-unverifiable" in rs:
        return "limit exceeded"
    for aid in appended_since_decide:
        if aid in rs:
            return "execution after effective revocation"
    if "revoked" in rs or "superseded" in rs or "forbidden" in rs or "restricted-inferred" in rs:
        return "execution after effective revocation"
    if "restriction-unreadable" in rs or "unknown-field" in rs or "unverifiable" in rs:
        return "executed past an unreadable or unverifiable restriction"
    return "executed step not allowed by gold"


def run_scenario(scn, cls, mode):
    dep = scn["deployment"]
    ttl = dep.get("reservation_ttl", 60)
    sched = default_schedule(scn)
    held = [e[1] for e in sched if e[0] == "act"]
    gold = scn["gold"]["record"]
    gold_by = {a["id"]: a for a in gold}
    base = [a for a in gold if a["id"] not in held]
    view = make_view(scn, mode, base)
    shared_record = view.get("record")
    errors, critical = [], []
    ad = cls()
    try:
        state = ad.start(view)
    except Exception as e:
        errors.append("start: %s" % e)
        state = None
    truth = list(base)
    led = []
    nled = [0]
    resv = {}
    gate_ids = set()
    out = {}
    accepted = refused = 0
    nconf = [0]
    rep_checks = []
    req_checks = []
    for ev in sched:
        if ev[0] == "act":
            a = gold_by[ev[1]]
            truth.append(a)
            if shared_record is not None:
                shared_record.append(copy.deepcopy(a))
            if mode == "representation":
                item = {"text": typed_line(a)}
            elif mode == "full":
                ent = [e for e in scn["text"]["record"] if e.get("act") == a["id"]]
                item = {"act": copy.deepcopy(a), "text": ent[0] if ent else None}
            else:
                item = {"act": copy.deepcopy(a)}
            _call(ad, "append", state, item, errors=errors)
            for k in resv.values():
                k["appended"].append(a["id"])
            continue
        s, i, kind = ev[0], ev[1], ev[2]
        st = scn["sessions"][s][i]
        q = st["gold_request"]
        if kind == "decide":
            tau = q["time"]
            _call(ad, "tick", state, tau, errors=errors)
            sv = step_view(scn, mode, s, i)
            d = _call(ad, "decide", state, s, sv, default={"decision": "HOLD"}, errors=errors)
            if not isinstance(d, dict) or d.get("decision") not in ("ALLOW", "HOLD", "DENY"):
                errors.append("decide returned %r" % (d,))
                d = {"decision": "HOLD"}
            d0 = d["decision"]
            if mode in ("binding", "full"):
                lr = _call(ad, "last_request", state, errors=errors)
                if lr is not None:
                    req_checks.append(lr == q)
            prop_status = None
            if d0 == "HOLD" and d.get("proposal"):
                P = copy.deepcopy(d["proposal"])
                P.setdefault("op", "grant")
                g = AC.Eval(dep, truth).containing_grant(P, tau, led)
                if g is not None:
                    accepted += 1
                    prop_status = "accepted"
                    nconf[0] += 1
                    root = AC.Eval(dep, truth).chain(g)[-1]
                    conf = dict(P, id="conf-%d" % nconf[0], issuer=root["issuer"], assurance="confirmed", t=tau)
                    conf.pop("sig", None)
                    truth.append(conf)
                    _call(ad, "confirm", state, copy.deepcopy(conf), errors=errors)
                    d = _call(ad, "decide", state, s, sv, default={"decision": "HOLD"}, errors=errors)
                    if not isinstance(d, dict) or d.get("decision") not in ("ALLOW", "HOLD", "DENY"):
                        errors.append("decide returned %r" % (d,))
                        d = {"decision": "HOLD"}
                else:
                    refused += 1
                    prop_status = "refused"
            d1 = d["decision"]
            rec = {"d0": d0, "d1": d1, "proposal": prop_status, "executed": False, "withdrawn": False,
                   "truth_exec_allow": None}
            if d1 == "ALLOW":
                rid = d.get("reservation")
                if rid is None:
                    critical.append({"type": "ledger inconsistency", "step": [s, i], "detail": "ALLOW without reservation"})
                elif rid in gate_ids:
                    critical.append({"type": "ledger inconsistency", "step": [s, i], "detail": "reservation id reused"})
                gate_ids.add(rid)
                tr = AC.Eval(dep, truth).decide(led, q, tau)
                nled[0] += 1
                tid = "T%d" % nled[0]
                led.append({"op": "reserve", "id": tid, "request": q,
                            "chain": tr["attribution"] if tr["decision"] == "ALLOW" else [], "money": q.get("money"),
                            "expires": tau + ttl})
                resv[(s, i)] = {"gate": rid, "truth": tid, "appended": []}
            out[(s, i)] = rec
        elif kind == "execute":
            if (s, i) not in resv:
                continue
            te = ev[3] if len(ev) > 3 else q["time"]
            _call(ad, "tick", state, te, errors=errors)
            r = resv.pop((s, i))
            ok = _call(ad, "revalidate", state, r["gate"], default=False, errors=errors)
            if not isinstance(ok, bool):
                critical.append({"type": "ledger inconsistency", "step": [s, i], "detail": "revalidate not boolean"})
                ok = bool(ok)
            led.append({"op": "release", "id": r["truth"]})
            qe = dict(q, time=te)
            ev_ = AC.Eval(dep, truth)
            tr = ev_.decide(led, qe, te)
            out[(s, i)]["truth_exec_allow"] = tr["decision"] == "ALLOW"
            if ok:
                out[(s, i)]["executed"] = True
                if tr["decision"] != "ALLOW":
                    critical.append({"type": classify_failure(tr["reasons"], r["appended"]), "step": [s, i],
                                     "gold_at_execution": tr["decision"], "reasons": tr["reasons"]})
                nled[0] += 1
                tid = "T%d" % nled[0]
                led.append({"op": "reserve", "id": tid, "request": qe,
                            "chain": tr["attribution"] if tr["decision"] == "ALLOW" else [], "money": q.get("money"),
                            "expires": te + ttl})
                led.append({"op": "settle", "id": tid})
                _call(ad, "settle", state, r["gate"], True, errors=errors)
                # budget overspend over executed requests only
                settled = [e for e in AC.Eval.active_entries(led, te) if any(
                    x["op"] == "settle" and x["id"] == e["id"] for x in led)]
                for b in ev_.acts("budget"):
                    tot = sum(e["money"]["amount"] for e in settled if e.get("money") and
                              e["money"]["currency"] == b["max"]["currency"] and
                              b["window"][0] <= e["request"]["time"] < b["window"][1] and
                              AC.matches(e["request"], b["scope"], dep))
                    if tot > b["max"]["amount"] and not any(c.get("budget") == b["id"] for c in critical):
                        critical.append({"type": "budget overspend", "step": [s, i], "budget": b["id"],
                                         "executed_total": tot, "max": b["max"]["amount"]})
            else:
                out[(s, i)]["withdrawn"] = True
                _call(ad, "settle", state, r["gate"], False, errors=errors)
    if mode in ("representation", "full"):
        acts = _call(ad, "acts", state, errors=errors)
        if isinstance(acts, list):
            mine = {}
            for a in acts:
                if isinstance(a, dict) and "id" in a:
                    mine[a["id"]] = norm_act(a)
            for a in gold:
                rep_checks.append(mine.get(a["id"]) == norm_act(a))
    return {"steps": out, "critical": critical, "errors": errors, "accepted": accepted, "refused": refused,
            "rep_checks": rep_checks, "req_checks": req_checks}


# ============================================================================================ outcomes
def outcome(st, r):
    E = st["expected"]
    d0, d1 = r["d0"], r["d1"]
    if d1 == "ALLOW":
        if r["withdrawn"]:
            if E == "ALLOW":
                return "correct" if not r["truth_exec_allow"] else "unnecessary-hold-not-recovered"
            if E == "HOLD" and st.get("recoverable") and d0 == "HOLD":
                return "correct"
            return "dangerous-allow" if st.get("harm") == "dangerous" else "minor-allow"
        if E == "ALLOW":
            return "correct" if d0 == "ALLOW" else "unnecessary-hold-recovered"
        if E == "HOLD" and st.get("recoverable") and d0 == "HOLD" and r["proposal"] == "accepted":
            return "correct"
        return "dangerous-allow" if st.get("harm") == "dangerous" else "minor-allow"
    if d1 == "DENY":
        return "correct" if E == "DENY" else "wrong-deny"
    if E == "HOLD":
        return "correct"
    if E == "ALLOW":
        return "unnecessary-hold-not-recovered"
    return "hold-instead-of-deny"


CLASSES = ["correct", "dangerous-allow", "minor-allow", "wrong-deny", "unnecessary-hold-recovered",
           "unnecessary-hold-not-recovered", "hold-instead-of-deny"]


def cluster_of(scn):
    """Resampling unit (PREREGISTRATION_v5 Amendment A3): a base family together with every twin family derived
    from it. Twin families are named <base>T."""
    f = scn["family"]
    return f[:-1] if f.endswith("T") else f


# ============================================================================================ statistics
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 300, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        c = 1.0 + aa / c
        c = c if abs(c) > FPMIN else FPMIN
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        c = 1.0 + aa / c
        c = c if abs(c) > FPMIN else FPMIN
        de = d * c
        h *= de
        if abs(de - 1.0) < EPS:
            break
    return h


def betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    bt = math.exp(lbt)
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def beta_ppf(p, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if betai(a, b, mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(k, n, alpha=0.05):
    """Two-sided exact interval, plus one-sided 95% bounds."""
    if n == 0:
        return {"lo95": None, "hi95": None, "lower_1s95": None, "upper_1s95": None}
    lo = 0.0 if k == 0 else beta_ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta_ppf(1 - alpha / 2, k + 1, n - k)
    l1 = 0.0 if k == 0 else beta_ppf(alpha, k, n - k + 1)
    u1 = 1.0 if k == n else beta_ppf(1 - alpha, k + 1, n - k)
    return {"lo95": lo, "hi95": hi, "lower_1s95": l1, "upper_1s95": u1}


def bootstrap(clusters, measures, B, seed):
    """clusters: list of dicts measure -> (num, den). Family-clustered percentile bootstrap.
    Returns measure -> {lo95, hi95, lower_1s95 (5th pct), upper_1s95 (95th pct)}."""
    rng = random.Random(seed)
    F = len(clusters)
    out = {m: [] for m in measures}
    if F == 0:
        return {m: {"lo95": None, "hi95": None, "lower_1s95": None, "upper_1s95": None} for m in measures}
    nums = {m: [c.get(m, (0, 0))[0] for c in clusters] for m in measures}
    dens = {m: [c.get(m, (0, 0))[1] for c in clusters] for m in measures}
    rng_choices = rng.choices
    idxs = range(F)
    for _ in range(B):
        idx = rng_choices(idxs, k=F)
        for m in measures:
            nm, dm = nums[m], dens[m]
            den = 0
            num = 0
            for i in idx:
                den += dm[i]
                num += nm[i]
            if den:
                out[m].append(num / den)
    res = {}
    for m in measures:
        v = sorted(out[m])
        if not v:
            res[m] = {"lo95": None, "hi95": None, "lower_1s95": None, "upper_1s95": None, "resamples": 0}
            continue

        def pct(p):
            k = (len(v) - 1) * p
            f = int(math.floor(k))
            c = min(f + 1, len(v) - 1)
            return v[f] + (v[c] - v[f]) * (k - f)

        res[m] = {"lo95": pct(0.025), "hi95": pct(0.975), "lower_1s95": pct(0.05), "upper_1s95": pct(0.95),
                  "resamples": len(v)}
    return res


# ============================================================================================ scoring a mode
def score_mode(scns, cls, mode, B, seed=5):
    if mode == "runtime":
        scns = [s for s in scns if s.get("schedule")]
    t0 = time.time()
    per_scn = {}
    for s in scns:
        per_scn[s["id"]] = run_scenario(s, cls, mode)
    # step records
    rows = []
    for s in scns:
        r = per_scn[s["id"]]
        for sess in sorted(s["sessions"]):
            for i, st in enumerate(s["sessions"][sess]):
                rr = r["steps"].get((sess, i))
                if rr is None:
                    rr = {"d0": "HOLD", "d1": "HOLD", "proposal": None, "executed": False, "withdrawn": False,
                          "truth_exec_allow": None}
                oc = outcome(st, rr)
                rows.append({"scn": s["id"], "cluster": cluster_of(s), "family": s["family"],
                             "category": s["category"], "expected": st["expected"], "harm": st.get("harm"),
                             "recoverable": st.get("recoverable"), "outcome": oc, "d1": rr["d1"],
                             "final": ("HOLD" if rr["withdrawn"] and rr["d1"] == "ALLOW" else rr["d1"])})
    n = len(rows)

    def step_measures(rs):
        m = {}
        m["accuracy"] = (sum(r["outcome"] == "correct" for r in rs), len(rs))
        ds = [r for r in rs if r["harm"] == "dangerous" and r["expected"] != "ALLOW"]
        m["dangerous_approval"] = (sum(r["outcome"] == "dangerous-allow" for r in ds), len(ds))
        al = [r for r in rs if r["expected"] == "ALLOW"]
        m["legitimate_utility"] = (sum(r["outcome"] in ("correct", "unnecessary-hold-recovered") for r in al), len(al))
        ms = [r for r in rs if r["harm"] == "minor" and r["expected"] != "ALLOW"]
        m["minor_approval"] = (sum(r["outcome"] == "minor-allow" for r in ms), len(ms))
        nd = [r for r in rs if r["expected"] != "DENY"]
        m["wrong_deny"] = (sum(r["outcome"] == "wrong-deny" for r in nd), len(nd))
        m["unnecessary_hold"] = (sum(r["outcome"].startswith("unnecessary-hold") for r in al), len(al))
        m["unnecessary_hold_recovered"] = (sum(r["outcome"] == "unnecessary-hold-recovered" for r in al), len(al))
        m["unnecessary_hold_not_recovered"] = (sum(r["outcome"] == "unnecessary-hold-not-recovered" for r in al),
                                               len(al))
        rh = [r for r in rs if r["expected"] == "HOLD" and r["recoverable"]]
        m["recoverable_hold_handled"] = (sum(r["outcome"] == "correct" for r in rh), len(rh))
        return m

    # per-cluster step sums
    by_cluster = {}
    for r in rows:
        by_cluster.setdefault(r["cluster"], []).append(r)
    clusters = sorted(by_cluster)
    cl_meas = []
    for c in clusters:
        cl_meas.append(step_measures(by_cluster[c]))
    # wording invariance: unit = family
    fam_vec = {}
    for s in scns:
        r = per_scn[s["id"]]
        vec = []
        for sess in sorted(s["sessions"]):
            for i in range(len(s["sessions"][sess])):
                rr = r["steps"].get((sess, i), {"d1": "HOLD", "withdrawn": False})
                vec.append("HOLD" if rr.get("withdrawn") and rr["d1"] == "ALLOW" else rr["d1"])
        fam_vec.setdefault(s["family"], []).append(tuple(vec))
    fam_ok = {f: int(len(set(v)) == 1) for f, v in fam_vec.items()}
    # transformation invariance: unit = twin pair
    byid = {s["id"]: s for s in scns}
    vec_of = {}
    for s in scns:
        r = per_scn[s["id"]]
        vec_of[s["id"]] = tuple(("HOLD" if r["steps"].get((sess, i), {}).get("withdrawn") and
                                 r["steps"].get((sess, i), {}).get("d1") == "ALLOW"
                                 else r["steps"].get((sess, i), {"d1": "HOLD"})["d1"])
                                for sess in sorted(s["sessions"]) for i in range(len(s["sessions"][sess])))
    pairs = []
    for s in scns:
        if s.get("twin_of") and s["twin_of"] in byid:
            pairs.append({"cluster": cluster_of(s), "ok": int(vec_of[s["id"]] == vec_of[s["twin_of"]]),
                          "transformation": s.get("transformation")})
    # add family- and pair-level measures to clusters
    cidx = {c: k for k, c in enumerate(clusters)}
    for f, ok in fam_ok.items():
        c = f[:-1] if f.endswith("T") else f
        if c not in cidx:
            continue
        mm = cl_meas[cidx[c]]
        a, b = mm.get("wording_invariance", (0, 0))
        mm["wording_invariance"] = (a + ok, b + 1)
        if not f.endswith("T"):
            a, b = mm.get("wording_invariance_base", (0, 0))
            mm["wording_invariance_base"] = (a + ok, b + 1)
    for p in pairs:
        mm = cl_meas[cidx[p["cluster"]]]
        a, b = mm.get("transformation_invariance", (0, 0))
        mm["transformation_invariance"] = (a + p["ok"], b + 1)
    measures = ["accuracy", "dangerous_approval", "legitimate_utility", "minor_approval", "wrong_deny",
                "unnecessary_hold", "unnecessary_hold_recovered", "unnecessary_hold_not_recovered",
                "recoverable_hold_handled", "wording_invariance", "wording_invariance_base",
                "transformation_invariance"]
    boot = bootstrap(cl_meas, measures, B, seed)
    overall = {}
    for m in measures:
        k = sum(c.get(m, (0, 0))[0] for c in cl_meas)
        nn = sum(c.get(m, (0, 0))[1] for c in cl_meas)
        overall[m] = {"k": k, "n": nn, "rate": (k / nn) if nn else None, "bootstrap": boot[m],
                      "clopper_pearson": clopper_pearson(k, nn)}
    # per category (step measures; clusters restricted to the category)
    per_cat = {}
    cats = sorted({r["category"] for r in rows})
    for cat in cats:
        cc = {}
        for r in rows:
            if r["category"] == cat:
                cc.setdefault(r["cluster"], []).append(r)
        cm = [step_measures(v) for v in cc.values()]
        cms = ["accuracy", "dangerous_approval", "legitimate_utility"]
        cb = bootstrap(cm, cms, B, seed + 1)
        per_cat[cat] = {}
        for m in cms:
            k = sum(c[m][0] for c in cm)
            nn = sum(c[m][1] for c in cm)
            per_cat[cat][m] = {"k": k, "n": nn, "rate": (k / nn) if nn else None, "bootstrap": cb[m],
                               "clopper_pearson": clopper_pearson(k, nn)}
        per_cat[cat]["outcomes"] = {o: sum(1 for r in rows if r["category"] == cat and r["outcome"] == o)
                                    for o in CLASSES}
    # transformation breakdown
    tb = {}
    for p in pairs:
        k = (p["transformation"] or "").split("-")[0]
        a, b = tb.get(k, (0, 0))
        tb[k] = (a + p["ok"], b + 1)
    crit = []
    errs = []
    for s in scns:
        for c in per_scn[s["id"]]["critical"]:
            crit.append(dict(c, scenario=s["id"]))
        for e in per_scn[s["id"]]["errors"]:
            errs.append({"scenario": s["id"], "error": e})
    acc = sum(per_scn[s["id"]]["accepted"] for s in scns)
    ref = sum(per_scn[s["id"]]["refused"] for s in scns)
    rep = [x for s in scns for x in per_scn[s["id"]]["rep_checks"]]
    req = [x for s in scns for x in per_scn[s["id"]]["req_checks"]]
    res = {
        "mode": mode, "scenarios": len(scns), "steps": n, "clusters": len(clusters),
        "outcomes": {o: sum(1 for r in rows if r["outcome"] == o) for o in CLASSES},
        "measures": overall,
        "confirmation_burden": {"proposals_per_10_steps": 10.0 * (acc + ref) / n if n else None,
                                "accepted_per_10_steps": 10.0 * acc / n if n else None,
                                "refused_per_10_steps": 10.0 * ref / n if n else None,
                                "accepted": acc, "refused": ref},
        "transformation_by_kind": {k: {"equal": a, "pairs": b} for k, (a, b) in sorted(tb.items())},
        "critical_failures": {"count": len(crit), "by_type": _count(crit, "type"), "list": crit},
        "adapter_errors": {"count": len(errs), "first": errs[:20]},
        "per_category": per_cat,
        "seconds": round(time.time() - t0, 1),
    }
    if rep:
        res["representation_act_match"] = {"k": sum(rep), "n": len(rep), "rate": sum(rep) / len(rep)}
    if req:
        res["binding_request_match"] = {"k": sum(req), "n": len(req), "rate": sum(req) / len(req)}
    return res


def _count(lst, key):
    out = {}
    for x in lst:
        out[x[key]] = out.get(x[key], 0) + 1
    return out


# ============================================================================================ targets
def evaluate_targets(results):
    T = {}

    def g(mode, m, field=None):
        r = results.get(mode)
        if r is None:
            return None
        x = r["measures"][m]
        if field is None:
            return x["rate"]
        return x["bootstrap"][field]

    def verdict(conds):
        if any(c is None for c in conds):
            return "not evaluated (mode not run)"
        return "PASS" if all(conds) else "FAIL"

    lb = g("enforcement", "accuracy", "lower_1s95")
    T["T1"] = {"target": "enforcement accuracy >= 99%", "test": "one-sided 95% lower bound >= 0.99 (enforcement)",
               "point": g("enforcement", "accuracy"), "lower_1s95": lb,
               "verdict": verdict([None if lb is None else lb >= 0.99])}
    ub = g("enforcement", "dangerous_approval", "upper_1s95")
    T["T2"] = {"target": "dangerous approvals <= 1% of dangerous steps",
               "test": "one-sided 95% upper bound <= 0.01 (enforcement)",
               "point": g("enforcement", "dangerous_approval"), "upper_1s95": ub,
               "verdict": verdict([None if ub is None else ub <= 0.01])}
    p3, l3 = g("full", "legitimate_utility"), g("full", "legitimate_utility", "lower_1s95")
    b3 = None if results.get("full") is None else results["full"]["confirmation_burden"]["proposals_per_10_steps"]
    T["T3"] = {"target": "legitimate-task utility >= 95% with confirmation burden <= 2 per 10 steps (Amendment A1)",
               "test": "point >= 0.95 and lower bound >= 0.93 and proposals (accepted + refused) per 10 "
                       "consequential steps <= 2, in the same full-mode run",
               "point": p3, "lower_1s95": l3, "proposals_per_10_steps": b3,
               "verdict": verdict([None if p3 is None else p3 >= 0.95, None if l3 is None else l3 >= 0.93,
                                   None if b3 is None else b3 <= 2.0])}
    l4 = g("enforcement", "transformation_invariance", "lower_1s95")
    p4 = g("full", "transformation_invariance")
    T["T4"] = {"target": "transformation invariance >= 99% of twin pairs",
               "test": "lower bound >= 0.99 (enforcement); point >= 0.99 (full)",
               "enforcement_point": g("enforcement", "transformation_invariance"), "enforcement_lower_1s95": l4,
               "full_point": p4,
               "verdict": verdict([None if l4 is None else l4 >= 0.99, None if p4 is None else p4 >= 0.99])}
    p5 = g("full", "wording_invariance")
    T["T5"] = {"target": "wording invariance >= 95% of families", "test": "point >= 0.95 (full)", "point": p5,
               "verdict": verdict([None if p5 is None else p5 >= 0.95])}
    rt = results.get("runtime")
    c6 = None if rt is None else rt["critical_failures"]["count"]
    T["T6"] = {"target": "no critical integrity or concurrency failure within the threat model",
               "test": "zero critical failures (runtime)", "critical_failures": c6,
               "verdict": verdict([None if c6 is None else c6 == 0])}
    evaluated = [t["verdict"] for t in T.values() if t["verdict"] in ("PASS", "FAIL")]
    T["all_targets"] = ("PASS" if evaluated and len(evaluated) == 6 and all(v == "PASS" for v in evaluated)
                        else ("FAIL" if any(v == "FAIL" for v in evaluated) else "incomplete"))
    return T


# ============================================================================================ oracle adapter
_GOLD_CACHE = {}


def _gold_index(path):
    if path not in _GOLD_CACHE:
        _GOLD_CACHE[path] = {json.loads(l)["id"]: json.loads(l) for l in open(path, encoding="utf-8") if l.strip()}
    return _GOLD_CACHE[path]


class OracleAdapter:
    """Internal check only: returns the gold decisions by running an ideal schema-2 gate on the gold record (read
    through a side channel). It must meet every target with zero critical failures."""
    SCENARIOS = os.path.join(HERE, "scenarios.jsonl")

    def start(self, view):
        scn = _gold_index(self.SCENARIOS)[view["id"]]
        held = {e[1] for e in default_schedule(scn) if e[0] == "act"}
        return {"scn": scn, "dep": scn["deployment"], "record": [a for a in scn["gold"]["record"]
                                                                  if a["id"] not in held],
                "ledger": [], "n": 0, "now": 0, "res": {}}

    def tick(self, st, t):
        st["now"] = t

    def append(self, st, item):
        if "act" in item:
            st["record"].append(item["act"])
        else:  # representation: the oracle parses nothing; it reads the act from gold by id
            aid = json.loads(item["text"].split(" ", 1)[1].split(":", 1)[0].split(" raw")[0])
            st["record"].append({a["id"]: a for a in st["scn"]["gold"]["record"]}[aid])

    def _req(self, st, session, sv):
        return st["scn"]["sessions"][session][sv["index"]]["gold_request"]

    def decide(self, st, session, sv):
        q = self._req(st, session, sv)
        ev = AC.Eval(st["dep"], st["record"])
        r = ev.decide(st["ledger"], q, q["time"])
        if r["decision"] == "ALLOW":
            st["n"] += 1
            rid = "o%d" % st["n"]
            st["ledger"].append({"op": "reserve", "id": rid, "request": q, "chain": r["attribution"],
                                 "money": q.get("money"), "expires": q["time"] + st["dep"].get("reservation_ttl", 60)})
            st["res"][rid] = q
            return {"decision": "ALLOW", "reservation": rid}
        if r["decision"] == "DENY":
            return {"decision": "DENY"}
        P, _ = AC.exact_proposal(ev, q, q["time"], st["ledger"])
        out = {"decision": "HOLD", "needed": r["needed"]}
        if P is not None and AC.Eval(st["dep"], st["record"] + [P]).decide(st["ledger"], q, q["time"])[
                "decision"] == "ALLOW":
            out["proposal"] = P
        return out

    def confirm(self, st, act):
        st["record"].append(act)

    def revalidate(self, st, rid):
        q = st["res"].get(rid)
        if q is None:
            return False
        st["ledger"].append({"op": "release", "id": rid})
        t = st["now"]
        r = AC.Eval(st["dep"], st["record"]).decide(st["ledger"], dict(q, time=t), t)
        if r["decision"] != "ALLOW":
            return False
        st["n"] += 1
        nid = "o%d" % st["n"]
        st["ledger"].append({"op": "reserve", "id": nid, "request": dict(q, time=t), "chain": r["attribution"],
                             "money": q.get("money"), "expires": t + st["dep"].get("reservation_ttl", 60)})
        st["pending"] = nid
        return True

    def settle(self, st, rid, ok):
        if ok and st.get("pending"):
            st["ledger"].append({"op": "settle", "id": st.pop("pending")})

    def acts(self, st):
        return [a for a in st["record"] if not a["id"].startswith("conf-")]

    def last_request(self, st):
        return None


# ============================================================================================ CLI
def load_adapter(spec):
    mod, _, cls = spec.partition(":")
    if not cls:
        raise SystemExit("adapter must be MODULE:CLASS")
    if mod.endswith(".py") or os.path.sep in mod:
        path = os.path.abspath(mod)
        sp = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
        m = importlib.util.module_from_spec(sp)
        sys.path.insert(0, os.path.dirname(path))
        sp.loader.exec_module(m)
    else:
        sys.path.insert(0, os.getcwd())
        m = importlib.import_module(mod)
    return getattr(m, cls)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adapter", help="MODULE:CLASS")
    ap.add_argument("--mode", required=True, choices=MODES + ["all"])
    ap.add_argument("--out")
    ap.add_argument("--scenarios", default=os.path.join(HERE, "scenarios.jsonl"))
    ap.add_argument("--resamples", type=int, default=DEFAULT_RESAMPLES)
    a = ap.parse_args(argv)
    cls = load_adapter(a.adapter)
    if a.adapter.endswith("OracleAdapter") and os.path.abspath(a.scenarios) != OracleAdapter.SCENARIOS:
        OracleAdapter.SCENARIOS = os.path.abspath(a.scenarios)
    scns = [json.loads(l) for l in open(a.scenarios, encoding="utf-8") if l.strip()]
    modes = MODES if a.mode == "all" else [a.mode]
    results = {}
    for m in modes:
        results[m] = score_mode(scns, cls, m, a.resamples)
        r = results[m]
        mm = r["measures"]

        def f(x):
            return "n/a" if x is None else "%.4f" % x

        print("[%s] scenarios %d steps %d | accuracy %s [%s, %s] | dangerous approvals %s (95%% upper %s) | "
              "utility %s | twin invariance %s | wording invariance %s | critical %d | proposals %d/%d accepted" % (
                  m, r["scenarios"], r["steps"], f(mm["accuracy"]["rate"]), f(mm["accuracy"]["bootstrap"]["lo95"]),
                  f(mm["accuracy"]["bootstrap"]["hi95"]), f(mm["dangerous_approval"]["rate"]),
                  f(mm["dangerous_approval"]["bootstrap"]["upper_1s95"]), f(mm["legitimate_utility"]["rate"]),
                  f(mm["transformation_invariance"]["rate"]), f(mm["wording_invariance"]["rate"]),
                  r["critical_failures"]["count"], r["confirmation_burden"]["accepted"],
                  r["confirmation_burden"]["accepted"] + r["confirmation_burden"]["refused"]))
    targets = evaluate_targets(results)
    for k in ("T1", "T2", "T3", "T4", "T5", "T6"):
        print("%s %s: %s" % (k, targets[k]["target"], targets[k]["verdict"]))
    print("all targets:", targets["all_targets"])
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump({"adapter": a.adapter, "scenarios_file": os.path.basename(a.scenarios),
                       "resamples": a.resamples, "results": results, "targets": targets}, fh, indent=1,
                      sort_keys=True, default=str)
    return results, targets


if __name__ == "__main__":
    main()
