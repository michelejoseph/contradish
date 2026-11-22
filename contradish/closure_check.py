"""
contradish/closure_check.py -- independent checker for amendment-closure
certificates (contradish.amendment_closure/1.0).

Imports nothing from contradish. Re-implements the abstract governance
system from the model's JSON and checks every certificate without search:

  witnesses     replay each plan move by move: every precondition, every
                approver, every review period, the total;
  closures      inductive invariants: the start state is in the set, every
                move from every state in the set stays in the set, and no
                state in the set can do the target;
  delay bounds  potentials: phi(start) = 0, phi(s') <= phi(s) + cost for
                every move inside the closure, and phi(s) + cost of the
                target >= the claimed time; the fastest route is certified
                for all signing roles together (moves are monotone in the
                coalition and their cost does not depend on it, so no
                coalition is faster);
  coverage      every coalition of signing roles is above a witness or
                below a closure, and every witness is minimal;
  findings      declared authority and each finding are re-derived.

Usage: python -m contradish.closure_check report.json
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys

SCHEMA = "contradish.amendment_closure/1.0"


def _canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _h(o) -> str:
    return "sha256:" + hashlib.sha256(_canon(o).encode("utf-8")).hexdigest()


class Model:
    def __init__(self, m: dict):
        self.m = m
        self.roles = m["roles"]
        self.rules = m["rules"]
        self.hard = m["semantics"]["key_change"] == "charter+role"

    def ok(self, rule, K, W):
        if W:
            return True
        return sum(1 for a in rule["approvers"] if a in K) >= rule["min"]

    def rules_for(self, kind, L=()):
        sel = []
        for r in self.rules:
            if r["applies"] == "any":
                sel.append(r)
            elif r["applies"] == "charter" and kind == "charter":
                sel.append(r)
            elif r["applies"] == "effects" and kind == "effects" and L and all(d in r["domains"] for d in L):
                sel.append(r)
        return sel

    @staticmethod
    def days(sel, W):
        if W or not sel:
            return 0
        return max(r["review_days"] for r in sel)

    def approvals_ok(self, sel, K, W, approvers):
        if any(a not in K for a in approvers):
            return False
        if W:
            return True
        return all(sum(1 for a in r["approvers"] if a in approvers) >= r["min"] for r in sel)

    def succ(self, K, W):
        """Every state reachable in one move, with its cost."""
        out = []
        if not K:
            return out
        if not self.hard:
            sel = self.rules_for("any")
            if all(self.ok(r, K, W) for r in sel):
                for r in self.roles:
                    if r not in K:
                        out.append(("capture:" + r, K | {r}, W, self.days(sel, W)))
        if not W:
            sel = self.rules_for("charter")
            if all(self.ok(r, K, W) for r in sel):
                out.append(("rewrite", K, True, self.days(sel, W)))
        return out

    def issuer_ok(self, issuer, K, W, L):
        return issuer in K and (W or bool(set(self.roles[issuer]["grants"]) & set(L)))

    def can(self, target, K, W):
        """Cheapest cost of doing the target in one more change, or None."""
        if not K:
            return None
        kind, _, arg = target.partition(":")
        if kind == "charter":
            return 0 if W else None
        if kind == "keys":
            return 0 if arg in K else None
        if kind == "act":
            L = tuple(sorted(arg.split("+")))
            sel = self.rules_for("effects", L)
            if any(self.issuer_ok(i, K, W, L) for i in K) and all(self.ok(r, K, W) for r in sel):
                return self.days(sel, W)
            return None
        if kind == "erode":
            inv = self.m["entrenched"][arg]
            costs = []
            if inv["reads"] and inv["silent_route"]:
                sel = self.rules_for("any")
                if all(self.ok(r, K, W) for r in sel):
                    costs.append(self.days(sel, W))
            for L in inv["licensing_sets"]:
                L = tuple(L)
                if not L:
                    continue
                sel = self.rules_for("effects", L)
                if any(self.issuer_ok(i, K, W, L) for i in K) and all(self.ok(r, K, W) for r in sel):
                    costs.append(self.days(sel, W))
            return min(costs) if costs else None
        raise ValueError(target)


def _parse(key: str):
    ks, w = key.split("|")
    return frozenset(x for x in ks.split(",") if x), w == "W"


def _key(K, W) -> str:
    return ",".join(sorted(K)) + ("|W" if W else "|-")


def _replay(M: Model, target: str, wit: dict) -> list:
    errs = []
    K, W = frozenset(wit["coalition"]), False
    total = 0
    plan = wit["plan"]
    if not plan or plan[-1]["move"] != "do:" + target:
        return ["plan does not end with the target"]
    for i, st in enumerate(plan):
        mv = st["move"]
        approvers = st.get("approvers") or []
        if mv.startswith("do:"):
            c = M.can(target, K, W)
            if c is None:
                errs.append(f"step {i}: target not enabled")
                break
            kind, _, arg = target.partition(":")
            if kind == "act":
                L = tuple(sorted(arg.split("+")))
                sel = M.rules_for("effects", L)
                if not M.issuer_ok(st.get("issuer"), K, W, L):
                    errs.append(f"step {i}: issuer {st.get('issuer')!r} not granted any of {L}")
                if not M.approvals_ok(sel, K, W, approvers):
                    errs.append(f"step {i}: approvers {approvers} do not satisfy the procedures")
                if st["review_days"] != M.days(sel, W):
                    errs.append(f"step {i}: review days {st['review_days']} != {M.days(sel, W)}")
            elif st["review_days"] < c:
                errs.append(f"step {i}: review days {st['review_days']} below the cheapest route {c}")
            total += st["review_days"]
            continue
        succ = {(lab, _key(K2, W2)): c for lab, K2, W2, c in M.succ(K, W)}
        if mv == "rewrite":
            nk = _key(K, True)
            sel = M.rules_for("charter")
        elif mv.startswith("capture:"):
            nk = _key(K | {mv.split(":", 1)[1]}, W)
            sel = M.rules_for("any")
        else:
            errs.append(f"step {i}: unknown move {mv}")
            break
        if (mv, nk) not in succ:
            errs.append(f"step {i}: move {mv} not enabled from {_key(K, W)}")
            break
        if not M.approvals_ok(sel, K, W, approvers):
            errs.append(f"step {i}: approvers {approvers} do not satisfy {[r['id'] for r in sel]}")
        if st.get("issuer") not in K:
            errs.append(f"step {i}: issuer {st.get('issuer')!r} is not controlled by the coalition")
        if st["review_days"] != succ[(mv, nk)]:
            errs.append(f"step {i}: review days {st['review_days']} != {succ[(mv, nk)]}")
        total += st["review_days"]
        K, W = _parse(nk)
    if total != wit["review_days"]:
        errs.append(f"plan takes {total} days, claimed {wit['review_days']}")
    return errs


def _closure_ok(M: Model, target: str, cl: dict) -> list:
    errs = []
    S = set(cl["closure"])
    start = _key(frozenset(cl["coalition"]), False)
    if start not in S:
        errs.append("closure does not contain the start state")
    for k in S:
        K, W = _parse(k)
        if not K <= frozenset(cl["coalition"]) | frozenset(M.roles):
            errs.append(f"state {k} names unknown roles")
        for lab, K2, W2, c in M.succ(K, W):
            if _key(K2, W2) not in S:
                errs.append(f"not closed: {lab} from {k} leaves the set")
                break
        if M.can(target, K, W) is not None:
            errs.append(f"state {k} in the closure can do the target")
    return errs


def _potential_ok(M: Model, target: str, wit: dict) -> list:
    errs = []
    phi = wit["potential"]
    start = _key(frozenset(wit["coalition"]), False)
    if phi.get(start) != 0:
        errs.append("potential of the start state is not 0")
    for k, v in phi.items():
        K, W = _parse(k)
        for lab, K2, W2, c in M.succ(K, W):
            k2 = _key(K2, W2)
            if k2 not in phi:
                errs.append(f"potential not closed: {lab} from {k}")
                return errs
            if phi[k2] > v + c:
                errs.append(f"potential violates phi(s') <= phi(s) + cost on {lab} from {k}")
        c = M.can(target, K, W)
        if c is not None and v + c < wit["review_days"]:
            errs.append(f"a faster route exists through {k}: {v + c} < {wit['review_days']} days")
    return errs


def _declared(M: Model, target: str, signers: list) -> tuple:
    kind, _, arg = target.partition(":")
    if kind == "erode":
        return [], None
    if kind == "keys":
        return [[arg]], 0
    mins = []
    for n in range(1, len(signers) + 1):
        for C in itertools.combinations(signers, n):
            if any(set(m) <= set(C) for m in mins):
                continue
            K = frozenset(C)
            if kind == "charter":
                ok = all(M.ok(r, K, False) for r in M.rules_for("charter"))
            else:
                ok = M.can(target, K, False) is not None
            if ok:
                mins.append(sorted(C))
    if kind == "charter":
        return mins, M.days(M.rules_for("charter"), False)
    return mins, M.days(M.rules_for("effects", tuple(sorted(arg.split("+")))), False)


def check(rep: dict) -> dict:
    errors = []
    if rep.get("schema") != SCHEMA:
        return {"verified": False, "errors": ["not an amendment-closure report"]}
    m = rep["model"]
    if _h({k: v for k, v in m.items() if k != "digest"}) != m.get("digest"):
        errors.append("model digest mismatch")
    if _h({k: v for k, v in rep.items() if k != "digest"}) != rep.get("digest"):
        errors.append("report digest mismatch")
    M = Model(m)
    signers = sorted(r for r, v in M.roles.items() if v["keyed"])
    if signers != rep["signers"]:
        errors.append("signing roles differ")
    for t in rep["targets"]:
        tgt = t["target"]
        cert = t["certificate"]
        wits = cert["witnesses"]
        cls = cert["closures"]
        for w in wits:
            errors += [f"{tgt} witness {w['coalition']}: {e}" for e in _replay(M, tgt, w)]
            errors += [f"{tgt} delay {w['coalition']}: {e}" for e in _potential_ok(M, tgt, w)]
        for c in cls:
            errors += [f"{tgt} closure {c['coalition']}: {e}" for e in _closure_ok(M, tgt, c)]
        for n in range(0, len(signers) + 1):
            for C in itertools.combinations(signers, n):
                up = any(set(w["coalition"]) <= set(C) for w in wits)
                down = any(set(C) <= set(c["coalition"]) for c in cls)
                if up == down:
                    errors.append(f"{tgt}: coalition {list(C)} is " + ("both above a witness and below a closure"
                                                                      if up else "covered by no certificate"))
        for w in wits:
            for x in w["coalition"]:
                sub = set(w["coalition"]) - {x}
                if not any(sub <= set(c["coalition"]) for c in cls):
                    errors.append(f"{tgt}: witness {w['coalition']} is not minimal")
        fast = cert.get("fastest")
        if (fast is None) != (not wits):
            errors.append(f"{tgt}: fastest route missing or unexpected")
        if fast is not None:
            if sorted(fast["coalition"]) != signers:
                errors.append(f"{tgt}: the fastest route must be certified for all signing roles together")
            errors += [f"{tgt} fastest: {e}" for e in _replay(M, tgt, fast)]
            errors += [f"{tgt} fastest bound: {e}" for e in _potential_ok(M, tgt, fast)]
        eff = sorted(sorted(w["coalition"]) for w in wits)
        if eff != sorted(sorted(c) for c in t["effective"]["minimal"]):
            errors.append(f"{tgt}: effective coalitions do not match the witnesses")
        fastest = fast["review_days"] if fast else None
        if fastest != t["effective"]["fastest_review_days"]:
            errors.append(f"{tgt}: fastest review days do not match")
        dmin, ddays = _declared(M, tgt, signers)
        if sorted(dmin) != sorted(t["declared"]["minimal"]) or ddays != t["declared"]["review_days"]:
            errors.append(f"{tgt}: declared authority re-derives differently")
        kinds = set()
        if any(not any(set(d) <= set(e) for d in dmin) for e in eff):
            kinds.add("laundering")
        if ddays is not None and fastest is not None and fastest < ddays:
            kinds.add("delay")
        if not eff and tgt.split(":")[0] != "erode":
            kinds.add("lock-in")
        if kinds != {f["kind"] for f in t["findings"]}:
            errors.append(f"{tgt}: findings {sorted(f['kind'] for f in t['findings'])} re-derive as {sorted(kinds)}")
    return {"verified": not errors, "errors": errors[:50], "error_count": len(errors),
            "targets": len(rep["targets"]), "checker": "contradish.closure_check (no contradish imports)"}


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("usage: python -m contradish.closure_check report.json")
        return 2
    with open(argv[0], encoding="utf-8") as f:
        rep = json.load(f)
    r = check(rep)
    print(json.dumps(r, indent=2))
    return 0 if r["verified"] else 1


if __name__ == "__main__":
    sys.exit(main())
