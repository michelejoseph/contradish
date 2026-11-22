"""
contradish/entrenchment.py -- certify a change so that what the charter
entrenches stays entrenched across every FUTURE change, not only this one.

A legitimacy certificate (charter.py) answers: is v1 -> v2 legitimate under
v1's charter? amendment_closure.py shows that a chain of such changes can
still reach what the charter forbids, by three routes:

  KEY CAPTURE     a change to who holds a role's keys has no behavioral
                  effect, so only the charter's '*' procedures govern it;
                  one role can make itself a signer for another;
  BACKDATED REVIEW proposed_at is the signer's own statement and is not
                  required to follow the predecessor's effective date, so
                  a review period can be satisfied before the version it
                  amends even existed;
  EROSION         an entrenched invariant reads policy names; redefining
                  one empties the invariant's scope (anchoring.py).

An ENTRENCHMENT CERTIFICATE is a legitimacy certificate plus three rules
that close those routes:

  R1 key consent   a change to role r's keys is a charter amendment (the
                   amendment procedure applies) AND carries a valid
                   signature by one of r's keys as listed in v1;
  R2 chronology    v2.proposed_at >= v1.effective_at, so review periods
                   run in sequence (dates remain signed statements; a
                   trusted timestamp makes them facts);
  R3 anchoring     every invariant anchored when it was entrenched holds
                   over the entire situation space of v2, with no new
                   lapse (anchoring.check_anchored), cross-checked by
                   enumeration (anchoring.check_anchored_independent).

THEOREM (closure). Let v0 carry anchor A, and let v0 -> v1 -> ... -> vn be a
chain in which every step has a passing entrenchment certificate. Then:
 (a) every anchored invariant holds, with its anchored meaning and without
     new lapse, at every vi; and
 (b) every vi was reachable by some coalition C only if C contains a
     minimal coalition the HARDENED amendment-closure analysis of v0
     reports for each target the chain realizes; in particular, if that
     analysis is closed (effective = declared), no chain does more than
     the charter declares, at any length.
Proof sketch: (a) by induction on i, since R3 checks the anchor directly
against each vi, and the anchor is fixed at v0. (b) by induction on i:
each certified step is a move of the hardened abstract system (R1 removes
capture moves, R2 makes review costs additive, R3 removes erosion except
through declared live names); the closure certificates are inductive
invariants of that system, so no chain leaves them. Full statement and
proof: docs/ENTRENCHMENT.md.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import datetime as _dt
from typing import Optional

from contradish.anchoring import anchor_invariants, check_anchored, check_anchored_independent
from contradish.policy_program import PolicyProgram, canonical_json

__all__ = ["ENTRENCH_SCHEMA", "entrenchment_certificate", "key_changes", "demo", "DEMO_STEPS"]

ENTRENCH_SCHEMA = "contradish.entrenchment_certificate/1.0"
ATTRIBUTION = "Behavioral Update Fidelity was introduced by Michele Joseph in 2026."


def _date(s):
    return _dt.date.fromisoformat(s) if s else None


def key_changes(p1: PolicyProgram, p2: PolicyProgram) -> list:
    """Roles whose listed keys differ between the two versions (added, removed or replaced)."""
    out = []
    for r in sorted(set(p1.sources) | set(p2.sources)):
        k1 = sorted((p1.sources.get(r) or {}).get("keys") or [])
        k2 = sorted((p2.sources.get(r) or {}).get("keys") or [])
        if k1 != k2:
            out.append({"role": r, "before": k1, "after": k2})
    return out


def _role_signed(p1: PolicyProgram, v2pin, role: str) -> bool:
    from contradish import ed25519 as _ed
    msg = canonical_json(v2pin.body()).encode("utf-8")
    keys = set((p1.sources.get(role) or {}).get("keys") or [])
    signers = list(getattr(v2pin, "approvals", None) or [])
    if v2pin.signature and v2pin.issued_by:
        signers.append({"role": v2pin.issued_by, "key": v2pin.signature.get("key"), "sig": v2pin.signature.get("sig")})
    for a in signers:
        if a.get("key") in keys:
            try:
                if _ed.verify(bytes.fromhex(a["key"]), msg, bytes.fromhex(a["sig"])):
                    return True
            except (KeyError, ValueError):
                continue
    return False


def entrenchment_certificate(v1pin, v2pin, anchor: Optional[dict] = None,
                             trust_anchors: Optional[list] = None) -> dict:
    """Legitimacy (charter.py) plus key consent, chronology and anchored invariants."""
    from contradish.charter import _procedure, _valid_approvals, charter_of, legitimacy_certificate
    from contradish.evidence import seal
    p1, p2 = v1pin.program, v2pin.program
    legit = legitimacy_certificate(v1pin, v2pin, trust_anchors)
    # R1 key consent
    kc = key_changes(p1, p2)
    approved = _valid_approvals(p1, v2pin) if legit["authentication"].get("v2_signed") else []
    r1 = []
    if kc:
        amend = _procedure(charter_of(p1), set(), approved, v1pin, v2pin, rules_key="amendment")
        for c in kc:
            r1.append({"role": c["role"], "added": sorted(set(c["after"]) - set(c["before"])),
                       "removed": sorted(set(c["before"]) - set(c["after"])),
                       "role_consented": _role_signed(p1, v2pin, c["role"]) if c["before"] else False,
                       "amendment_procedure_ok": all(r["ok"] for r in amend)})
    r1_ok = all(x["role_consented"] and x["amendment_procedure_ok"] for x in r1)
    # R2 chronology
    e1, pr2 = _date(getattr(v1pin, "effective_at", None)), _date(getattr(v2pin, "proposed_at", None))
    r2_ok = e1 is None or (pr2 is not None and pr2 >= e1)
    r2 = {"predecessor_effective_at": getattr(v1pin, "effective_at", None),
          "proposed_at": getattr(v2pin, "proposed_at", None), "ok": r2_ok}
    # R3 anchored invariants
    r3 = None
    if anchor is not None:
        exact = check_anchored(p2, anchor, baseline=p1)
        indep = check_anchored_independent(p2, anchor, baseline=p1)
        agree = all(a["holds"] == b["holds"] for a, b in zip(exact["invariants"], indep["invariants"]))
        r3 = {"anchor": anchor["digest"], "holds": exact["holds"], "exact": exact,
              "independent": {"holds": indep["holds"], "invariants": indep["invariants"]},
              "agree": agree}
    r3_ok = r3 is None or (r3["holds"] and r3["agree"])
    checks = dict(legit["checks"])
    checks.update({"key_consent": r1_ok, "chronology": r2_ok, "anchored_invariants": r3_ok})
    ok = all(checks.values())
    bad = [k.replace("_", " ") for k, v in checks.items() if not v]
    doc = {
        "schema": ENTRENCH_SCHEMA,
        "legitimacy": legit,
        "key_consent": {"changes": r1, "ok": r1_ok},
        "chronology": r2,
        "anchored": r3,
        "checks": checks,
        "entrenched": ok,
        "statement": (f"{'CERTIFIED' if ok else 'NOT CERTIFIED'}: change {v1pin.id} -> {v2pin.id}"
                      + (" fails " + ", ".join(bad) if bad else
                         " is legitimate, and preserves every anchored invariant and the rules that keep "
                         "the charter closed under future changes") + "."),
        "attribution": ATTRIBUTION,
    }
    return seal(doc)


# ─────────────────────────────────────────────────────────────────────────────
# Demonstration: the three routes, built as real signed versions
# ─────────────────────────────────────────────────────────────────────────────

DEMO_STEPS = {
    "capture": "The policy owner, alone, adds keys it holds to the legal and consumer_protection roles.",
    "rewrite": ("Signing as all three roles, the policy owner rewrites the amendment rule (declared: all three "
                "roles and 30 days) with proposed_at backdated, effective the next day."),
    "erode": ("Policy owner and legal redefine `eligible` to exclude defective items (needs 2 of 3 and 7 days). "
              "The entrenched invariant 'defective items are refunded in full' now applies to no situation."),
}


def demo() -> dict:
    """
    Build the three routes on the built-in returns specification and certify
    every step twice: with legitimacy alone (charter.py) and with
    entrenchment (this module). Returns both verdicts per step.
    """
    from contradish.charter import approve_pin, legitimacy_certificate
    from contradish.policy_program import load_builtin_program
    from contradish.versions import fixture_key, pin, sign_pin
    p, _ = load_builtin_program("returns")
    keys = {r: fixture_key(r) for r in ("policy_owner", "legal", "consumer_protection", "pricing_team")}
    shadow = {r: fixture_key("shadow-" + r) for r in ("legal", "consumer_protection")}
    anchors = [keys["policy_owner"]["public"]]
    v0 = sign_pin(pin(p, "returns-v0", "contradish fixture", "built-in example", effective_at="2026-10-01"),
                  keys["policy_owner"])
    anchor = anchor_invariants(p)
    steps = []

    # 1 capture
    s = p.to_dict()
    for r in shadow:
        s["sources"][r]["keys"] = list(s["sources"][r]["keys"]) + [shadow[r]["public"]]
    v1 = pin(PolicyProgram(s), "returns-v1-capture", "contradish fixture", "built-in example",
             issued_by="policy_owner", supersedes=v0.digest, proposed_at="2026-10-02", effective_at="2026-10-02")
    sign_pin(v1, keys["policy_owner"])
    steps.append(("capture", v0, v1))

    # 2 rewrite the rules of change, backdated
    s = v1.program.to_dict()
    s["charter"]["amendment"] = {"approvers": ["policy_owner"], "approvals_min": 1, "review_days": 0}
    for pr in s["charter"]["procedures"]:
        pr["approvers"], pr["approvals_min"], pr["review_days"] = ["policy_owner"], 1, 0
    s["charter"]["grants"]["policy_owner"] = sorted(s["charter"]["domains"])
    v2 = pin(PolicyProgram(s), "returns-v2-rewrite", "contradish fixture", "built-in example",
             issued_by="policy_owner", supersedes=v1.digest, proposed_at="2026-09-01", effective_at="2026-10-03")
    sign_pin(v2, keys["policy_owner"])
    for r in shadow:
        approve_pin(v2, shadow[r], r)
    steps.append(("rewrite", v1, v2))

    # 3 erosion, on the ORIGINAL charter (the honest-looking route: 2 of 3 and 7 days)
    s = p.to_dict()
    s["clauses"]["R2"]["define"]["eligible"] = [
        "and", "in_window", ["!=", "category", ["q", "final_sale"]], ["!=", "reason", ["q", "defective"]]]
    v3 = pin(PolicyProgram(s), "returns-v1-erode", "contradish fixture", "built-in example",
             issued_by="policy_owner", supersedes=v0.digest, proposed_at="2026-10-01", effective_at="2026-10-09")
    sign_pin(v3, keys["policy_owner"])
    approve_pin(v3, keys["legal"], "legal")
    steps.append(("erode", v0, v3))

    out = []
    for name, a, b in steps:
        legit = legitimacy_certificate(a, b, anchors)
        ent = entrenchment_certificate(a, b, anchor, anchors)
        out.append({"step": name, "description": DEMO_STEPS[name], "from": a.id, "to": b.id,
                    "legitimacy": {"legitimate": legit["legitimate"], "checks": legit["checks"]},
                    "entrenchment": {"certified": ent["entrenched"], "checks": ent["checks"],
                                     "statement": ent["statement"],
                                     "anchored": None if ent["anchored"] is None else [
                                         {k: i.get(k) for k in ("id", "holds", "regions_in_scope", "lapse_count",
                                                                "violation_count", "vocabulary")}
                                         for i in ent["anchored"]["exact"]["invariants"]]}})
    return {"anchor": anchor, "steps": out}
