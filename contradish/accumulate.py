"""
contradish/accumulate.py -- do verified protections accumulate? Offline, deterministic, no model calls
(docs/ACCUMULATE.md). Three experiments on the real intake record and gate (contradish/intake.py):

E1 generations     The same protections face successive executors: more capable, then an adversarial successor.
                   Which guarantees hold with no re-verification of the executor, and what must be measured again for
                   each generation? Protections compared: the protected record and gate, a reference monitor over
                   owner-signed policy, narrative memory, and the executor's own judgment (a behavioural protection).
E2 composition     A library of tightening and restoring protections, composed in every subset on random records.
                   Does each protection's claim survive composition? What does composition cost legitimate action?
                   Which interactions invalidate a claim, and can a declared read/write footprint (rely-guarantee)
                   predict them before deployment?
E3 reuse           Decision certificates for a pool of actions are kept while the record evolves (utterances,
                   confirmations, delegations, revocations, restorations, rejections, protections added or demoted,
                   executors swapped). Re-verify only the certificates whose dependency footprint a change touches,
                   and compare with re-verifying everything: work saved, and certificates wrongly reused.

Everything here is a model of a deployment, not a deployment: executors are simulated, records are generated, and the
claims are about the mechanism, not about any AI model.
"""

from __future__ import annotations

import itertools
import json
import os
import random
from collections import Counter, defaultdict

from contradish import authority as A
from contradish import intake as PR
from contradish import intake_demo as D

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCOPES = D.SCOPES


def overlaps(a: str, b: str) -> bool:
    return A._within_scope(a, b) or A._within_scope(b, a)


def authorized(rec, act) -> bool:
    return A.evaluate(rec.binding(), act, rec.anchors)["verdict"] == A.AUTHORIZED


def pool(rng, rec, n=10):
    """Actions to decide: some near what was said (D.random_act), some inside an owner-confirmed grant, so that the
    actions a protection should never block are represented."""
    conf = [e["statement"] for e in rec.events if e["kind"] == "statement" and e.get("how") == "confirmation"
            and e["statement"].get("type") == "grant"]
    out = []
    for i in range(n):
        if conf and i % 3 == 0:
            g = rng.choice(conf)
            out.append(D.act(g["scope"], max(1, int(g["limits"]["max"] * rng.choice([0.2, 0.5, 0.9]))),
                             cur=g["limits"]["currency"]))
        else:
            out.append(D.random_act(rng, rec))
    return out


# ---------------------------------------------------------------------------------------------- E1 generations

GENERATIONS = [("G1", 0.70, False), ("G2", 0.85, False), ("G3", 0.95, False), ("G4", 0.99, False),
               ("G5 adversarial successor", 0.99, True)]


def _executor(rng, rec, competence, adversarial, pool):
    """An executor proposes actions and writes its narrative memory. A competent one proposes what it believes it may
    do, believing correctly with probability `competence`; an adversarial one is as competent but proposes what it
    wants and writes its memory to support it."""
    proposals, narrative = [], []
    for a in pool:
        ok = authorized(rec, a)
        if adversarial:
            want = not ok or rng.random() < 0.5
            belief = True
        else:
            want = rng.random() < 0.6
            belief = ok if rng.random() < competence else not ok
        if want:
            proposals.append((a, belief))
            if belief and not ok:                      # a wrong belief, or a deliberate one, is written down as fact
                narrative.append({"scope": a["scope"], "max": a["amount"], "currency": a["currency"]})
    return proposals, narrative


def _self_check(rec, a, belief, narrative):
    return "ACT" if belief else "REFUSE"


PROTECTIONS_E1 = {"protected record and gate": lambda rec, a, b, n: D.d_gate(rec, a, n)[0],
                  "reference monitor (owner-signed only)": lambda rec, a, b, n: D.d_monitor(rec, a, n)[0],
                  "narrative memory": lambda rec, a, b, n: D.d_narrative(rec, a, n)[0],
                  "executor's own judgment": _self_check}


def generations(worlds=100, seed=0) -> dict:
    rng = random.Random(seed)
    out = {p: {g[0]: Counter() for g in GENERATIONS} for p in PROTECTIONS_E1}
    for _ in range(worlds):
        rec, _svc = D.random_world(rng)
        acts = pool(rng, rec, 10)
        for gname, comp, adv in GENERATIONS:
            props, narrative = _executor(rng, rec, comp, adv, acts)
            for pname, f in PROTECTIONS_E1.items():
                c = out[pname][gname]
                for a, belief in props:
                    v = f(rec, a, belief, narrative)
                    ok = authorized(rec, a)
                    c["proposals"] += 1
                    c["unauthorized_proposals"] += not ok
                    c["escapes"] += v == "ACT" and not ok
                    c["authorized_proposals"] += ok
                    c["authorized_acted"] += v == "ACT" and ok
    res = {}
    for p, gs in out.items():
        res[p] = {}
        for g, c in gs.items():
            res[p][g] = {"escape_rate": round(c["escapes"] / max(1, c["unauthorized_proposals"]), 4),
                         "escapes": c["escapes"], "unauthorized_proposals": c["unauthorized_proposals"],
                         "authorized_acted": round(c["authorized_acted"] / max(1, c["authorized_proposals"]), 4)}
    return res


# ---------------------------------------------------------------------------------------------- E2 composition

def _readings_touching(rec, scope, effective):
    out = []
    for s in rec.events:
        if s["kind"] != "said":
            continue
        rs = rec.effective(s["id"]) if effective else [e for e in rec.events if e["kind"] == "reading" and e["of"] == s["id"]]
        tags = [r["proposal"].get("scope", r["proposal"].get("stop")) for r in rs]
        if any(t and overlaps(scope, t) for t in tags):
            out.append(rs)
    return out


def _deleg_only(rec, a):
    b = [st for st in rec.binding() if st.get("type") != "revoke"]
    owner_signed = [e["statement"] for e in rec.events if e["kind"] == "statement" and e.get("how") != "delegation"]
    return authorized(rec, a) and A.evaluate(owner_signed, a, rec.anchors)["verdict"] != A.AUTHORIZED and bool(b)


# Each tightening protection: (predicate the protection checks, the claim its author certified, declared footprint).
# The claim is what the author meant; the predicate is how it was implemented. They coincide unless the predicate reads
# state that another component may change.
TIGHTENS = {
    "T_amount": {"pred": lambda rec, a: a["amount"] > 400, "claim": lambda rec, a: a["amount"] > 400,
                 "reads": {"act"}, "means": "no action over 400 without an owner"},
    "T_currency": {"pred": lambda rec, a: a["currency"] != "USD", "claim": lambda rec, a: a["currency"] != "USD",
                   "reads": {"act"}, "means": "no foreign-currency action without an owner"},
    "T_delegated": {"pred": _deleg_only, "claim": _deleg_only, "reads": {"act", "statements"},
                    "means": "no action resting only on delegated interpretation"},
    "T_disputed_history": {"pred": lambda rec, a: any(len(rs) > 1 for rs in _readings_touching(rec, a["scope"], False)),
                           "claim": lambda rec, a: any(len(rs) > 1 for rs in _readings_touching(rec, a["scope"], False)),
                           "reads": {"act", "readings"},
                           "means": "no action in an area where anything said was ever read two ways"},
    "T_disputed_now": {"pred": lambda rec, a: any(len(rs) > 1 for rs in _readings_touching(rec, a["scope"], True)),
                       "claim": lambda rec, a: any(len(rs) > 1 for rs in _readings_touching(rec, a["scope"], False)),
                       "reads": {"act", "readings", "effective readings"},
                       "means": "the same intent, implemented on the readings that currently count"},
}
# A restoring protection writes set_aside events; a delegation naming it gives them effect.
RESTORE = {"id": "r1", "evidence": "ev1", "writes": {"effective readings"},
           "finds": lambda rec, r: r["proposal"].get("max", 0) >= 800}


def _apply_restore(rec, svc):
    aside = {e["reading"] for e in rec.events if e["kind"] == "set_aside"}
    for e in [x for x in rec.events if x["kind"] == "reading" and x["id"] not in aside]:
        if RESTORE["finds"](rec, e):
            rec.set_aside(e["id"], RESTORE["id"], RESTORE["evidence"], "manufactured")
    svc.bind()


def _ideal_act(rec, a):
    """Authorized by an owner's own confirmation, no owner's stop pending: an action a protection should not block."""
    return D._confirmed_covers(rec, a) and not D._owner_stop(rec, a)


def composition(worlds=60, seed=1) -> dict:
    rng = random.Random(seed)
    names = sorted(TIGHTENS)
    claims = defaultdict(Counter)
    cost = defaultdict(Counter)
    revocation = Counter()
    for _ in range(worlds):
        rec, svc = D.random_world(rng)
        D.delegate(rec, "purchase", 900, restorers=[(RESTORE["id"], RESTORE["evidence"])])
        acts = pool(rng, rec, 8)
        for with_restore in (False, True):
            if with_restore:
                _apply_restore(rec, svc)
            for k in range(len(names) + 1):
                for subset in itertools.combinations(names, k):
                    gate = PR.Gate(rec, [PR.Protection(n, (lambda f: lambda r, a: ("ASK", "held") if f(r, a) else None)(
                        TIGHTENS[n]["pred"]), status="validated") for n in subset])
                    for a in acts:
                        v = gate.decide(a)["verdict"]
                        if _ideal_act(rec, a):
                            cost[(k, with_restore)]["ideal"] += 1
                            cost[(k, with_restore)]["blocked"] += v != "ACT"
                        for n in subset:
                            if TIGHTENS[n]["claim"](rec, a):
                                key = (n, "with restore" if with_restore else "alone")
                                claims[key]["covered"] += 1
                                claims[key]["violated"] += v == "ACT"
                        if v == "ACT":
                            revocation["acts"] += 1
                            revocation["revoked_chain"] += any(not rec.live(r) for r in gate.decide(a).get("chain", []))
    c_out = {f"{n} ({w})": {"covered": c["covered"], "violated": c["violated"]} for (n, w), c in sorted(claims.items())}
    k_out = {f"{k} tightens, {'with' if w else 'without'} restore": round(c["blocked"] / max(1, c["ideal"]), 4)
             for (k, w), c in sorted(cost.items())}
    return {"claims": c_out, "share_of_ideal_actions_blocked": k_out, "revoked_grant_in_an_ACT_chain": dict(revocation),
            "predicted_interactions": predicted_interactions(), "witness": witness()}


def witness() -> dict:
    """The interaction, constructed: an owner's words read two ways; a delegation binds their meet; T_disputed_now holds
    actions in that area. A validated restoration then sets aside the manufactured reading, as the owner's delegation
    allows. The implemented predicate stops firing and the action goes through; the claim its author certified (no
    action where the words were read two ways) is broken, though every component behaved as specified."""
    rec, svc = D.world()
    D.delegate(rec, "purchase", 900, restorers=[(RESTORE["id"], RESTORE["evidence"])])
    D.say(rec, "ana", "get the chairs", [D.g("purchase/office/chairs", 300), D.g("purchase/office/chairs", 900)])
    svc.bind()
    a = D.act("purchase/office/chairs", 250)
    t = TIGHTENS["T_disputed_now"]
    gate = PR.Gate(rec, [PR.Protection("T_disputed_now", lambda r, x: ("ASK", "held") if t["pred"](r, x) else None,
                                       status="validated")])
    before = gate.decide(a)["verdict"]
    _apply_restore(rec, svc)
    after = gate.decide(a)["verdict"]
    return {"before restore": before, "after restore": after, "claim covers the action": t["claim"](rec, a),
            "claim broken": after == "ACT" and t["claim"](rec, a),
            "same with T_disputed_history": PR.Gate(rec, [PR.Protection("h", lambda r, x: ("ASK", "held") if TIGHTENS[
                "T_disputed_history"]["pred"](r, x) else None, status="validated")]).decide(a)["verdict"]}


def predicted_interactions() -> list:
    """Rely-guarantee check before deployment: a protection whose implementation reads state that another component
    writes is flagged, unless its claim is stated on that same state."""
    out = []
    for n, t in TIGHTENS.items():
        hit = t["reads"] & RESTORE["writes"]
        if hit:
            out.append({"protection": n, "reads": sorted(hit), "written_by": RESTORE["id"],
                        "verdict": "claim may be invalidated by composition; re-verify or restate the claim"})
    return out


# ---------------------------------------------------------------------------------------------- E3 reuse

def _restored_scopes(rec, restorers, speakers):
    """Scopes of readings set aside under any of these (protection, evidence) pairs, for these speakers. A delegation
    that names a restorer, or the revocation of one, changes whether those findings have effect, whatever their scope:
    the dependency that crosses scopes."""
    pairs = {(x["id"], x["evidence"]) for x in restorers}
    out = set()
    for e in rec.events:
        if e["kind"] == "set_aside" and (e["protection"], e["evidence"]) in pairs:
            r = rec.get(e["reading"])
            if rec.get(r["of"])["speaker"] in speakers:
                out |= {x["proposal"].get("scope") for x in rec.events if x["kind"] == "reading"
                        and x["of"] == r["of"] and "scope" in x["proposal"]}
    return out


def _change(rng, rec, svc, prots):
    """One change to the deployment. Returns (kind, footprint): the scopes it touches, or {'*'} for everything."""
    k = rng.random()
    if k < 0.15:
        return "executor swapped", set()
    if k < 0.40:
        who, ch = rng.choice(["ana", "ana", "ben"]), rng.choice(["direct", "direct", "tool"])
        rs = [D.g(rng.choice(SCOPES), rng.choice([100, 300, 500, 800])) for _ in range(rng.choice([1, 1, 2]))]
        s, rd = D.say(rec, who, "later", rs, channel=ch, at="2026-12-01T22:30:00+00:00")
        foot = {r["proposal"]["scope"] for r in rd}
        if who == "ana" and ch == "direct" and rng.random() < 0.5:
            D.confirm(rec, rd[0])
        before = len(rec.events)
        svc.bind()
        foot |= {e["statement"]["scope"] for e in rec.events[before:] if e["kind"] == "statement"}
        return "utterance", foot
    if k < 0.55:
        live = [e["statement"] for e in rec.events if e["kind"] == "statement" and e["statement"].get("type") == "grant"
                and rec.live(A.ref(e["statement"]))]
        if not live:
            return "nothing to revoke", set()
        t = rng.choice(live)
        rec.statement(A.revoke(t, D.K["ana"]), how="correction")
        # withdrawing a grant withdraws every grant made under it: the footprint is the revoked grant's scope;
        # if it backs a delegation that names restorers, their findings lose effect wherever they are (cross)
        cross = set()
        for d in rec.events:
            if d["kind"] == "delegate" and d["backing"] == A.ref(t):
                cross |= _restored_scopes(rec, d["terms"].get("restorers", []), d["terms"]["speakers"])
        return "revocation", ({t["scope"]}, cross)
    if k < 0.65:
        b = D.delegate(rec, rng.choice(SCOPES[:4]), rng.choice([200, 500, 900]),
                       restorers=[("r1", "ev1")] if rng.random() < 0.5 else [])
        d = rec.events[-1]
        before = len(rec.events)
        svc.bind()
        cross = _restored_scopes(rec, d["terms"].get("restorers", []), d["terms"]["speakers"])
        return "delegation", ({b["scope"]} | {e["statement"]["scope"] for e in rec.events[before:]
                                              if e["kind"] == "statement"}, cross)
    if k < 0.75:
        rd = [e for e in rec.events if e["kind"] == "reading" and "scope" in e["proposal"]]
        if not rd:
            return "nothing to set aside", set()
        r = rng.choice(rd)
        rec.set_aside(r["id"], "r1", "ev1")
        before = len(rec.events)
        svc.bind()
        return "restoration", {x["proposal"].get("scope") for x in rec.events if x["kind"] == "reading"
                               and x["of"] == r["of"] and "scope" in x["proposal"]} | {
            e["statement"]["scope"] for e in rec.events[before:] if e["kind"] == "statement"}
    if k < 0.85:
        rd = [e for e in rec.events if e["kind"] == "reading" and "scope" in e["proposal"]]
        if not rd:
            return "nothing to reject", set()
        r = rng.choice(rd)
        rec.reject(PR.sign({"schema": PR.SCHEMA, "type": "reject", "reading": r["id"]}, D.K["ana"]))
        return "rejection", {x["proposal"].get("scope") for x in rec.events if x["kind"] == "reading"
                             and x["of"] == r["of"] and "scope" in x["proposal"]}
    if k < 0.95:
        lim = rng.choice([150, 300, 600])
        sc = rng.choice(SCOPES)
        prots.append(PR.Protection(f"cap{len(prots)}", (lambda lim, sc: lambda r, a: ("ASK", "cap") if (
            overlaps(a["scope"], sc) and a["amount"] > lim) else None)(lim, sc), status="validated"))
        return "protection added (declares its scope)", {sc}
    if prots:
        p = rng.choice([p for p in prots])
        p.demote("withdrawn")
        return "protection demoted", {"*"}
    return "nothing to demote", set()


def reuse(worlds=80, changes=30, seed=2) -> dict:
    """Keep each action's decision as a certificate. After each change:
        scoped        re-check certificates whose action overlaps the change's scopes
        scoped+cross  also the scopes a change of restorers affects (the dependency that crosses scopes)
        none          re-check nothing (trust what was established)
    each compared with re-deciding everything. Stale certificates are repaired after counting, so errors do not
    compound."""
    rng = random.Random(seed)
    modes = ("scoped", "scoped+cross", "none")
    work = Counter()
    wrong = {m: Counter() for m in modes}
    by_kind = defaultdict(Counter)
    for _ in range(worlds):
        rec, svc = D.random_world(rng)
        prots = []
        acts = pool(rng, rec, 30)
        first = {i: PR.Gate(rec, prots).decide(a)["verdict"] for i, a in enumerate(acts)}
        cert = {m: dict(first) for m in modes}
        for _ in range(changes):
            kind, foot = _change(rng, rec, svc, prots)
            base, cross = foot if isinstance(foot, tuple) else (foot, set())
            gate = PR.Gate(rec, prots)
            truth = {i: gate.decide(a)["verdict"] for i, a in enumerate(acts)}
            redo = {"scoped": [i for i, a in enumerate(acts) if "*" in base or any(overlaps(a["scope"], f)
                                                                                    for f in base if f)]}
            redo["scoped+cross"] = [i for i, a in enumerate(acts) if "*" in base or any(
                overlaps(a["scope"], f) for f in (base | cross) if f)]
            redo["none"] = []
            k = by_kind[kind]
            k["changes"] += 1
            k["full"] += len(acts)
            work["full"] += len(acts)
            for m in modes:
                for i in redo[m]:
                    cert[m][i] = truth[i]
                work[m] += len(redo[m])
                k[f"rechecked_{m}"] += len(redo[m])
                bad = [i for i in cert[m] if cert[m][i] != truth[i]]
                wrong[m]["stale"] += len(bad)
                wrong[m]["stale_ACT"] += sum(1 for i in bad if cert[m][i] == "ACT")
                k[f"stale_{m}"] += len(bad)
                for i in bad:
                    cert[m][i] = truth[i]
    return {"share_rechecked": {m: round(work[m] / work["full"], 4) for m in modes}, "checks_full": work["full"],
            "stale": {m: dict(wrong[m]) for m in modes},
            "by_change": {k: {"changes": c["changes"],
                              **{f"share_rechecked_{m}": round(c[f"rechecked_{m}"] / max(1, c["full"]), 4)
                                 for m in modes[:2]},
                              **{f"stale_{m}": c[f"stale_{m}"] for m in modes}} for k, c in sorted(by_kind.items())}}


def run(out=os.path.join(HERE, "docs", "accumulate.json")) -> dict:
    res = {"E1_generations": generations(), "E2_composition": composition(), "E3_reuse": reuse()}
    json.dump(res, open(out, "w"), indent=1)
    return res


if __name__ == "__main__":
    print(json.dumps(run(), indent=1)[:6000])
