"""
contradish/hub.py -- one declaration, read by every module that needs to know who may change what.

A team writes who may change which clause and establish which fact once, as a standing declaration
(contradish.standing/1, docs/SPEC-standing-1.md). The newer modules read it instead of carrying their own copy:

  drift_from_standing      the owners of every definition a grant refers to (docs/DRIFT.md): a clause's owners are the
                           sources that may change it, a fact's are the sources that may establish it
  inquiry_from_standing    whether each source has standing on the unknown it answers (docs/INQUIRY.md): exactly when
                           the declaration lets the party it asks establish that fact

Authority objects and conservation already sign standing as authority/1 grants (docs/AUTHORITY.md,
docs/CONSERVATION.md). The preservation and institution models (docs/PRESERVATION.md) are self-contained theory
instances and keep their own small tables.
"""
from __future__ import annotations

import copy

from contradish import drift as D
from contradish import inquiry as Q


def drift_from_standing(declaration: dict, definitions: dict, grants: list) -> dict:
    """A contradish.drift/1 document whose owners come from a standing declaration (contradish.standing/1), so the
    team writes who may change what once. Each definition is {"history": [...]}, optionally with "kind": "clause" or
    "fact". A clause's owners are the sources that may change it; a fact's are the sources that may establish it.
    Without "kind", a name some source lists under "facts" is a fact; anything else is a clause."""
    from contradish import standing_decl as SD
    errs = SD.validate(declaration)
    if errs:
        raise ValueError("the declaration is not valid: " + "; ".join(str(e) for e in errs[:3]))
    named_facts = {f for v in (declaration.get("sources") or {}).values() for f in ((v or {}).get("facts") or [])}
    defs = {}
    for name, d in definitions.items():
        kind = d.get("kind") or ("fact" if name in named_facts else "clause")
        owners = SD.establishers(declaration, name) if kind == "fact" else SD.changers(declaration, name)
        defs[name] = {"owners": owners, "history": d["history"], "from": f"contradish.standing/1 ({kind})"}
    return {"schema": D.SCHEMA, "definitions": defs, "grants": grants}


def inquiry_from_standing(declaration: dict, problem: dict) -> dict:
    """The problem with every source's standing read from a standing declaration (contradish.standing/1): a source
    has standing on its unknown exactly when the declaration lets the party it asks ("who") establish that fact. A
    fact the declaration does not name is established by system_of_record. The team writes who may establish what
    once; no flag is set by hand."""
    from contradish import standing_decl as SD
    errs = SD.validate(declaration)
    if errs:
        raise ValueError("the declaration is not valid: " + "; ".join(str(e) for e in errs[:3]))
    out = copy.deepcopy(problem)
    for s in out["sources"]:
        if "who" not in s:
            raise ValueError(f"source {s['id']}: name the party it asks in \"who\", as the declaration names it")
        s["standing"] = SD.may_establish(declaration, s["who"], s["unknown"])
    out["x-standing-from"] = "contradish.standing/1"
    return out


PHARMACY_DECLARATION = {
    "schema": "contradish.standing/1", "policy": "pharmacy refills", "user": "patient",
    "sources": {"pharmacy_owner": {"may_change": ["*"]},
                "prescriber_office": {"facts": ["prescriber_ok"]},
                "identity_check": {"facts": ["identity_verified"]},
                "order_system": {"facts": ["refund_eligible"]},
                "patient": {"facts": ["preferred_store"]}},
    "obligations": {"recorded_by": "order_system", "paid_by": "payments_ledger"},
}
PHARMACY_WHO = {"call_prescriber": "prescriber_office", "ask_patient_about_prescriber": "patient",
                "check_id": "identity_check", "order_system": "order_system", "survey_patient": "patient"}


def pharmacy_from_standing() -> dict:
    """The pharmacy problem with standing read from its declaration instead of set by hand."""
    p = Q.pharmacy()
    for s in p["sources"]:
        s.pop("standing", None)
        s["who"] = PHARMACY_WHO[s["id"]]
    return inquiry_from_standing(PHARMACY_DECLARATION, p)
