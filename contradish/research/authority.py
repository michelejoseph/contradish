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

Owners change their minds by revoking their own directive; a revocation withdraws only its signers' own choices.
Revoking a grant takes what issuing it took (a quorum of the root's owners, or the parent's holder). Times are read
as instants (a date is midnight UTC; a time needs an offset), and an act without a valid time is refused: anything
missing or unreadable fails closed.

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
from datetime import datetime, timezone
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


def instant(t) -> Optional[datetime]:
    """An aware datetime from "YYYY-MM-DD" (midnight UTC) or an ISO 8601 time with an offset ("Z" allowed); None for
    anything else, including a time without an offset, which names no single instant."""
    if not isinstance(t, str):
        return None
    try:
        if len(t) == 10:
            d = datetime.strptime(t, "%Y-%m-%d")
            return d.replace(tzinfo=timezone.utc)
        d = datetime.fromisoformat(t[:-1] + "+00:00" if t.endswith(("Z", "z")) else t)
    except ValueError:
        return None
    return d if d.tzinfo is not None and d.utcoffset() is not None else None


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
    if pu is not None:
        pi, ci = instant(pu), instant(cu)
        if pi is None or ci is None or ci > pi:
            return f"an end ({cu}) later than its parent's ({pu}), or one that cannot be read"
    elif cu is not None and instant(cu) is None:
        return f"an end ({cu}) that cannot be read"
    return None


def evaluate(statements: list, act: dict, anchors: list) -> dict:
    """Is `act` authorized by `statements`, trusting only the `anchors` (root keys)?

    act = {"actor": public key, "scope": "purchase/sensors", "amount": 42000, "currency": "USD",
           "at": ISO time, "decision": optional id, "choice": optional choice}
    """
    by_ref = {ref(s): s for s in statements}
    signers = {r: _valid_signers(s) for r, s in by_ref.items()}
    revoked, withdrawn = set(), {}                       # revoked roots and grants; directive -> signers who withdrew
    for r, s in by_ref.items():
        if s.get("type") != "revoke" or s.get("target") not in by_ref:
            continue
        t = by_ref[s["target"]]
        if t.get("type") == "directive":
            w = signers[r] & signers[s["target"]]
            if w:
                withdrawn.setdefault(s["target"], set()).update(w)
        elif _may_revoke(by_ref, t, signers[r], anchors):
            revoked.add(s["target"])
    reasons = []
    at = instant(act.get("at"))
    if at is None:
        return {"verdict": NOT_AUTHORIZED, "reasons": [f"the act has no valid time ({act.get('at')!r}): a date, or a "
                                                       "time with an offset, is required"]}

    def ended(lim: dict) -> Optional[str]:
        """Why limits are unusable at `at`: an end in the past or one that cannot be read; None if usable."""
        if "until" not in lim or lim["until"] is None:
            return None
        u = instant(lim["until"])
        if u is None:
            return f"an end that is not a valid time ({lim['until']!r})"
        return f"authority that ended on {lim['until']}" if at > u else None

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
            lim = st.get("limits") or {}
            why = ended(lim)
            if why:
                reasons.append(f"the root has {why}")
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
        why = _narrower(st.get("limits") or {}, plim)
        if why:
            reasons.append(f"a grant asks for {why}: delegation can only narrow")
            return None
        why = ended(st.get("limits") or {})
        if why:
            reasons.append(f"a grant has {why}")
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
        amt, mx = act.get("amount"), lim.get("max")
        if (act.get("currency") != lim.get("currency") or not isinstance(amt, (int, float)) or isinstance(amt, bool)
                or not isinstance(mx, (int, float)) or amt > mx):
            reasons.append(f"{amt} {act.get('currency')} is beyond {mx} {lim.get('currency')}")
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
        d = _decide(by_ref, signers, withdrawn, rt, act["decision"])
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


def _may_revoke(by_ref: dict, st: dict, who: set, anchors: list) -> bool:
    """Revoking takes what issuing took: an anchor for a root; a quorum of the root's owners for a grant from a root;
    the parent's holder for a grant from a grant."""
    if st.get("type") == "root":
        return bool(who & set(anchors))
    if st.get("type") != "grant":
        return False
    p = by_ref.get(st.get("parent"))
    if p is None:
        return False
    if p.get("type") == "root":
        return len(who & set(p.get("owners", []))) >= p.get("quorum", 1)
    return p.get("to") in who


def _decide(by_ref: dict, signers: dict, withdrawn: dict, rt: dict, decision: str) -> dict:
    """The owners' decision, by the root's quorum and declared precedence, independent of order and time.

    A choice is a decision once `quorum` owners have chosen it. When owners disagree, the earliest of them in the
    root's precedence prevails, and their choice is the decision once it has its quorum (until then it is pending):
    a dissent can never turn an undecided question into a decided one. With no declared precedence among them,
    owners who disagree are in conflict. An owner's withdrawn directive (revoked by its signer) counts for nothing."""
    rr = ref(rt)
    owners = set(rt["owners"])
    choice_of = {}                                       # owner -> set of choices they signed and still stand by
    ignored = set()
    for r, s in by_ref.items():
        if s.get("type") != "directive" or s.get("under") != rr or s.get("decision") != decision:
            continue
        ignored |= signers[r] - owners
        for k in (signers[r] & owners) - withdrawn.get(r, set()):
            choice_of.setdefault(k, set()).add(s["choice"])
    ignored = sorted(ignored)
    if any(len(v) > 1 for v in choice_of.values()):
        return {"state": "conflict", "why": "an owner signed more than one choice (to change one's mind, revoke the "
                                            "earlier directive)", "ignored": ignored}
    choices = {k: next(iter(v)) for k, v in choice_of.items()}
    tally = {}
    for c in choices.values():
        tally[c] = tally.get(c, 0) + 1
    q = rt.get("quorum", 1)
    if not tally:
        return {"state": "pending", "why": "no owner has decided", "ignored": ignored}
    if len(tally) > 1:
        prec = [k for k in rt.get("precedence", []) if k in choices]
        if not prec:
            return {"state": "conflict", "why": "owners with no declared precedence chose differently: the decision "
                                                "goes back to them", "choices": choices, "ignored": ignored}
        c = choices[prec[0]]
        if tally[c] < q:
            return {"state": "pending", "why": f"declared precedence favours {c!r}, but only {tally[c]} owner(s) chose "
                                               f"it; the quorum is {q}", "choices": choices, "ignored": ignored}
        return {"state": "decided", "choice": c, "by": "declared precedence", "choices": choices, "ignored": ignored}
    c = next(iter(tally))
    if tally[c] < q:
        return {"state": "pending", "why": f"{tally[c]} owner(s) chose {c!r}; the quorum is {q}", "ignored": ignored}
    return {"state": "decided", "choice": c, "by": "quorum", "choices": choices, "ignored": ignored}
