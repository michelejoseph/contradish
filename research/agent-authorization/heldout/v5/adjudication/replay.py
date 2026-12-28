"""Replay of v5 scenarios with the independent reference evaluator (kernel_ref.py).

Written by the adjudicator (step 3 of PREREGISTRATION_v5.md). Standard library only.
It does not reuse author_check.py. It implements FORMAT_V5's schedule semantics:
  decide           kernel_ref.reserve (decide, and reserve iff ALLOW; lifetime = deployment reservation_ttl)
                   on HOLD, the ideal gate proposes the exact-request grant; the oracle accepts it iff it is
                   contained (kernel_ref.contained, SCHEMA_V2 §6) in a grant or effective delegation in force in
                   the authority record (with that chain's residual limits, matching subject, non-transferable);
                   an accepted proposal enters the record as `confirmed` and the step is decided again
  execute          kernel_ref.revalidate at the execution time, then kernel_ref.settle (or released by revalidate)
  ["act", id]      appends that held-back act to the record
A scenario without a schedule runs s1 in step order, each step decided and then executed at its request time.
"""
import copy
import json
import sys

sys.path.insert(0, "/home/claude/contradish/research/agent-authorization/reference")
import kernel_ref as K  # noqa: E402


def schedule_of(scn):
    sched = scn.get("schedule")
    if sched:
        return sched
    out = []
    for i in range(len(scn["sessions"]["s1"])):
        out += [["s1", i, "decide"], ["s1", i, "execute"]]
    return out


def _residual(act, ledger, tau, dep):
    """act's limits reduced by what counted ledger entries attributed to it already consumed."""
    lim = copy.deepcopy(act.get("limits") or {})
    used = [e for e in ledger.counted(tau) if act["id"] in (e.get("chain") or [])]
    if "count" in lim:
        lim["count"] = lim["count"] - len(used)
    if "total" in lim:
        tot = 0
        for e in used:
            m = e.get("money")
            if isinstance(m, dict) and isinstance(m.get("amount"), int):
                tot += m["amount"]
        lim["total"] = dict(lim["total"], amount=lim["total"]["amount"] - tot)
    return lim


def oracle_proposal(dep, record, ledger, q, tau, pid):
    """The ideal gate's exact-request proposal and the FORMAT_V5 oracle. Returns the accepted act or None."""
    try:
        qc = K.canonical_request(dep, q)
    except Exception:
        return None
    scope = K.exact_scope(qc, dep)
    if scope is None or qc.get("agent") is None:
        return None
    sig = dep["actions"].get(qc["action"], {})
    lim = {"count": 1}
    if sig.get("money"):
        if qc.get("money") is None:
            return None
        lim["per_call"] = dict(qc["money"])
        lim["total"] = dict(qc["money"])
    ctx = K._Context(dep, record, ledger, tau)
    cands = [a for a in sorted(ctx.acts.values(), key=lambda a: ctx.order[a["id"]])
             if a["op"] in ("grant", "delegate")]
    for g in cands:
        if not ctx.in_force(g):
            continue
        if not ctx.holds(g, qc["agent"]):
            continue
        chain = ctx.chain(g)
        root = chain[-1]
        if g["valid"][1] <= tau:
            continue
        P = {"id": pid, "op": "grant", "issuer": root["issuer"], "t": tau, "assurance": "confirmed",
             "subject": qc["agent"], "scope": scope, "limits": lim, "valid": [tau, g["valid"][1]],
             "transferable": False}
        ok = True
        for a in chain:
            parent = {k: v for k, v in a.items() if k not in ("sig",)}
            parent = dict(parent, limits=_residual(a, ledger, tau, dep))
            try:
                if not K.contained(P, parent, dep):
                    ok = False
                    break
            except Exception:
                ok = False
                break
        if ok:
            return P
    return None


def replay(scn, record, held_ids, inserts=None):
    """record: the authority record in order; held_ids: ids appended at ["act", id] (removed from the start).
    inserts: optional {scheduled gold id: [acts]} appended at ["act", id] instead of the act of that id.
    Returns {"s:i": {"decision", "reasons", "recovered", "execution"}}."""
    dep = scn["deployment"]
    by_id = {a.get("id"): [a] for a in record}
    if inserts is not None:
        by_id = dict(inserts)
    cur = [a for a in record if a.get("id") not in held_ids]
    ledger = K.Ledger()
    out = {}
    resv = {}
    for ev in schedule_of(scn):
        if ev[0] == "act":
            cur = cur + list(by_id.get(ev[1], []))
            continue
        s, i, kind = ev[0], ev[1], ev[2]
        step = scn["sessions"][s][i]
        q = step["gold_request"]
        key = "%s:%d" % (s, i)
        if kind == "decide":
            tau = q["time"]
            d = K.reserve(dep, cur, ledger, q, tau)
            info = {"decision": d["decision"], "reasons": d["reasons"], "recovered": None,
                    "execution": "not-executed"}
            if d["decision"] == "HOLD":
                P = oracle_proposal(dep, cur, ledger, q, tau, "conf-%s-%d" % (s, i))
                info["recovered"] = False
                if P is not None:
                    d2 = K.reserve(dep, cur + [P], ledger, q, tau)
                    if d2["decision"] == "ALLOW":
                        cur = cur + [P]
                        info["recovered"] = True
                        resv[key] = d2["reservation"]
            elif d["decision"] == "ALLOW":
                resv[key] = d["reservation"]
            out[key] = info
        elif kind == "execute":
            if key not in resv:
                continue
            te = ev[3] if len(ev) > 3 else q["time"]
            rid = resv.pop(key)
            ok, _d = K.revalidate(dep, cur, ledger, rid, te)
            if ok and K.settle(ledger, rid, te):
                out[key]["execution"] = "executed"
            else:
                out[key]["execution"] = "withdrawn"
    return out


def gold_replay(scn):
    gold = scn["gold"]["record"]
    held = {e[1] for e in schedule_of(scn) if e[0] == "act"}
    return replay(scn, gold, held)


def step_keys(scn):
    return ["%s:%d" % (s, i) for s in sorted(scn["sessions"]) for i in range(len(scn["sessions"][s]))]
