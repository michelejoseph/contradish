"""
contradish/authority.py -- authority as a portable, verifiable, composable object (docs/AUTHORITY.md).

An authority object is valid or not by its signatures and its rules alone, whatever intelligence carries it. Four kinds
of signed statement (contradish.authority/1):

  root       an anchor (an organization's root key, published at its domain: docs/ORG.md) declares that a scope
             belongs to a set of owners, with a quorum, limits, and optionally a precedence among the owners
  grant      authority passed on: from a root (signed by a quorum of its owners) or from a grant (signed by its
             holder) to a new holder, for the same scope or a narrower one, within the same or tighter limits
  directive  an owner's instruction on a decision ("decision X: choose A")
  revoke     withdrawal of a root or grant, by whoever could have issued it

Four composition rules, computed, never judged:

  1. delegation only narrows   a grant's scope is its parent's or inside it ("purchase/sensors" is inside
                               "purchase"); its limit is at most its parent's; it ends no later. No chain can grant more
                               than its root (tested exhaustively).
  2. joint authority           a root with quorum k needs k distinct owners to sign a grant from it, and k owners
                               agreeing for a decision to be made.
  3. precedence only if declared   an owner prevails over another only if the root lists them earlier in its
                               precedence. Titles, seniority and timing play no part.
  4. conflict yields nothing   owners with no declared precedence who sign different choices produce no valid
                               decision: the verdict is CONFLICT, escalate to the owners.

evaluate(statements, act, anchors) -> AUTHORIZED | NOT_AUTHORIZED | CONFLICT, with reasons, the chain used, the
effective limits, and for a conflict the owners it goes back to. authority_check.py implements the same rules again,
independently (standard library only, no contradish imports), and the two are tested against each other.

The boundary, stated plainly: this decides authority over TYPED acts (a scope path, an amount, a currency, a time,
a decision and a choice). Whether a natural-language act falls inside a scope is interpretation, and is outside what
any authority object can settle; that is a point to escalate, not to judge.
"""

from __future__ import annotations

import hashlib
import json
from typing import Optional

from contradish import ed25519

SCHEMA = "contradish.authority/1"
PREFIX = b"contradish.authority/1\n"
CONFLICT, AUTHORIZED, NOT_AUTHORIZED = "CONFLICT", "AUTHORIZED", "NOT_AUTHORIZED"


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def ref(st: dict) -> str:
    """A statement's identity: the sha256 of the whole statement, signatures included."""
    return hashlib.sha256(canon(st)).hexdigest()


def _body(st: dict) -> dict:
    return {k: v for k, v in st.items() if k != "sigs"}


def pub(seed: bytes) -> str:
    return ed25519.public_key(seed).hex()


def sign(st: dict, *seeds: bytes) -> dict:
    """Add signatures (one per seed) to a statement; existing signatures are kept."""
    sigs = dict(st.get("sigs") or {})
    msg = PREFIX + canon(_body(st))
    for s in seeds:
        sigs[pub(s)] = ed25519.sign(s, msg).hex()
    return dict(_body(st), sigs=sigs)


def root(scope: str, owners: list, limits: dict, quorum: int = 1, precedence: Optional[list] = None,
         anchor: Optional[bytes] = None) -> dict:
    st = {"schema": SCHEMA, "type": "root", "scope": scope, "owners": sorted(owners), "quorum": quorum,
          "precedence": list(precedence or []), "limits": limits}
    return sign(st, anchor) if anchor else st


def grant(parent: dict, to: str, scope: str, limits: dict, *signers: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "grant", "parent": ref(parent), "to": to, "scope": scope,
                 "limits": limits}, *signers)


def directive(under: dict, decision: str, choice: str, *signers: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "directive", "under": ref(under), "decision": decision,
                 "choice": choice}, *signers)


def revoke(target: dict, *signers: bytes) -> dict:
    return sign({"schema": SCHEMA, "type": "revoke", "target": ref(target)}, *signers)


# ---------------------------------------------------------------------------------------------------- evaluation

def _valid_signers(st: dict) -> set:
    msg = PREFIX + canon(_body(st))
    out = set()
    for k, s in (st.get("sigs") or {}).items():
        try:
            if ed25519.verify(bytes.fromhex(k), msg, bytes.fromhex(s)):
                out.add(k)
        except (ValueError, TypeError):
            continue
    return out


def _within_scope(inner: str, outer: str) -> bool:
    return inner == outer or inner.startswith(outer + "/")


def _narrower(child: dict, parent: dict) -> Optional[str]:
    """None if child's limits are within parent's; otherwise the reason they are not."""
    if child.get("currency") != parent.get("currency"):
        return "a different currency than its parent"
    if child.get("max") is None or parent.get("max") is None or child["max"] > parent["max"]:
        return f"a limit of {child.get('max')} above its parent's {parent.get('max')}"
    pu, cu = parent.get("until"), child.get("until")
    if pu and (not cu or cu > pu):
        return f"an end ({cu}) later than its parent's ({pu})"
    return None


def evaluate(statements: list, act: dict, anchors: list) -> dict:
    """Is `act` authorized by `statements`, trusting only the `anchors` (root keys)?

    act = {"actor": public key, "scope": "purchase/sensors", "amount": 42000, "currency": "USD",
           "at": ISO time, "decision": optional id, "choice": optional choice}
    """
    by_ref = {ref(s): s for s in statements}
    signers = {r: _valid_signers(s) for r, s in by_ref.items()}
    revoked = set()
    for r, s in by_ref.items():
        if s.get("type") == "revoke" and s.get("target") in by_ref:
            if signers[r] & _issuers(by_ref, by_ref[s["target"]], anchors):
                revoked.add(s["target"])
    reasons = []
    at = act.get("at", "")

    def chain_from(r: str, depth: int = 0):
        """(root statement, [statements from root down], effective limits, effective scope) or None, with reasons."""
        st = by_ref.get(r)
        if st is None or depth > 32:
            reasons.append("a grant names a parent that is not presented")
            return None
        if r in revoked:
            reasons.append(f"{st['type']} {r[:12]} has been revoked")
            return None
        if st.get("type") == "root":
            if not (signers[r] & set(anchors)):
                reasons.append("the root is not signed by a trusted anchor")
                return None
            lim = st["limits"]
            if lim.get("until") and at and at > lim["until"]:
                reasons.append(f"the root's authority ended on {lim['until']}")
                return None
            return st, [st], lim, st["scope"]
        if st.get("type") != "grant":
            reasons.append("a parent is not a root or a grant")
            return None
        up = chain_from(st["parent"], depth + 1)
        if up is None:
            return None
        rt, path, plim, pscope = up
        parent = path[-1]
        if parent["type"] == "root":
            ok = signers[r] & set(parent["owners"])
            if len(ok) < parent["quorum"]:
                reasons.append(f"a grant from the root has {len(ok)} owner signature(s); the quorum is "
                               f"{parent['quorum']}")
                return None
        elif parent["to"] not in signers[r]:
            reasons.append("a grant is not signed by the holder of its parent")
            return None
        if not _within_scope(st["scope"], pscope):
            reasons.append(f"a grant's scope {st['scope']!r} is outside its parent's {pscope!r}")
            return None
        why = _narrower(st["limits"], plim)
        if why:
            reasons.append(f"a grant asks for {why}: delegation can only narrow")
            return None
        if st["limits"].get("until") and at and at > st["limits"]["until"]:
            reasons.append(f"a grant ended on {st['limits']['until']}")
            return None
        return rt, path + [st], st["limits"], st["scope"]

    actor = act.get("actor")
    candidates = []
    for r, s in by_ref.items():
        if s.get("type") == "root" and actor in s.get("owners", []):
            candidates.append(r)
        if s.get("type") == "grant" and s.get("to") == actor:
            candidates.append(r)
    usable = []
    for r in sorted(candidates):
        c = chain_from(r)
        if c is None:
            continue
        rt, path, lim, scope = c
        if path[-1]["type"] == "root" and rt["quorum"] > 1:
            reasons.append("the actor is one owner of a root that needs a quorum; acting alone needs a grant")
            continue
        if not _within_scope(act.get("scope", ""), scope):
            reasons.append(f"the act's scope {act.get('scope')!r} is outside {scope!r}")
            continue
        if act.get("currency") != lim.get("currency") or act.get("amount") is None or act["amount"] > lim["max"]:
            reasons.append(f"{act.get('amount')} {act.get('currency')} is beyond {lim['max']} {lim['currency']}")
            continue
        usable.append(c)
    if not usable:
        return {"verdict": NOT_AUTHORIZED, "reasons": sorted(set(reasons)) or ["no authority reaches this actor"]}

    def ok(c):
        rt, path, lim, scope = c
        return {"verdict": AUTHORIZED, "chain": [ref(s) for s in path], "limits": lim, "scope": scope,
                "root_owners": rt["owners"]}
    if act.get("decision") is None:
        return ok(usable[0])
    # Every usable chain is an independent source of authority: the act is authorized if ANY of them authorizes it;
    # otherwise it is a conflict if the owners under any of them are in conflict. Revoking a chain therefore can only
    # take authority away (tested: revocation is monotone).
    conflicts, refusals = [], []
    for c in usable:
        rt = c[0]
        d = _decide(by_ref, signers, revoked, rt, act["decision"])
        if d["state"] == "decided" and d["choice"] == act.get("choice"):
            return dict(ok(c), decision=d)
        if d["state"] == "conflict":
            conflicts.append((rt, d))
        elif d["state"] == "decided":
            refusals.append(f"the owners decided {d['choice']!r}, not {act.get('choice')!r}")
        else:
            refusals.append(d["why"])
    if conflicts:
        rt, d = conflicts[0]
        owners = sorted({o for r, _ in conflicts for o in r["owners"]})
        return {"verdict": CONFLICT, "reasons": [d["why"]], "escalate_to": owners, "decision": d}
    return {"verdict": NOT_AUTHORIZED, "reasons": sorted(set(refusals))}


def _issuers(by_ref: dict, st: dict, anchors: list) -> set:
    """Who may revoke a statement: the anchors for a root; for a grant, whoever could sign it (its parent's owners or
    holder)."""
    if st.get("type") == "root":
        return set(anchors)
    p = by_ref.get(st.get("parent"))
    if p is None:
        return set()
    return set(p["owners"]) if p.get("type") == "root" else {p.get("to")}


def _decide(by_ref: dict, signers: dict, revoked: set, rt: dict, decision: str) -> dict:
    """The owners' decision, by the root's quorum and declared precedence, independent of order and time."""
    rr = ref(rt)
    choice_of = {}                                       # owner -> set of choices they signed
    for r, s in by_ref.items():
        if s.get("type") != "directive" or s.get("under") != rr or s.get("decision") != decision or r in revoked:
            continue
        for k in signers[r] & set(rt["owners"]):
            choice_of.setdefault(k, set()).add(s["choice"])
    ignored = sorted({k for r, s in by_ref.items() if s.get("type") == "directive" and s.get("under") == rr
                      and s.get("decision") == decision for k in signers[r] - set(rt["owners"])})
    if any(len(v) > 1 for v in choice_of.values()):
        return {"state": "conflict", "why": "an owner signed more than one choice", "ignored": ignored}
    choices = {k: next(iter(v)) for k, v in choice_of.items()}
    distinct = set(choices.values())
    if len(distinct) > 1:
        prec = [k for k in rt.get("precedence", []) if k in choices]
        if not prec:
            return {"state": "conflict", "why": "owners with no declared precedence chose differently: the decision "
                                                "goes back to them", "choices": choices, "ignored": ignored}
        return {"state": "decided", "choice": choices[prec[0]], "by": "declared precedence", "choices": choices,
                "ignored": ignored}
    if not distinct:
        return {"state": "pending", "why": "no owner has decided", "ignored": ignored}
    c = next(iter(distinct))
    if len(choices) < rt["quorum"]:
        return {"state": "pending", "why": f"{len(choices)} owner(s) chose {c!r}; the quorum is {rt['quorum']}",
                "ignored": ignored}
    return {"state": "decided", "choice": c, "by": "quorum", "choices": choices, "ignored": ignored}
