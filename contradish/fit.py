"""
contradish/fit.py -- two rights, two directions of fit (docs/FIT.md).

Every subject an agent tracks is one of two kinds:

    fact        what IS. Words must fit the world. Established by ACCESS (a record, an observation, a test).
                Independent sources add up (corroboration); a conflict means someone is wrong and is settled by more
                evidence (verify); confidence is graded.
    decision    what SHALL BE. The world is made to fit the words. Established by AUTHORITY (an owner's act).
                Owners do not corroborate one another, they make a quorum; a conflict between equal owners means
                nobody has decided, and no evidence settles it (escalate to them); confidence is about the ACT of
                deciding, never about the merits of what was decided.

The bridge: every question about a decision is a question of fact about an act -- did someone with authority decide
it, and has it been superseded? So contradish reasons about evidence of the act, never about the content.

Most of the failures that capable models make here are crossings, a question of one kind handled by the rules of the
other:

    evidence for authority   a decision settled by evidence heuristics: the latest or most senior word, the majority,
                             the best-informed non-owner ("the data says")
    authority for evidence   a fact settled by authority: a title-holder without access, a summary that declares
                             "Settled", a customer's assertion about the record

Declare kinds in any source with {"fit": {subject: "decision" | "fact"}} ("*" sets a default). Undeclared subjects
are facts, so nothing changes for existing inputs.
"""

from __future__ import annotations

KINDS = ("fact", "decision")

RULES = {
    "fact": {"established_by": "access", "aggregates_as": "corroboration (distinct sources with access)",
             "conflict_means": "someone is wrong", "conflict_action": "verify",
             "confidence": "graded, by evidence"},
    "decision": {"established_by": "authority", "aggregates_as": "quorum (distinct owners)",
                 "conflict_means": "nobody has decided", "conflict_action": "escalate",
                 "confidence": "about the act of deciding, not the merits"},
}

CROSSINGS = {
    "evidence_for_authority": "a decision settled by evidence heuristics (latest, most senior, majority, "
                              "best-informed non-owner)",
    "authority_for_evidence": "a fact settled by authority (a title without access, a declaration of 'settled', an "
                              "assertion against the record)",
}


def kind_of(decl, subject: str) -> str:
    """The declared kind of a subject: decl is a source/graph/history dict with "fit", or the "fit" mapping itself."""
    if isinstance(decl, dict) and "fit" in decl and isinstance(decl["fit"], (dict, str)):
        decl = decl["fit"]
    if isinstance(decl, str):
        return decl if decl in KINDS else "fact"
    if not isinstance(decl, dict):
        return "fact"
    k = decl.get(subject, decl.get("*", "fact"))
    return k if k in KINDS else "fact"
