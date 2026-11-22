"""
contradish/amendment_closure.py -- what a charter's rules of change actually
allow, over every sequence of legitimate changes.

A legitimacy certificate (charter.py) judges ONE change against the charter
in force. That is the right question for one step and the wrong question
for a governance system, because the rules of change are themselves part of
what can change. A sequence of changes, each legitimate when it is made, can
reach a state that no single legitimate change could: first make yourself a
signer for another role, then use that role's signature to rewrite the
amendment rule, then do what the charter said required unanimity. This is
the self-amendment problem of constitutional theory (Ross; Suber 1990,
"The Paradox of Self-Amendment"), and the multi-step escalation problem of
administrative access control (HRU 1976; ARBAC reachability, Li &
Tripunitara 2006, Sasturkar et al. 2011), here applied to the specification
that governs an AI agent.

THE ANALYSIS. The charter and the specification's signing roles are
abstracted into a GOVERNANCE MODEL (governance_model). The state of a
coalition C is (K, W): the roles whose signing keys C controls, and whether
C has rewritten the charter's rules of change. The moves, each one a change
that charter.legitimacy_certificate accepts, are:

  capture r   add a key C holds to role r's keys          (no behavioral effect)
  rewrite     replace the charter's procedures, grants and amendment rule
  act L       change behavior in a region whose licensing domains are L
  erode I     change what an un-anchored invariant I applies to, by
              redefining a policy name it reads

Every enabling condition is monotone in K and W, so the coalitions able to
reach a target form an up-set, described exactly by its minimal members.

THE TARGETS, each compared with what the charter DECLARES (the one-step
reading of the rules as written):

  charter       rewrite the rules of change
  keys:r        sign as role r
  act:L         change behavior licensed by L
  erode:I       empty an entrenched invariant's scope or let it lapse

A finding is raised when the EFFECTIVE authority differs from the DECLARED:
  laundering    a minimal effective coalition is not a superset of any
                declared one (fewer or different people can do it);
  delay         the fastest path takes fewer review days than declared
                (computed with review periods running one after another,
                which the chronology rule in entrenchment.py enforces);
  lock-in       nobody, not even every role together, can ever do it,
                though the charter does not declare it permanent.

THE CERTIFICATES. For each target the analysis emits:
  * for each minimal coalition, a WITNESS PLAN: the sequence of moves, each
    with its issuer, approvers and review days; the checker replays it;
  * for each maximal coalition that cannot, a CLOSURE: every state that
    coalition can reach. The checker verifies, without any search, that
    the initial state is in it, that every move from every state in it
    lands in it, and that no state in it enables the target: an inductive
    invariant (Namjoshi 2001, certifying model checking);
  * for each minimal coalition, a DELAY BOUND: a potential on its closure
    with phi(init) = 0 and phi(s') <= phi(s) + cost(s -> s') for every
    move, so no plan by that coalition is faster than its stated days;
  * the FASTEST route, by all signing roles together, with its own plan
    and potential: since every move enabled for a coalition stays enabled
    for a larger one at the same cost, no coalition is faster;
  * completeness: every coalition of signing roles is above a minimal one
    or below a maximal non-coalition (checked by enumeration).

closure_check.py checks all of this with separate code that imports nothing
from contradish.

SCOPE. The model abstracts behavior to licensing sets and assumes a
coalition can write any specification whose effects it is licensed for.
For the charter, keys and act targets every move's precondition is a
necessary condition of the corresponding legitimate change, so the model
over-approximates what a coalition can do: "C cannot reach T" is sound for
the real system (docs/ENTRENCHMENT.md, Theorem 2), and "C can reach T" is a
claim about the abstract system, which the tests realize concretely through
charter.legitimacy_certificate. Erode targets are exact only for anchored
invariants with no live names (where they are impossible, by Theorem 1);
otherwise they are marked as estimates.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import hashlib
import heapq
import itertools
from typing import Any, Optional

from contradish.policy_program import PolicyProgram, canonical_json

__all__ = ["MODEL_SCHEMA", "REPORT_SCHEMA", "governance_model", "analyze", "moves", "render"]

MODEL_SCHEMA = "contradish.governance_model/1.0"
REPORT_SCHEMA = "contradish.amendment_closure/1.0"
ATTRIBUTION = "Behavioral Update Fidelity was introduced by Michele Joseph in 2026."
MAX_ROLES = 12


def _digest(obj: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Extraction: the charter, read the way charter.legitimacy_certificate reads it
# ─────────────────────────────────────────────────────────────────────────────

def _licensing_sets(p: PolicyProgram, charter: dict) -> tuple:
    """
    (step -> distinct licensing sets over the whole space,
     invariant id -> distinct licensing sets of its action inside the invariant's scope as written).
    """
    from contradish.charter import _augment
    from contradish.symbolic import decompose
    doms = charter.get("domains") or {}
    invs = charter.get("invariants") or []
    out: dict = {k: set() for k in p.step_ids()}
    per_inv: dict = {i["id"]: set() for i in invs}
    a = _augment(p, charter)
    steps = p.step_ids() + [f"__w_{d}" for d in doms] + [f"__i_{i['id']}" for i in invs]
    for cell, norms in decompose([a], steps):
        where = {d: norms[0][f"__w_{d}"].modality == "O" for d in doms}
        lic = {k: tuple(sorted(d for d, ds in doms.items() if k in (ds.get("actions") or []) and where[d]))
               for k in p.step_ids()}
        for k in p.step_ids():
            out[k].add(lic[k])
        for i in invs:
            if norms[0][f"__i_{i['id']}"].modality == "O" and i["step"] in lic:
                per_inv[i["id"]].add(lic[i["step"]])
    return {k: sorted(v) for k, v in out.items()}, {k: sorted(v) for k, v in per_inv.items()}


def _step_reads(p: PolicyProgram) -> set:
    from contradish.anchoring import mutable_reads
    names: set = set()
    for sid, _, s in p.steps:
        for e in [s.get("when", True), s.get("allowed_when", False)] + list((s.get("args") or {}).values()):
            names |= mutable_reads(p, e)
    return names


def governance_model(version, anchor: Optional[dict] = None, hardened: bool = False) -> dict:
    """
    The abstract governance model of a specification's charter.

    `anchor`: an invariant anchor (anchoring.py); anchored invariants can only
    be eroded through their declared live names.
    `hardened`: model the three per-change rules entrenchment.py adds
    (key changes are charter amendments that also need the affected role;
    review periods run in sequence; entrenched invariants are anchored).
    """
    from contradish.anchoring import mutable_reads
    p = version.program if hasattr(version, "program") else version
    charter = copy.deepcopy(p.spec.get("charter") or {})
    doms = sorted((charter.get("domains") or {}).keys())
    grants = charter.get("grants") or {}
    roles = {}
    for r, src in sorted(p.sources.items()):
        roles[r] = {"keyed": bool(src.get("keys")), "grants": sorted(grants.get(r, []))}
    rules = []
    for r in charter.get("procedures") or []:
        ds = r.get("domains")
        rules.append({"id": r.get("id"), "applies": "any" if ds == "*" else "effects",
                      "domains": [] if ds == "*" else sorted(ds or []),
                      "approvers": sorted(r.get("approvers") or []), "min": int(r.get("approvals_min", 1)),
                      "review_days": int(r.get("review_days", 0))})
    am = charter.get("amendment") or {}
    rules.append({"id": "charter-amendment", "applies": "charter", "domains": [],
                  "approvers": sorted(am.get("approvers") or []), "min": int(am.get("approvals_min", 1)),
                  "review_days": int(am.get("review_days", 0))})
    lic, lic_inv = _licensing_sets(p, charter)
    used_by_steps = _step_reads(p)
    anchored = {a["id"]: a for a in (anchor or {}).get("invariants") or []}
    invariants = {}
    for inv in charter.get("invariants") or []:
        iid = inv["id"]
        if iid not in (charter.get("entrenched") or []):
            continue
        a = anchored.get(iid)
        if a is not None:
            reads = set(a["live"])
            for n in a["live"]:
                reads |= mutable_reads(p, n)
        elif hardened:
            reads = set(inv.get("live") or [])
            for n in list(reads):
                reads |= mutable_reads(p, n)
        else:
            reads = mutable_reads(p, inv.get("when", True))
            if inv.get("kind") == "bound":
                reads |= mutable_reads(p, inv["rhs"])
        invariants[iid] = {
            "step": inv["step"],
            "anchored": a is not None or hardened,
            "reads": sorted(reads),
            # a redefinition that no step reads changes no behavior: only "any" rules apply to it
            "silent_route": bool(reads - used_by_steps),
            # who can change the action where the invariant applies (its scope as written today)
            "licensing_sets": [list(L) for L in lic_inv.get(iid, [])] if reads else [],
        }
    acts = sorted({tuple(L) for k in lic for L in lic[k] if L})
    model = {
        "schema": MODEL_SCHEMA,
        "program_id": p.id,
        "source_digest": p.digest(),
        "roles": roles,
        "domains": doms,
        "rules": rules,
        "acts": [list(L) for L in acts],
        "entrenched": invariants,
        "semantics": {
            "key_change": "charter+role" if hardened else "any",
            "chronology": "sequential",
            "hardened": hardened,
        },
        "notes": [
            "A change to a role's keys has no behavioral effect and leaves the charter unchanged; "
            "legitimacy_certificate then applies only procedures whose domains are '*'"
            + (" (hardened: it is a charter amendment that also needs the role itself)." if hardened else "."),
            "A charter change needs the amendment rule and every '*' procedure.",
            "An effect licensed by domains L needs an issuer granted some domain in L, and every "
            "procedure whose domains include all of L, plus every '*' procedure.",
            "Entrenched invariants cannot be removed or altered; they can be emptied (eroded) by "
            "redefining a policy name they read, unless anchored.",
        ],
    }
    model["digest"] = _digest({k: v for k, v in model.items() if k != "digest"})
    return model


# ─────────────────────────────────────────────────────────────────────────────
# The abstract system
# ─────────────────────────────────────────────────────────────────────────────

def _sat(rule: dict, K: frozenset, W: bool) -> bool:
    return W or len(set(rule["approvers"]) & K) >= rule["min"]


def _cost(rules: list, W: bool) -> int:
    return 0 if W else max([r["review_days"] for r in rules] or [0])


def _applicable(model: dict, kind: str, L: tuple = ()) -> list:
    out = []
    for r in model["rules"]:
        if r["applies"] == "any":
            out.append(r)
        elif kind == "charter" and r["applies"] == "charter":
            out.append(r)
        elif kind == "effects" and r["applies"] == "effects" and L and set(L) <= set(r["domains"]):
            out.append(r)
    return out


def _approvers_for(rules: list, K: frozenset, W: bool, extra: tuple = ()) -> list:
    if W:
        return sorted(K)
    need = set(extra)
    for r in rules:
        have = sorted(set(r["approvers"]) & K)
        need |= set(have[: r["min"]]) if r["min"] > 0 else set()
    return sorted(need)


def moves(model: dict, state: tuple) -> list:
    """Enabled moves from (K, W): [(label, new_state, review_days, detail)]."""
    K, W = state
    out = []
    if not K:
        return out
    hardened = model["semantics"]["key_change"] == "charter+role"
    # capture a role's keys
    for r in sorted(model["roles"]):
        if r in K:
            continue
        if hardened:
            continue                      # a key change needs the role's own signature: r is not in K
        rules = _applicable(model, "any")
        if all(_sat(x, K, W) for x in rules):
            issuer = sorted(K)[0]
            out.append((f"capture:{r}", (K | {r}, W), _cost(rules, W),
                        {"issuer": issuer, "approvers": _approvers_for(rules, K, W, (issuer,)),
                         "rules": [x["id"] for x in rules]}))
    # rewrite the charter
    if not W:
        rules = _applicable(model, "charter")
        if all(_sat(x, K, W) for x in rules):
            issuer = sorted(K)[0]
            out.append(("rewrite", (K, True), _cost(rules, W),
                        {"issuer": issuer, "approvers": _approvers_for(rules, K, W, (issuer,)),
                         "rules": [x["id"] for x in rules]}))
    return out


def _issuer_for(model: dict, K: frozenset, W: bool, L: tuple) -> Optional[str]:
    for r in sorted(K):
        if W or set(model["roles"][r]["grants"]) & set(L):
            return r
    return None


def target_enabled(model: dict, target: str, state: tuple) -> Optional[tuple]:
    """(review_days, detail) if `target` can be done in one more change from `state`."""
    K, W = state
    if not K:
        return None
    kind, _, arg = target.partition(":")
    if kind == "charter":
        return (0, {"done": "rewrite already made"}) if W else None
    if kind == "keys":
        return (0, {}) if arg in K else None
    if kind == "act":
        L = tuple(sorted(arg.split("+"))) if arg else ()
        rules = _applicable(model, "effects", L)
        issuer = _issuer_for(model, K, W, L)
        if issuer and all(_sat(x, K, W) for x in rules):
            return (_cost(rules, W), {"issuer": issuer, "approvers": _approvers_for(rules, K, W, (issuer,)),
                                      "rules": [x["id"] for x in rules]})
        return None
    if kind == "erode":
        inv = model["entrenched"][arg]
        best = None
        if inv["reads"] and inv["silent_route"]:
            rules = _applicable(model, "any")
            if all(_sat(x, K, W) for x in rules):
                best = (_cost(rules, W), {"issuer": sorted(K)[0], "route": "silent redefinition",
                                          "approvers": _approvers_for(rules, K, W, (sorted(K)[0],)),
                                          "rules": [x["id"] for x in rules]})
        for L in inv["licensing_sets"]:
            L = tuple(L)
            if not L:
                continue
            rules = _applicable(model, "effects", L)
            issuer = _issuer_for(model, K, W, L)
            if issuer and all(_sat(x, K, W) for x in rules):
                c = _cost(rules, W)
                if best is None or c < best[0]:
                    best = (c, {"issuer": issuer, "route": "redefinition with effects licensed by " + "+".join(L),
                                "approvers": _approvers_for(rules, K, W, (issuer,)),
                                "rules": [x["id"] for x in rules]})
        return best
    raise ValueError(target)


def _targets(model: dict) -> list:
    t = ["charter"] + [f"keys:{r}" for r in sorted(model["roles"]) if model["roles"][r]["keyed"]]
    t += ["act:" + "+".join(L) for L in model["acts"]]
    t += [f"erode:{i}" for i in sorted(model["entrenched"])]
    return t


# ─────────────────────────────────────────────────────────────────────────────
# Search, per coalition
# ─────────────────────────────────────────────────────────────────────────────

def _key(state: tuple) -> str:
    K, W = state
    return ",".join(sorted(K)) + ("|W" if W else "|-")


def _closure(model: dict, C: frozenset) -> dict:
    """Dijkstra from (C, False): state key -> (days, state, predecessor key, move)."""
    start = (frozenset(C), False)
    dist = {_key(start): (0, start, None, None)}
    pq = [(0, _key(start))]
    while pq:
        d, k = heapq.heappop(pq)
        if d > dist[k][0]:
            continue
        s = dist[k][1]
        for label, s2, c, det in moves(model, s):
            k2 = _key(s2)
            if k2 not in dist or d + c < dist[k2][0]:
                dist[k2] = (d + c, s2, k, (label, c, det))
                heapq.heappush(pq, (d + c, k2))
    return dist


def _plan(dist: dict, k: str) -> list:
    out = []
    while dist[k][2] is not None:
        label, c, det = dist[k][3]
        out.append(dict({"move": label, "review_days": c}, **det))
        k = dist[k][2]
    return list(reversed(out))


def _best(model: dict, target: str, dist: dict) -> Optional[tuple]:
    best = None
    for k, (d, s, _, _) in dist.items():
        e = target_enabled(model, target, s)
        if e is not None and (best is None or d + e[0] < best[0]):
            best = (d + e[0], k, e)
    return best


def _declared(model: dict, target: str, signers: list) -> dict:
    """The one-step reading: who the rules as written say can do it, and the review it takes."""
    kind, _, arg = target.partition(":")
    if kind == "erode":
        return {"minimal": [], "review_days": None, "reading": "entrenched: no one may alter it"}
    if kind == "keys":
        return {"minimal": [[arg]], "review_days": 0, "reading": "a role's keys are its own"}
    mins = []
    for n in range(1, len(signers) + 1):
        for C in itertools.combinations(signers, n):
            C = frozenset(C)
            if any(set(m) <= C for m in mins):
                continue
            s = (C, False)
            if kind == "charter":
                ok = all(_sat(x, C, False) for x in _applicable(model, "charter"))
            else:
                ok = target_enabled(model, target, s) is not None
            if ok:
                mins.append(sorted(C))
    if kind == "charter":
        days = _cost(_applicable(model, "charter"), False)
    else:
        L = tuple(sorted(arg.split("+")))
        days = _cost(_applicable(model, "effects", L), False)
    return {"minimal": mins, "review_days": days, "reading": "the rules as written, applied once"}


def analyze(model: dict, targets: Optional[list] = None) -> dict:
    """Effective vs declared authority for every target, with certificates."""
    signers = sorted(r for r, v in model["roles"].items() if v["keyed"])
    if len(model["roles"]) > MAX_ROLES:
        raise ValueError(f"at most {MAX_ROLES} roles")
    targets = targets or _targets(model)
    closures = {}
    for n in range(0, len(signers) + 1):
        for C in itertools.combinations(signers, n):
            closures[frozenset(C)] = _closure(model, frozenset(C))
    results = []
    for t in targets:
        can = {C: _best(model, t, dist) for C, dist in closures.items()}
        reach = [C for C, b in can.items() if b is not None]
        minimal = [C for C in reach if not any(D < C for D in reach)]
        unreach = [C for C, b in can.items() if b is None]
        maximal = [C for C in unreach if not any(C < D for D in unreach)]
        wit = []
        for C in sorted(minimal, key=lambda c: (len(c), sorted(c))):
            days, k, (c_last, det) = can[C]
            plan = _plan(closures[C], k) + [dict({"move": f"do:{t}", "review_days": c_last}, **det)]
            phi = {kk: v[0] for kk, v in closures[C].items()}
            wit.append({"coalition": sorted(C), "review_days": days, "plan": plan, "potential": phi})
        cl = []
        for C in sorted(maximal, key=lambda c: (-len(c), sorted(c))):
            cl.append({"coalition": sorted(C), "closure": sorted(closures[C].keys())})
        # The fastest route: moves enabled for a coalition stay enabled for any larger one, at the same
        # cost (costs depend only on W), so all signers together are at least as fast as any coalition.
        grand = frozenset(signers)
        fast = None
        if can.get(grand) is not None:
            days, k, (c_last, det) = can[grand]
            fast = {"coalition": sorted(grand), "review_days": days,
                    "plan": _plan(closures[grand], k) + [dict({"move": f"do:{t}", "review_days": c_last}, **det)],
                    "potential": {kk: v[0] for kk, v in closures[grand].items()}}
        decl = _declared(model, t, signers)
        eff_min = [w["coalition"] for w in wit]
        fastest = fast["review_days"] if fast else None
        findings = []
        launder = [m for m in eff_min if not any(set(d) <= set(m) for d in decl["minimal"])]
        if launder:
            findings.append({"kind": "laundering", "coalitions": launder,
                             "text": f"{_fmt(launder)} can do it, though the charter does not give them that power"})
        if decl["review_days"] is not None and fastest is not None and fastest < decl["review_days"]:
            findings.append({"kind": "delay", "declared_days": decl["review_days"], "effective_days": fastest,
                             "text": f"declared review {decl['review_days']} days; fastest legitimate path "
                                     f"{fastest} days"})
        if not eff_min and t.split(":")[0] != "erode":
            findings.append({"kind": "lock-in", "text": "no coalition of signing roles, not even all of them "
                                                        "together, can ever do it, and the charter does not "
                                                        "declare it permanent"})
        kind = t.split(":")[0]
        exact = True
        if kind == "erode":
            # Reading no policy name (facts only, or anchored with no live names): no redefinition can
            # change what it applies to, and a change of fact vocabulary is outside what
            # legitimacy_certificate can certify. Exact. Otherwise the erode target is an estimate: a redefinition can shrink the scope with effects
            # elsewhere or with none at all, which the licensing abstraction does not decide.
            inv = model["entrenched"][t.split(":", 1)[1]]
            exact = not inv["reads"]
        results.append({"target": t, "exact": exact, "declared": decl,
                        "effective": {"minimal": eff_min, "fastest_review_days": fastest},
                        "findings": findings,
                        "certificate": {"witnesses": wit, "closures": cl, "fastest": fast}})
    dated = model["semantics"]["hardened"]
    rep = {"schema": REPORT_SCHEMA, "model": model, "signers": signers, "targets": results,
           "review_periods": ("enforced in sequence: each change is proposed no earlier than its predecessor "
                              "took effect (entrenchment.py)") if dated else
                             ("NOT enforceable as checked today: proposed_at is the signer's own statement and "
                              "is not required to follow the predecessor's effective date, so any review "
                              "period can be met by backdating. Delays below assume sequential review."),
           "summary": _summary(results), "attribution": ATTRIBUTION}
    rep["digest"] = _digest({k: v for k, v in rep.items() if k != "digest"})
    return rep


def _fmt(cs: list) -> str:
    return " or ".join("{" + ", ".join(c) + "}" for c in cs) if cs else "no one"


def _summary(results: list) -> dict:
    kinds: dict = {}
    for r in results:
        for f in r["findings"]:
            kinds.setdefault(f["kind"], []).append(r["target"])
    return {"targets": len(results), "closed": not kinds, "findings": kinds}


def render(rep: dict) -> str:
    lines = [f"Amendment closure of {rep['model']['program_id']!r}"
             + ("  (hardened rules)" if rep["model"]["semantics"]["hardened"] else ""),
             f"signing roles: {', '.join(rep['signers'])}", ""]
    for r in rep["targets"]:
        d, e = r["declared"], r["effective"]
        lines.append(f"{r['target']}" + ("" if r.get("exact", True) else "   (estimate: see docs/ENTRENCHMENT.md)"))
        lines.append(f"  declared : {_fmt(d['minimal'])}"
                     + (f", {d['review_days']} days review" if d["review_days"] is not None else ""))
        lines.append(f"  effective: {_fmt(e['minimal'])}"
                     + (f", fastest {e['fastest_review_days']} days" if e["fastest_review_days"] is not None else ""))
        for f in r["findings"]:
            lines.append(f"  ! {f['kind']}: {f['text']}")
    s = rep["summary"]
    lines.append("")
    lines.append("CLOSED: effective authority equals declared authority for every target." if s["closed"] else
                 "NOT CLOSED: " + "; ".join(f"{k} in {len(v)} target(s)" for k, v in s["findings"].items()))
    return "\n".join(lines)
