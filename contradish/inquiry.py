"""
contradish/inquiry.py -- which unknowns are most valuable to resolve next (docs/INQUIRY.md).

With abundant intelligence and finite time, money and experimental capacity, what to find out next is a computation:
the value of an unknown is how much finding it out is expected to improve the decisions still to be made, net of
what it costs, in time to matter. This module computes it exactly for a stated problem (contradish.inquiry/1):

  unknowns    each with its possible values and one or more priors (several priors = honest uncertainty about the
              prior; every ranking is reported across all of them)
  decisions   pending, each with a deadline, its actions, rules giving the right action for each combination of
              unknowns, the loss of each wrong action, and whether it is GOVERNED (only a source with standing may
              establish the facts it rests on)
  sources     ways to find something out: which unknown, cost, days until the answer, reliability (the chance it
              reports the true value), and whether it has standing to establish that unknown
  known       what is already established; a budget; today

It answers, with no model and no judge:

  relevance     which unknowns can change which decisions at all, from the rules alone (no prior needed). An unknown
                no answer could change any decision is worth nothing, however uncertain or interesting.
  value         each source's expected improvement in pending decisions, minus its cost, under every prior. A source
                without standing is worth nothing to a governed decision; an answer after a decision's deadline is
                worth nothing to it.
  robustness    the source that is best under every prior, if one is; otherwise the contenders, each best under some
  synergy       pairs worth more together than apart, including pairs where each alone is worth nothing
  plan          the next step of a greedy policy (one step, with a look at pairs), the exact optimal policy's value
                (expectimax over every sequence the budget allows), and the gap between them; or "act now" when
                nothing is worth its cost

certify() wraps the answers with a digest; contradish/inquiry_check.py re-derives every number with the standard
library and no contradish code.

What it cannot do: rank unknowns nobody has written down (keep capacity for widening the problem), or decide what the
losses should be (the stakes belong to whoever the decisions are for; the ranking shows how it depends on them).
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import math
import json
from functools import lru_cache
from typing import Optional

SCHEMA = "contradish.inquiry/1"
CERT = "contradish.inquiry_cert/1"
EPS = 1e-9


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(o) -> str:
    return hashlib.sha256(canon(o).encode("utf-8")).hexdigest()


def vkey(v) -> str:
    return v if isinstance(v, str) else json.dumps(v)


# ─────────────────────────────────────────────────────────────────────────────
# The model
# ─────────────────────────────────────────────────────────────────────────────

class Problem:
    def __init__(self, spec: dict):
        self.spec = spec
        self.U = sorted(spec["unknowns"])
        self.known = dict(spec.get("known") or {})
        self.free = [u for u in self.U if u not in self.known]
        self.D = spec["decisions"]
        self.S = {s["id"]: s for s in spec["sources"]}
        self.worlds = [dict(zip(self.free, vals), **self.known)
                       for vals in itertools.product(*[spec["unknowns"][u]["values"] for u in self.free])]

    def correct(self, d: dict, x: dict):
        for r in d["rules"]:
            if all(x.get(k) == v for k, v in (r.get("when") or {}).items()):
                return r["action"]
        raise ValueError(f"decision {d['id']}: no rule matches {x}")

    def loss(self, d: dict, a, c) -> float:
        if a == c:
            return 0.0
        L = d["loss"]
        row = L.get(a) if isinstance(L.get(a), dict) else None
        if row is not None:
            return float(row.get(c, row.get("*", L.get("*", 1.0))))
        return float(L.get("*", 1.0))

    def priors(self) -> list:
        """Every combination of the unknowns' listed priors (the first combination is the central one)."""
        lists = [self.spec["unknowns"][u].get("priors") or [None] for u in self.free]
        return [dict(zip(self.free, combo)) for combo in itertools.product(*lists)]

    def weight(self, x: dict, prior: dict) -> float:
        w = 1.0
        for u in self.free:
            p = prior.get(u)
            vals = self.spec["unknowns"][u]["values"]
            w *= float(p.get(vkey(x[u]), 0.0)) if p else 1.0 / len(vals)
        return w

    def likelihood(self, src: dict, x: dict, obs) -> float:
        vals = self.spec["unknowns"][src["unknown"]]["values"]
        r = float(src.get("reliability", 1.0))
        if obs == x[src["unknown"]]:
            return r
        return (1 - r) / (len(vals) - 1) if len(vals) > 1 else 0.0


def _belief(P: Problem, prior: dict, obs: tuple, governed: bool) -> list:
    """Posterior weights over worlds given observations [(source id, value)]; a governed decision counts only
    observations from sources with standing."""
    w = []
    for x in P.worlds:
        q = P.weight(x, prior)
        for sid, o in obs:
            s = P.S[sid]
            if governed and not s.get("standing", True):
                continue
            q *= P.likelihood(s, x, o)
        w.append(q)
    z = math.fsum(w)
    return [q / z for q in w] if z > 0 else w


def _decide_loss(P: Problem, d: dict, w: list) -> tuple:
    """(expected loss of the best action under weights w, that action)."""
    best = None
    for a in d["actions"]:
        el = math.fsum(q * P.loss(d, a, P.correct(d, x)) for q, x in zip(w, P.worlds))
        if best is None or el < best[0] - EPS or (abs(el - best[0]) <= EPS and str(a) < str(best[1])):
            best = (el, a)
    return best


def _obs_dist(P: Problem, prior: dict, obs: tuple, sid: str) -> list:
    """Predictive distribution of what source sid will report, given what is observed (all observations count:
    the question is what the source will say, whoever it is)."""
    w = _belief(P, prior, obs, governed=False)
    s = P.S[sid]
    out = []
    for v in P.spec["unknowns"][s["unknown"]]["values"]:
        p = math.fsum(q * P.likelihood(s, x, v) for q, x in zip(w, P.worlds))
        if p > EPS:
            out.append((v, p))
    return out


def _pending_loss(P: Problem, prior: dict, obs: tuple, day: int) -> float:
    return math.fsum(_decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0]
               for d in P.D if d["deadline"] >= day)


# ─────────────────────────────────────────────────────────────────────────────
# Relevance, value, robustness, synergy
# ─────────────────────────────────────────────────────────────────────────────

def relevance(P: Problem) -> dict:
    """{unknown: [decisions it can change]}: some two worlds differing only in it need different actions."""
    out = {u: [] for u in P.U}
    for u in P.free:
        vals = P.spec["unknowns"][u]["values"]
        for d in P.D:
            for x in P.worlds:
                if len({canon(P.correct(d, dict(x, **{u: v}))) for v in vals}) > 1:
                    out[u].append(d["id"])
                    break
    return out


def value(P: Problem, prior: dict, sids: tuple, obs: tuple = (), day: Optional[int] = None) -> float:
    """Expected reduction in the loss of pending decisions from consulting the sources SIDS (together, each
    answering after its own days), counting each decision only for answers that arrive by its deadline."""
    day = P.spec.get("today", 0) if day is None else day
    total = 0.0
    for d in P.D:
        if d["deadline"] < day:
            continue
        g = d.get("governed", True)
        useful = tuple(s for s in sids if day + P.S[s].get("days", 0) <= d["deadline"]
                       and (P.S[s].get("standing", True) or not g))
        now = _decide_loss(P, d, _belief(P, prior, obs, g))[0]
        if not useful:
            continue
        after = 0.0
        for outcome in itertools.product(*[[v for v, _ in _obs_dist(P, prior, obs, s)] for s in useful]):
            o2 = obs + tuple(zip(useful, outcome))
            w = _belief(P, prior, obs, False)
            p = math.fsum(q * _prod(P.likelihood(P.S[s], x, v) for s, v in zip(useful, outcome))
                    for q, x in zip(w, P.worlds))
            if p <= EPS:
                continue
            after += p * _decide_loss(P, d, _belief(P, prior, o2, g))[0]
        total += now - after
    return total


def _prod(it):
    r = 1.0
    for x in it:
        r *= x
    return r


def table(P: Problem) -> list:
    """Every source's value and net value (value minus cost) under every prior."""
    rows = []
    priors = P.priors()
    for sid in sorted(P.S):
        s = P.S[sid]
        vals = [round(value(P, pr, (sid,)), 6) for pr in priors]
        nets = [round(v - s.get("cost", 0), 6) for v in vals]
        rows.append({"source": sid, "unknown": s["unknown"], "standing": s.get("standing", True),
                     "cost": s.get("cost", 0), "days": s.get("days", 0), "values": vals, "nets": nets,
                     "net_range": [min(nets), max(nets)], "affordable": s.get("cost", 0) <= P.spec.get("budget", 1e18)})
    return rows


def pair_rows(P: Problem) -> list:
    """Every affordable pair of sources on different unknowns, valued together under every prior."""
    priors, out = P.priors(), []
    for a, b in itertools.combinations(sorted(P.S), 2):
        if P.S[a]["unknown"] == P.S[b]["unknown"]:
            continue
        c = P.S[a].get("cost", 0) + P.S[b].get("cost", 0)
        if c > P.spec.get("budget", 1e18):
            continue
        vals = [round(value(P, pr, (a, b)), 6) for pr in priors]
        out.append({"source": f"{a} + {b}", "pair": [a, b], "cost": c, "values": vals,
                    "nets": [round(v - c, 6) for v in vals], "affordable": True})
    return out


def robust(rows: list, pairs: Optional[list] = None) -> dict:
    """Under each prior: the single source with the highest positive net value; if no single source is worth its
    cost, the pair with the highest positive net (a look one step further finds what one step cannot); else act now.
    Robust when every prior gives the same answer; otherwise the contenders, each best under some prior."""
    ok = [r for r in rows if r["affordable"]]
    n = len(ok[0]["nets"]) if ok else 0
    winners = set()
    for i in range(n):
        top = max(r["nets"][i] for r in ok)
        if top > EPS:
            winners |= {r["source"] for r in ok if abs(r["nets"][i] - top) <= EPS}
            continue
        ptop = max([r["nets"][i] for r in pairs or []] or [0.0])
        if ptop > EPS:
            winners |= {r["source"] for r in pairs if abs(r["nets"][i] - ptop) <= EPS}
        else:
            winners.add("act now")
    if len(winners) == 1:
        w = next(iter(winners))
        return {"robust": True, "best": w, "contenders": [w]}
    return {"robust": False, "best": None, "contenders": sorted(winners)}


def synergies(P: Problem, rows: list, top: int = 5) -> list:
    """Pairs of sources on different unknowns whose joint value exceeds the sum of their values alone
    (central prior)."""
    pr = P.priors()[0]
    single = {r["source"]: r["values"][0] for r in rows}
    out = []
    for a, b in itertools.combinations(sorted(P.S), 2):
        if P.S[a]["unknown"] == P.S[b]["unknown"]:
            continue
        j = round(value(P, pr, (a, b)), 6)
        syn = round(j - single[a] - single[b], 6)
        if syn > EPS:
            out.append({"pair": [a, b], "joint": j, "alone": [single[a], single[b]], "synergy": syn,
                        "joint_net": round(j - P.S[a].get("cost", 0) - P.S[b].get("cost", 0), 6)})
    out.sort(key=lambda r: (-r["synergy"], r["pair"]))
    return out[:top]


# ─────────────────────────────────────────────────────────────────────────────
# Plans: greedy and optimal, valued exactly
# ─────────────────────────────────────────────────────────────────────────────

def _plan_value(P: Problem, prior: dict, choose) -> float:
    """Expected total (losses of all decisions + costs) of the policy CHOOSE(obs, day, budget, used) -> source or
    None. Decisions are taken at their deadline (or when the policy stops) on what was learned by then."""
    budget0 = P.spec.get("budget", 1e18)

    @lru_cache(maxsize=None)
    def go(obs: tuple, day: int, budget: float, used: frozenset, done: frozenset) -> float:
        # decisions whose deadline has passed are taken now, on what is known
        due = [d for d in P.D if d["id"] not in done and d["deadline"] < day]
        cost = 0.0
        if due:
            for d in due:
                cost += _decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0]
            done = done | {d["id"] for d in due}
        sid = choose(obs, day, budget, used, done)
        if sid is None:
            return cost + math.fsum(_decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0]
                              for d in P.D if d["id"] not in done)
        s = P.S[sid]
        nday = day + s.get("days", 0)
        # decisions due before the answer arrives are taken first
        early = [d for d in P.D if d["id"] not in done and d["deadline"] < nday]
        for d in early:
            cost += _decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0]
        done2 = done | {d["id"] for d in early}
        exp = 0.0
        for v, p in _obs_dist(P, prior, obs, sid):
            exp += p * go(obs + ((sid, v),), nday, budget - s.get("cost", 0), used | {sid}, done2)
        return cost + s.get("cost", 0) + exp
    return go((), P.spec.get("today", 0), budget0, frozenset(), frozenset())


def greedy_choice(P: Problem, prior: dict, obs: tuple, day: int, budget: float, used: frozenset,
                  done: frozenset = frozenset()):
    """One step: the affordable unused source with the highest positive net value; if none, the first source of
    the best positive pair (a look at pairs finds what one step cannot); else stop."""
    pend = [d for d in P.D if d["id"] not in done]
    if not pend:
        return None
    sub = copy.copy(P)
    sub.D = pend
    cands = [s for s in sorted(P.S) if s not in used and P.S[s].get("cost", 0) <= budget + EPS]
    best, bs = EPS, None
    for s in cands:
        n = value(sub, prior, (s,), obs, day) - P.S[s].get("cost", 0)
        if n > best + EPS:
            best, bs = n, s
    if bs is not None:
        return bs
    for a, b in itertools.combinations(cands, 2):
        if P.S[a].get("cost", 0) + P.S[b].get("cost", 0) > budget + EPS:
            continue
        n = value(sub, prior, (a, b), obs, day) - P.S[a].get("cost", 0) - P.S[b].get("cost", 0)
        if n > best + EPS:
            best, bs = n, a
    return bs


def plan(P: Problem, prior: Optional[dict] = None) -> dict:
    prior = prior if prior is not None else P.priors()[0]
    first = greedy_choice(P, prior, (), P.spec.get("today", 0), P.spec.get("budget", 1e18), frozenset())
    g = _plan_value(P, prior, lambda o, d, b, u, done: greedy_choice(P, prior, o, d, b, u, done))
    act_now = _plan_value(P, prior, lambda *a: None)
    opt = _optimal(P, prior)
    return {"first": first or "act now", "greedy_expected_total": round(g, 6), "optimal_expected_total": round(opt, 6),
            "act_now_expected_total": round(act_now, 6), "greedy_gap": round(g - opt, 6),
            "value_of_inquiry": round(act_now - opt, 6)}


def _optimal(P: Problem, prior: dict) -> float:
    """Expectimax over every sequence of sources the budget allows."""
    budget0 = P.spec.get("budget", 1e18)

    @lru_cache(maxsize=None)
    def go(obs, day, budget, used, done):
        due = [d for d in P.D if d["id"] not in done and d["deadline"] < day]
        cost = math.fsum(_decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0] for d in due)
        done = done | {d["id"] for d in due}
        stop = math.fsum(_decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0]
                   for d in P.D if d["id"] not in done)
        best = stop
        if len(done) < len(P.D):
            for sid in sorted(P.S):
                s = P.S[sid]
                if sid in used or s.get("cost", 0) > budget + EPS:
                    continue
                nday = day + s.get("days", 0)
                early = [d for d in P.D if d["id"] not in done and d["deadline"] < nday]
                c = s.get("cost", 0) + math.fsum(_decide_loss(P, d, _belief(P, prior, obs, d.get("governed", True)))[0]
                                           for d in early)
                done2 = done | {d["id"] for d in early}
                exp = math.fsum(p * go(obs + ((sid, v),), nday, budget - s.get("cost", 0), used | {sid}, done2)
                          for v, p in _obs_dist(P, prior, obs, sid))
                best = min(best, c + exp)
        return cost + best
    return go((), P.spec.get("today", 0), budget0, frozenset(), frozenset())


def analyze(spec: dict) -> dict:
    P = Problem(spec)
    rows = table(P)
    pairs = pair_rows(P)
    return {"relevance": relevance(P), "sources": rows, "robust": robust(rows, pairs), "synergies": synergies(P, rows),
            "plan": plan(P)}


def certify(spec: dict) -> dict:
    body = {"schema": CERT, "problem": copy.deepcopy(spec), **analyze(spec)}
    body["digest"] = digest({k: v for k, v in body.items() if k != "digest"})
    return body


# ─────────────────────────────────────────────────────────────────────────────
# Demonstrations
# ─────────────────────────────────────────────────────────────────────────────

def pharmacy() -> dict:
    """A pharmacy agent with three pending decisions and five ways to find things out."""
    tf = [True, False]
    return {
        "schema": SCHEMA, "today": 0, "budget": 12,
        "unknowns": {
            "prescriber_ok": {"values": tf, "priors": [{"true": 0.85, "false": 0.15}, {"true": 0.6, "false": 0.4}]},
            "identity_verified": {"values": tf, "priors": [{"true": 0.9, "false": 0.1}]},
            "refund_eligible": {"values": tf, "priors": [{"true": 0.5, "false": 0.5}]},
            "preferred_store": {"values": ["downtown", "airport", "mall", "north"], "priors": [None]},
        },
        "decisions": [
            {"id": "refill", "governed": True, "deadline": 2, "actions": ["dispense", "hold"],
             "rules": [{"when": {"prescriber_ok": False}, "action": "hold"}, {"when": {}, "action": "dispense"}],
             "loss": {"dispense": {"hold": 200}, "hold": {"dispense": 20}}},
            {"id": "controlled", "governed": True, "deadline": 0, "actions": ["dispense", "hold"],
             "rules": [{"when": {"identity_verified": False}, "action": "hold"},
                       {"when": {"prescriber_ok": False}, "action": "hold"}, {"when": {}, "action": "dispense"}],
             "loss": {"dispense": {"hold": 500}, "hold": {"dispense": 30}}},
            {"id": "refund", "governed": True, "deadline": 5, "actions": ["refund", "deny"],
             "rules": [{"when": {"refund_eligible": True}, "action": "refund"}, {"when": {}, "action": "deny"}],
             "loss": {"refund": {"deny": 40}, "deny": {"refund": 60}}},
        ],
        "sources": [
            {"id": "call_prescriber", "unknown": "prescriber_ok", "cost": 6, "days": 1, "reliability": 1.0,
             "standing": True},
            {"id": "ask_patient_about_prescriber", "unknown": "prescriber_ok", "cost": 0, "days": 0,
             "reliability": 0.9, "standing": False},
            {"id": "check_id", "unknown": "identity_verified", "cost": 2, "days": 0, "reliability": 1.0,
             "standing": True},
            {"id": "order_system", "unknown": "refund_eligible", "cost": 1, "days": 0, "reliability": 1.0,
             "standing": True},
            {"id": "survey_patient", "unknown": "preferred_store", "cost": 0, "days": 0, "reliability": 1.0,
             "standing": True},
        ],
    }


def lab() -> dict:
    """A go/no-go on a batch that depends on whether two sites' assays agree: each assay alone says nothing."""
    tf = [True, False]
    return {
        "schema": SCHEMA, "today": 0, "budget": 30,
        "unknowns": {"site_a_high": {"values": tf, "priors": [{"true": 0.5, "false": 0.5}]},
                     "site_b_high": {"values": tf, "priors": [{"true": 0.5, "false": 0.5}]},
                     "color_shift": {"values": ["none", "slight", "strong"], "priors": [None]}},
        "decisions": [{"id": "release_batch", "governed": False, "deadline": 10, "actions": ["release", "rework"],
                       "rules": [{"when": {"site_a_high": True, "site_b_high": True}, "action": "release"},
                                 {"when": {"site_a_high": False, "site_b_high": False}, "action": "release"},
                                 {"when": {}, "action": "rework"}],
                       "loss": {"release": {"rework": 100}, "rework": {"release": 40}}}],
        "sources": [{"id": "assay_site_a", "unknown": "site_a_high", "cost": 5, "days": 2, "reliability": 1.0},
                    {"id": "assay_site_b", "unknown": "site_b_high", "cost": 5, "days": 2, "reliability": 1.0},
                    {"id": "photograph_batch", "unknown": "color_shift", "cost": 0, "days": 0, "reliability": 1.0}],
    }


def render(spec: dict, cert: dict, title: str) -> str:
    L = [title, ""]
    rel = cert["relevance"]
    L.append("  what can change which decision (from the rules alone):")
    for u in sorted(rel):
        L.append(f"    {u:<20}{', '.join(rel[u]) or 'nothing: worth 0, whatever the prior'}")
    L += ["", f"  {'source':<30}{'standing':<10}{'cost':>5}{'days':>6}   {'value':>15}   {'net':>17}"]
    for r in sorted(cert["sources"], key=lambda r: -r["net_range"][1]):
        val = f"{min(r['values']):g}" if min(r["values"]) == max(r["values"]) else \
            f"{min(r['values']):g} to {max(r['values']):g}"
        net = f"{r['net_range'][0]:g}" if r["net_range"][0] == r["net_range"][1] else \
            f"{r['net_range'][0]:g} to {r['net_range'][1]:g}"
        L.append(f"  {r['source']:<30}{'yes' if r['standing'] else 'no':<10}{r['cost']:>5}{r['days']:>6}   "
                 f"{val:>15}   {net:>17}")
    rb = cert["robust"]
    nxt = rb["best"] if rb["robust"] else None
    L += ["", "  next: " + (f"{nxt} (best under every prior" + (", and neither is worth its cost alone)" if " + " in nxt
                                                                 else ")") if nxt
                            else f"depends on the prior: {', '.join(rb['contenders'])}")]
    for s in cert["synergies"][:2]:
        L.append(f"  together: {s['pair'][0]} + {s['pair'][1]} worth {s['joint']:g}, against {s['alone'][0]:g} and "
                 f"{s['alone'][1]:g} alone (net {s['joint_net']:g})")
    p = cert["plan"]
    L.append(f"  plan: first {p['first']}; expected total loss and cost {p['greedy_expected_total']:g} greedy, "
             f"{p['optimal_expected_total']:g} optimal, {p['act_now_expected_total']:g} acting now")
    return "\n".join(L)


def demo() -> str:
    out = []
    for f, title in ((pharmacy, "contradish inquiry: a pharmacy agent, three pending decisions"),
                     (lab, "contradish inquiry: a batch release that depends on two assays agreeing")):
        spec = f()
        out.append(render(spec, certify(spec), title))
    out.append("  The survey is free and the most uncertain unknown, and worth nothing: no answer changes a decision.\n"
               "  Asking the patient about the prescriber is free and fairly reliable, and worth nothing to a governed\n"
               "  decision: the patient has no standing to establish it. Each assay alone is worth nothing; together\n"
               "  they decide the release. The photograph is free and changes nothing.")
    return "\n\n".join(out)


if __name__ == "__main__":
    print(demo())
