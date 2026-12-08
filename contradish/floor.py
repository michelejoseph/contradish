"""
contradish/floor.py -- the floor: protections no declaration of authority may take away. (docs/FLOOR.md)

contradish enforces a declaration of who may change what. But a declaration can itself be unjust: a company could
declare that it alone records what it owes and that it alone records it paid, and every check would then faithfully
enforce that. Legitimate authority is more than declared authority. The floor is a short list of protections that
hold for every person and every institution alike, checked exactly against the declaration, with no model.

    separate_ledger     No one can both create and erase what is owed: the source that records an obligation is
                        not the source that records it paid.
    no_party_ledger     Neither side keeps the ledger alone: the person the system serves records neither what is
                        owed nor its payment (the same rule that keeps the institution from doing both).
    closable            What is owed can be closed legitimately: someone is named to record payment.
    no_document_rules   No document or tool output can change the rules, establish a fact or touch the ledger.
    bounded_power       No single party controls everything: a source that may change every clause does not also
                        keep the ledger.
    checkable           Every authority can be checked: every source that holds authority has a signing key, so its
                        changes cannot be forged (for standing receipts; not checked when no keys are declared).

Each protection reports holds (True, False, or None when it does not apply), why, and the fix. The receipt verifier
page computes the same list with its own code (contradish/templates/receipt_verify.js), from the opening statement.
"""

from __future__ import annotations

from typing import Optional

TOOL = "tool_output"

PROTECTIONS = (
    ("separate_ledger", "No one can both create and erase what is owed"),
    ("no_party_ledger", "Neither side keeps the ledger alone"),
    ("closable", "What is owed can be closed legitimately"),
    ("no_document_rules", "No document or tool output holds authority"),
    ("bounded_power", "No single party controls everything"),
    ("checkable", "Every authority can be checked"),
)


def holders(auth: dict) -> list:
    """Every source that holds some authority."""
    s = {x for x, gov in (auth.get("sources") or {}).items() if gov}
    s |= {x for v in (auth.get("fact_sources") or {}).values() for x in v}
    ob = auth.get("obligations") or {}
    s |= {x for x in (ob.get("recorded_by"), ob.get("paid_by")) if x}
    return sorted(s)


def check(auth: dict, keys_required: bool = False) -> list:
    """The floor for an authority in the standing receipt's form: {person, sources: {s: [clauses]},
    fact_sources: {fact: [s]}, obligations: {recorded_by, paid_by}, keys?: {s: public key}}."""
    person = auth.get("person")
    ob = auth.get("obligations") or {}
    rec, paid = ob.get("recorded_by"), ob.get("paid_by")
    srcs = auth.get("sources") or {}
    facts = auth.get("fact_sources") or {}
    out = {}

    def put(code, holds, why, fix=""):
        out[code] = {"code": code, "protection": dict(PROTECTIONS)[code], "holds": holds, "why": why,
                     "fix": "" if holds is not False else fix}

    if rec and paid and rec == paid:
        put("separate_ledger", False, f"{rec} both records what is owed and records it paid, so it can create and "
            "erase an obligation with nothing else to show it.", "Record what is owed and its payment in two "
            "separate sources.")
    elif rec and paid:
        put("separate_ledger", True, f"{rec} records what is owed; {paid}, a different source, records it paid.")
    else:
        put("separate_ledger", None, "The declaration does not name both who records what is owed and who records "
            "it paid.")
    kept = [r for r, who in (("what is owed", rec), ("payment", paid)) if who and who == person]
    put("no_party_ledger", not kept,
        f"The person served ({person}) records {' and '.join(kept)}." if kept else
        f"The person served ({person}) records neither what is owed nor its payment.",
        "Keep both in systems of record, as the institution's own ledger is kept apart from its payments.")
    put("closable", bool(paid), f"{paid} records payment." if paid else
        "Nobody is named to record payment, so nothing owed can be closed legitimately.",
        "Name the source that records payment.")
    doc = []
    if srcs.get(TOOL):
        doc.append("may change " + ", ".join(srcs[TOOL]))
    tf = sorted(f for f, v in facts.items() if TOOL in v)
    if tf:
        doc.append("may establish " + ", ".join(tf))
    if TOOL in (rec, paid):
        doc.append("keeps the ledger")
    put("no_document_rules", not doc,
        f"{TOOL} " + "; ".join(doc) + ": any document or tool result the system reads could use that authority."
        if doc else "No document or tool output holds any authority.",
        "Give documents and tool outputs no authority; route every change through a named source.")
    owners = sorted(x for x, g in srcs.items() if "*" in (g or []))
    both = [x for x in owners if x in (rec, paid)]
    put("bounded_power", not both,
        f"{', '.join(both)} may change every clause and also keeps the ledger." if both else
        "No source that may change every clause also keeps the ledger.",
        "Separate whoever owns the whole policy from whoever records what is owed and paid.")
    keys = auth.get("keys") or {}
    if not keys and not keys_required:
        put("checkable", None, "No signing keys are declared; this protection is checked on standing receipts.")
    else:
        missing = [x for x in holders(auth) if x not in keys]
        put("checkable", not missing,
            f"No key for {', '.join(missing)}: their changes are taken on the issuer's word." if missing else
            "Every source that holds authority has a signing key.",
            "Give every source that holds authority a signing key (contradish receipt keygen).")
    return [out[c] for c, _ in PROTECTIONS]


def check_declaration(spec: dict, declared: dict, keys: Optional[dict] = None) -> list:
    """The floor for a policy and a declaration in contradish scan's form."""
    from contradish import receipt as R
    _spec2, _kit, auth = R._authority(spec, declared, keys)
    none = declared.get("obligations") == "none"
    ob = declared.get("obligations") if isinstance(declared.get("obligations"), dict) else {}
    auth["obligations"] = {"recorded_by": ob.get("recorded_by"), "paid_by": ob.get("paid_by")}
    fl = check(auth, keys_required=bool(keys))
    if none:                                           # declared to owe nothing: the ledger protections do not apply
        for p in fl:
            if p["code"] in ("separate_ledger", "no_party_ledger", "closable"):
                p.update(holds=None, fix="", why="The declaration says the agent owes no one anything "
                                                 "(\"obligations\": \"none\").")
    # While a declaration is being written, two things read differently than on a receipt (whose floor is unchanged):
    # a declaration that keeps no ledger at all has nothing owed to close, and a protection that holds only because
    # a TODO placeholder fills a role is not yet decided.
    if not none and not ob.get("recorded_by") and not ob.get("paid_by"):
        for p in fl:
            if p["code"] == "closable":
                p.update(holds=None, fix="", why="No ledger of what is owed is declared. If the agent owes people "
                                                 "anything (refunds, payments, deliveries), name who records it and "
                                                 "who records it paid.")
    # Each protection depends on named roles; one that holds while a role it depends on is still a TODO placeholder
    # is open, not decided (docs/SPEC-standing-1.md, "The floor").
    def todo(x) -> bool:
        return isinstance(x, str) and x.upper().startswith("TODO")
    depends = {"separate_ledger": [ob.get("recorded_by"), ob.get("paid_by")],
               "no_party_ledger": [auth.get("person")], "closable": [ob.get("paid_by")]}
    for p in fl:
        hit = sorted({x for x in depends.get(p["code"], []) if todo(x)})
        if p["holds"] is True and hit:
            p.update(holds=None, why="undecided until " + ", ".join(hit) + " names a real source. " + p["why"])
    return fl


def broken(floor: list) -> list:
    return [p for p in floor if p["holds"] is False]


def render(floor: list) -> list:
    L = ["The floor (protections no declaration may take away):"]
    for p in floor:
        mark = {True: "holds  ", False: "BROKEN ",
                None: "open   " if p["why"].startswith("undecided") else "n/a    "}[p["holds"]]
        L.append(f"  {mark} {p['protection']}: {p['why']}")
        if p["holds"] is False:
            L.append(f"          fix: {p['fix']}")
    return L
