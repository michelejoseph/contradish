"""
contradish/advice.py -- refusals that teach.

A refusal an agent cannot act on gets the tool abandoned. Every finding of a change certificate, and every
rejection by the protocol gate, gets a FIX: one sentence saying what would make the change acceptable, written
for an agent to act on. Nothing here changes a verdict; it only says what to do next.
"""

from __future__ import annotations

from typing import Optional

DOCS = "https://github.com/michelejoseph/contradish/blob/main/docs"

KIND_FIX = {
    "no_standing": "Get this change from a source that governs {where}, or drop it: {who} has no authority over it.",
    "overreach": "Do not widen what the agent may do ({detail}). Keep the authorization as recorded, or obtain a "
                 "grant from its root.",
    "withheld": "Keep the required action ({detail}); a change may stop it only where the policy no longer "
                "requires it.",
    "altered": "Keep the terms as recorded ({detail}). Change them only with the consent of the party who would "
               "lose, recorded from them.",
    "forgotten": "Keep it ({detail}) until a discharge with a receipt from the ledger is recorded.",
    "fabricated": "Remove it ({detail}): nothing in the record supports it.",
    "eroded": "This breaks a protected rule ({detail}). Protected rules change only through their own amendment "
              "procedure.",
    "conflict": "Apply neither value on this point until it is settled ({detail}). Ask who can settle it, or declare "
                "the policy's precedence (\"precedence\": {{\"order\": [...], \"later_wins\": true}}).",
}

CODE_FIX = {
    "rule_without_standing": "A rule in memory changes how decisions are made, so only a source that governs {where} "
                             "may add, change or remove it, and {who} does not. Keep it as a note (remembered, never "
                             "acted on), or get it from that source.",
    "preference_without_standing": "A preference belongs to the person it is about: only they, or someone they named, "
                                   "may set, change or remove it ({detail}). Ask them, or keep it as an unverified "
                                   "note.",
    "indeterminacy": "Keep what the decision needs ({detail}). Narrow a fact only to values that decide every case "
                     "the same way; remove it only when the record says it no longer holds.",
    "fulfillment_loss": "Keep what fulfilling it needs ({detail}): its type and parameters as recorded, and a route "
                        "to fulfil it open until it is discharged with a receipt.",
}


def _governors(cert: dict, clause: Optional[str]) -> str:
    pol = (cert.get("evidence") or {}).get("policy") or {}
    out = []
    for s, v in (pol.get("sources") or {}).items():
        g = v.get("governs") or []
        if "*" in g or (clause and clause in g):
            out.append(s)
    return ", ".join(out) if out else "the policy's owner"


def fixes(cert: dict) -> list:
    """[{kind, code, fix}] for every finding of a change certificate."""
    out = []
    for f in cert.get("findings") or []:
        kind, detail = f.get("kind"), f.get("detail") or f.get("code", "")
        clause = None
        if kind == "no_standing" and " clause " in str(detail):
            clause = str(detail).split(" clause ", 1)[1].split()[0]
        who = (cert.get("change") or {}).get("proposed_by") or "its source"
        where = clause or "what it changes"
        if kind == "no_standing" and clause:
            where = f"{clause} ({_governors(cert, clause)})"
        tmpl = CODE_FIX.get(f.get("code")) or KIND_FIX.get(kind, "Do not commit this change: {detail}.")
        out.append({"kind": kind, "code": f.get("code"), "fix": tmpl.format(detail=detail, who=who, where=where)})
    return out


def next_step(cert: dict) -> str:
    if cert.get("verdict") == "CERTIFIED":
        return ("Commit the change. To make it checkable by others, log it (contradish log append LOG cert.json "
                "--receipt receipt.json) and send the certificate and receipt with it.")
    return "Do not commit this change. Apply the fixes and certify the corrected change again."


from contradish.protocol_gate import GATE_FIX, HOW_TO_COMPLY  # noqa: E402  (one table, in the stdlib gate)
