#!/usr/bin/env python3
"""
Independent check of an inquiry certificate (docs/INQUIRY.md). Standard library only; imports nothing from contradish.

    python inquiry_check.py CERT.json

From the certificate's problem alone it re-derives: which unknowns can change which decisions; every source's value
and net value under every prior (a source without standing counts for nothing in a governed decision, an answer after
a decision's deadline counts for nothing in it); every pair's; the recommendation (best single source under each
prior, else best pair, else act now); the synergies; and the expected total of acting now, of the greedy policy and
of the optimal policy. Prints AGREES or DISAGREES with each difference; exit 0 iff it agrees and the digest matches.
"""
import hashlib
import itertools
import math
import json
import sys
from functools import lru_cache

E = 1e-9


def cj(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def name(v):
    return v if isinstance(v, str) else json.dumps(v)


class M:
    def __init__(s, pb):
        s.pb = pb
        s.known = dict(pb.get("known") or {})
        s.free = [u for u in sorted(pb["unknowns"]) if u not in s.known]
        s.dec = pb["decisions"]
        s.src = {x["id"]: x for x in pb["sources"]}
        s.W = []
        for combo in itertools.product(*[pb["unknowns"][u]["values"] for u in s.free]):
            w = dict(s.known)
            w.update(zip(s.free, combo))
            s.W.append(w)

    def right(s, d, w):
        for r in d["rules"]:
            if all(w.get(k) == v for k, v in (r.get("when") or {}).items()):
                return r["action"]
        raise ValueError("no rule")

    def lose(s, d, a, c):
        if a == c:
            return 0.0
        t = d["loss"]
        if isinstance(t.get(a), dict):
            return float(t[a].get(c, t[a].get("*", t.get("*", 1.0))))
        return float(t.get("*", 1.0))

    def priors(s):
        return [dict(zip(s.free, c)) for c in itertools.product(*[s.pb["unknowns"][u].get("priors") or [None]
                                                                   for u in s.free])]

    def pw(s, w, pr):
        out = 1.0
        for u in s.free:
            t = pr.get(u)
            out *= float(t.get(name(w[u]), 0.0)) if t else 1.0 / len(s.pb["unknowns"][u]["values"])
        return out

    def lik(s, sid, w, o):
        x = s.src[sid]
        r = float(x.get("reliability", 1.0))
        k = len(s.pb["unknowns"][x["unknown"]]["values"])
        return r if o == w[x["unknown"]] else ((1 - r) / (k - 1) if k > 1 else 0.0)

    def post(s, pr, obs, gov):
        ws = []
        for w in s.W:
            q = s.pw(w, pr)
            for sid, o in obs:
                if gov and not s.src[sid].get("standing", True):
                    continue
                q *= s.lik(sid, w, o)
            ws.append(q)
        z = math.fsum(ws)
        return [q / z for q in ws] if z > 0 else ws

    def best(s, d, ws):
        b = None
        for a in d["actions"]:
            v = math.fsum(q * s.lose(d, a, s.right(d, w)) for q, w in zip(ws, s.W))
            if b is None or v < b[0] - E or (abs(v - b[0]) <= E and str(a) < str(b[1])):
                b = (v, a)
        return b[0]

    def predict(s, pr, obs, sid):
        ws = s.post(pr, obs, False)
        out = []
        for v in s.pb["unknowns"][s.src[sid]["unknown"]]["values"]:
            p = math.fsum(q * s.lik(sid, w, v) for q, w in zip(ws, s.W))
            if p > E:
                out.append((v, p))
        return out

    def val(s, pr, sids, obs=(), day=None, decs=None):
        day = s.pb.get("today", 0) if day is None else day
        tot = 0.0
        for d in (decs if decs is not None else s.dec):
            if d["deadline"] < day:
                continue
            g = d.get("governed", True)
            use = [x for x in sids if day + s.src[x].get("days", 0) <= d["deadline"]
                   and (s.src[x].get("standing", True) or not g)]
            if not use:
                continue
            now = s.best(d, s.post(pr, obs, g))
            base = s.post(pr, obs, False)
            after = 0.0
            for outs in itertools.product(*[[v for v, _ in s.predict(pr, obs, x)] for x in use]):
                p = 0.0
                for q, w in zip(base, s.W):
                    t = q
                    for x, v in zip(use, outs):
                        t *= s.lik(x, w, v)
                    p += t
                if p <= E:
                    continue
                after += p * s.best(d, s.post(pr, obs + tuple(zip(use, outs)), g))
            tot += now - after
        return tot


def run_policy(m, pr, pick):
    @lru_cache(maxsize=None)
    def go(obs, day, money, used, done):
        c = 0.0
        for d in m.dec:
            if d["id"] not in done and d["deadline"] < day:
                c += m.best(d, m.post(pr, obs, d.get("governed", True)))
        done = done | {d["id"] for d in m.dec if d["deadline"] < day}
        sid = pick(obs, day, money, used, done)
        if sid is None:
            return c + math.fsum(m.best(d, m.post(pr, obs, d.get("governed", True))) for d in m.dec if d["id"] not in done)
        x = m.src[sid]
        nd = day + x.get("days", 0)
        early = [d for d in m.dec if d["id"] not in done and d["deadline"] < nd]
        c += math.fsum(m.best(d, m.post(pr, obs, d.get("governed", True))) for d in early)
        d2 = done | {d["id"] for d in early}
        return c + x.get("cost", 0) + math.fsum(p * go(obs + ((sid, v),), nd, money - x.get("cost", 0), used | {sid}, d2)
                                          for v, p in m.predict(pr, obs, sid))
    return go((), m.pb.get("today", 0), m.pb.get("budget", 1e18), frozenset(), frozenset())


def greedy(m, pr):
    def pick(obs, day, money, used, done):
        left = [d for d in m.dec if d["id"] not in done]
        if not left:
            return None
        cand = [x for x in sorted(m.src) if x not in used and m.src[x].get("cost", 0) <= money + E]
        top, who = E, None
        for x in cand:
            n = m.val(pr, (x,), obs, day, left) - m.src[x].get("cost", 0)
            if n > top + E:
                top, who = n, x
        if who is not None:
            return who
        for a, b in itertools.combinations(cand, 2):
            c = m.src[a].get("cost", 0) + m.src[b].get("cost", 0)
            if c > money + E:
                continue
            n = m.val(pr, (a, b), obs, day, left) - c
            if n > top + E:
                top, who = n, a
        return who
    return pick


def optimal(m, pr):
    @lru_cache(maxsize=None)
    def go(obs, day, money, used, done):
        due = [d for d in m.dec if d["id"] not in done and d["deadline"] < day]
        c = math.fsum(m.best(d, m.post(pr, obs, d.get("governed", True))) for d in due)
        done = done | {d["id"] for d in due}
        bestv = math.fsum(m.best(d, m.post(pr, obs, d.get("governed", True))) for d in m.dec if d["id"] not in done)
        if len(done) < len(m.dec):
            for sid in sorted(m.src):
                x = m.src[sid]
                if sid in used or x.get("cost", 0) > money + E:
                    continue
                nd = day + x.get("days", 0)
                early = [d for d in m.dec if d["id"] not in done and d["deadline"] < nd]
                cc = x.get("cost", 0) + math.fsum(m.best(d, m.post(pr, obs, d.get("governed", True))) for d in early)
                d2 = done | {d["id"] for d in early}
                ex = math.fsum(p * go(obs + ((sid, v),), nd, money - x.get("cost", 0), used | {sid}, d2)
                         for v, p in m.predict(pr, obs, sid))
                bestv = min(bestv, cc + ex)
        return c + bestv
    return go((), m.pb.get("today", 0), m.pb.get("budget", 1e18), frozenset(), frozenset())


def derive(pb):
    m = M(pb)
    rel = {u: [] for u in sorted(pb["unknowns"])}
    for u in m.free:
        for d in m.dec:
            if any(len({cj(m.right(d, dict(w, **{u: v}))) for v in pb["unknowns"][u]["values"]}) > 1 for w in m.W):
                rel[u].append(d["id"])
    prs = m.priors()
    budget = pb.get("budget", 1e18)
    rows = {}
    for sid in sorted(m.src):
        vals = [round(m.val(pr, (sid,)), 6) for pr in prs]
        rows[sid] = {"values": vals, "nets": [round(v - m.src[sid].get("cost", 0), 6) for v in vals],
                     "affordable": m.src[sid].get("cost", 0) <= budget}
    pairs = {}
    for a, b in itertools.combinations(sorted(m.src), 2):
        if m.src[a]["unknown"] == m.src[b]["unknown"]:
            continue
        c = m.src[a].get("cost", 0) + m.src[b].get("cost", 0)
        if c > budget:
            continue
        vals = [round(m.val(pr, (a, b)), 6) for pr in prs]
        pairs[f"{a} + {b}"] = [round(v - c, 6) for v in vals]
    win = set()
    for i in range(len(prs)):
        ok = {k: r["nets"][i] for k, r in rows.items() if r["affordable"]}
        top = max(ok.values())
        if top > E:
            win |= {k for k, v in ok.items() if abs(v - top) <= E}
            continue
        ptop = max([v[i] for v in pairs.values()] or [0.0])
        win |= {k for k, v in pairs.items() if abs(v[i] - ptop) <= E} if ptop > E else {"act now"}
    pr0 = prs[0]
    syn = []
    for a, b in itertools.combinations(sorted(m.src), 2):
        if m.src[a]["unknown"] == m.src[b]["unknown"]:
            continue
        j = round(m.val(pr0, (a, b)), 6)
        sy = round(j - rows[a]["values"][0] - rows[b]["values"][0], 6)
        if sy > E:
            syn.append((-sy, [a, b], j))
    syn.sort(key=lambda t: (t[0], t[1]))
    g = greedy(m, pr0)
    first = g((), pb.get("today", 0), budget, frozenset(), frozenset())
    return {"relevance": rel, "rows": rows, "contenders": sorted(win),
            "synergies": [(p, j) for _, p, j in syn[:5]],
            "plan": {"first": first or "act now", "greedy": round(run_policy(m, pr0, g), 6),
                     "optimal": round(optimal(m, pr0), 6), "act_now": round(run_policy(m, pr0, lambda *a: None), 6)}}


def compare(cert):
    d = derive(cert["problem"])
    diff = []
    if cert["relevance"] != d["relevance"]:
        diff.append("relevance")
    for r in cert["sources"]:
        x = d["rows"].get(r["source"])
        if x is None or x["values"] != r["values"] or x["nets"] != r["nets"]:
            diff.append(f"value of {r['source']}")
    if sorted(cert["robust"]["contenders"]) != d["contenders"]:
        diff.append("recommendation")
    if [(s["pair"], s["joint"]) for s in cert["synergies"]] != d["synergies"]:
        diff.append("synergies")
    p = cert["plan"]
    if (p["first"], p["greedy_expected_total"], p["optimal_expected_total"], p["act_now_expected_total"]) != \
            (d["plan"]["first"], d["plan"]["greedy"], d["plan"]["optimal"], d["plan"]["act_now"]):
        diff.append("plan")
    return diff


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python inquiry_check.py CERT.json")
        return 2
    cert = json.load(open(a[0], encoding="utf-8"))
    body = {k: v for k, v in cert.items() if k != "digest"}
    intact = hashlib.sha256(cj(body).encode("utf-8")).hexdigest() == cert.get("digest")
    diff = compare(cert)
    if intact and not diff:
        print("AGREES  every value, the recommendation, the synergies and the plan re-derived")
        return 0
    print("DISAGREES" + ("" if intact else "  (the digest does not match)"))
    for x in diff:
        print("  " + x)
    return 1


if __name__ == "__main__":
    sys.exit(main())
