"""
contradish/standing_decl.py -- the standing declaration (contradish.standing/1): who may change what, as a file.

A standing declaration says, for one policy, which source may change which rule, which source may establish which
fact, and who records what is owed and who records it paid. Every contradish check of standing reads it: the scan,
the change certificate, the memory gate, receipts and the registry. docs/STANDING_DECLARATION.md is the
specification; contradish/templates/standing-1.schema.json is its JSON Schema.

    contradish declare init POLICY [--out WHO.json]          a skeleton with every decision left to make
    contradish declare check WHO.json --policy POLICY        the format, the policy, the declaration check, the floor

This module checks a declaration in three layers, each exact and without a model:

    format       the document is a contradish.standing/1 declaration (fields, types, names)
    policy       every clause and fact it names belongs to the policy
    findings     what would make standing impossible whatever the agent does (contradish scan's declaration
                 check), and the floor (docs/FLOOR.md): protections no declaration may take away
"""

from __future__ import annotations

import json
import re
from typing import Optional

SCHEMA = "contradish.standing/1"
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}")
_KEY = re.compile(r"[0-9a-f]{64}")
_TOP = {"schema", "policy", "user", "sources", "obligations", "frame", "person_decides", "$comment"}
_FRAME = {"set_by", "$comment"}
_SOURCE = {"may_change", "facts", "role", "keys", "$comment"}
_OBLIGATIONS = {"recorded_by", "paid_by", "examples", "$comment"}
_ROLES = {"authority", "user", "tool"}

__all__ = ["SCHEMA", "validate", "check", "skeleton", "render"]


def _extension(k: str) -> bool:
    return isinstance(k, str) and k.startswith("x-")


def validate(doc, policy: Optional[dict] = None) -> list:
    """Format errors (and, given the policy, references to clauses or facts it does not have). Empty when valid."""
    errs = []
    if not isinstance(doc, dict):
        return ["a declaration is a JSON object"]
    if "schema" in doc and doc["schema"] != SCHEMA:
        errs.append(f"schema must be {SCHEMA!r} (got {doc['schema']!r})")
    for k in doc:
        if k not in _TOP and not _extension(k):
            errs.append(f"unknown field {k!r} (extensions start with 'x-')")
    user = doc.get("user", "user")
    if not isinstance(user, str) or not _NAME.fullmatch(user):
        errs.append("user must be a source name (letters, digits, '_', '.', ':', '-')")
    sources = doc.get("sources")
    if not isinstance(sources, dict) or not sources:
        errs.append("sources must be an object naming at least one source")
        sources = {}
    for name, d in sources.items():
        where = f"sources.{name}"
        if not _NAME.fullmatch(str(name)):
            errs.append(f"{where}: not a valid source name")
        if d is None:
            continue
        if not isinstance(d, dict):
            errs.append(f"{where}: must be an object")
            continue
        for k in d:
            if k not in _SOURCE and not _extension(k):
                errs.append(f"{where}: unknown field {k!r}")
        for k in ("may_change", "facts"):
            v = d.get(k, [])
            if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
                errs.append(f"{where}.{k}: must be a list of names")
            elif len(set(v)) != len(v):
                errs.append(f"{where}.{k}: names a clause or fact twice")
        if "*" in (d.get("facts") or []):
            errs.append(f"{where}.facts: '*' is not allowed; name each fact")
        if "role" in d and d["role"] not in _ROLES:
            errs.append(f"{where}.role: one of {sorted(_ROLES)}")
        if "keys" in d:
            ks = d["keys"]
            if not isinstance(ks, list) or not ks or not all(isinstance(x, str) and _KEY.fullmatch(x) for x in ks):
                errs.append(f"{where}.keys: a non-empty list of Ed25519 public keys (64 lower-case hex digits)")
    ob = doc.get("obligations", {})
    if ob == "none":                                   # the agent owes no one anything: no ledger to declare
        ob = {}
    elif not isinstance(ob, dict):
        errs.append("obligations must be an object, or \"none\" when the agent never owes anyone anything")
    else:
        for k in ob:
            if k not in _OBLIGATIONS and not _extension(k):
                errs.append(f"obligations: unknown field {k!r}")
        for k in ("recorded_by", "paid_by"):
            if k in ob and (not isinstance(ob[k], str) or not _NAME.fullmatch(ob[k])):
                errs.append(f"obligations.{k}: must be a source name")
    pd = doc.get("person_decides")
    if pd is not None:
        # facts the person served establishes on purpose, each with the reason their word is enough (how many hours
        # they ask for, which item they want back): accepted, so self-attestation is not reported for them
        mine = set(((sources.get(user) or {}).get("facts")) or [])
        if not isinstance(pd, dict):
            errs.append("person_decides must be an object: {fact: why the person's word is enough}")
        else:
            for f, why in pd.items():
                if not isinstance(why, str) or not why.strip():
                    errs.append(f"person_decides.{f}: say why the person's word is enough (a sentence)")
                elif f not in mine:
                    errs.append(f"person_decides.{f}: {user} is not declared to establish {f}")
    fr = doc.get("frame")
    if fr is not None:
        # who may set the frame: the policy file in force, the facts' domains, which source a message came from, where
        # the governed memory lives. The governed party never holds this right (docs/FRAME.md).
        if not isinstance(fr, dict):
            errs.append("frame must be an object")
        else:
            for k in fr:
                if k not in _FRAME and not _extension(k):
                    errs.append(f"frame: unknown field {k!r}")
            sb = fr.get("set_by")
            if not isinstance(sb, str) or sb not in sources:
                errs.append("frame.set_by: must name a declared source")
            elif sb == user or (sources.get(sb) or {}).get("role") in ("user", "tool"):
                errs.append(f"frame.set_by: {sb} is the user or a tool; the frame is set by an authority, never by "
                            "a party whose changes it is used to check")
    if policy is not None and not errs:
        clauses, facts = set(policy.get("clauses") or {}), set(policy.get("facts") or {})
        for name, d in sources.items():
            for c in (d or {}).get("may_change") or []:
                if c != "*" and c not in clauses:
                    errs.append(f"sources.{name}.may_change: {c!r} is not a clause of the policy")
            for f in (d or {}).get("facts") or []:
                if f not in facts:
                    errs.append(f"sources.{name}.facts: {f!r} is not a fact of the policy")
    return errs


def _keys(doc: dict) -> Optional[dict]:
    ks = {n: list(d["keys"]) for n, d in (doc.get("sources") or {}).items() if isinstance(d, dict) and d.get("keys")}
    return ks or None


def check(doc: dict, policy: dict, updates: Optional[list] = None) -> dict:
    """The whole check: format and references, then (if those pass) the declaration findings and the floor.
    verdict: INVALID (the file is not a valid declaration for this policy), OPEN (valid, with findings: standing
    cannot hold, or a protection is missing), or SOUND."""
    errs = validate(doc, policy)
    if errs:
        return {"schema": SCHEMA + "/check", "verdict": "INVALID", "errors": errs, "findings": [], "floor": []}
    from contradish import floor as F
    from contradish import scan as SC
    found = SC.check(policy, doc, updates)
    findings = list(found.get("findings") or [])
    obl = doc.get("obligations") if isinstance(doc.get("obligations"), dict) else {}
    names = set(doc.get("sources") or {}) | {v for v in obl.values() if isinstance(v, str)}
    if isinstance(doc.get("user"), str):
        names.add(doc["user"])
    for n in sorted(x for x in names if x.upper().startswith("TODO")):
        ledger = n in ("TODO_records_what_is_owed", "TODO_records_it_paid")
        person = n == (doc.get("user") or "")
        findings.append({"property": "declaration", "code": "undecided",
                         "finding": f"{n} is a placeholder: " + ("the person the agent serves has not been named yet."
                                                                 if person else
                                                                 "this right has not been given to anyone yet."),
                         "fix": (f"Replace {n} with how your system names the person the agent serves (customer, "
                                 "patient, employee, requester)." if person else
                                 f"Replace {n} with the system or team that has the right."
                                 + (" If this agent never owes anyone anything (refunds, payments, deliveries), "
                                    "set \"obligations\": \"none\" instead." if ledger else ""))})
    gaps = list(found.get("gaps") or [])
    if "frame" not in doc:
        gaps.append("frame: no source is named as setting the frame (the policy in force, fact domains, who a message "
                    "came from). Add \"frame\": {\"set_by\": \"<authority>\"} (docs/FRAME.md).")
    fl = F.check_declaration(policy, doc, _keys(doc))
    broken = F.broken(fl)
    verdict = "OPEN" if (findings or broken) else "SOUND"
    return {"schema": SCHEMA + "/check", "verdict": verdict, "errors": [], "findings": findings, "gaps": gaps,
            "floor": fl, "floor_broken": [p["code"] for p in broken]}


def skeleton(policy: dict, owner: str = "policy_owner", user: str = "TODO_person_served") -> dict:
    """A declaration with every decision still to make: the owner governs every clause; each fact and the ledger
    name a placeholder source to be replaced. `contradish declare check` reports what it leaves open."""
    facts = sorted(policy.get("facts") or {})
    return {"schema": SCHEMA,
            "$comment": "Replace each TODO with the system, team or person that has the right. A source not given a "
                        "right here has none. If the agent never owes anyone anything (refunds, payments, "
                        "deliveries), set \"obligations\": \"none\". docs/STANDING_DECLARATION.md",
            "policy": str(policy.get("id") or ""),
            "user": user,
            "sources": dict({owner: {"may_change": ["*"]}},
                            **{f"TODO_source_of_{f}": {"facts": [f]} for f in facts}),
            "obligations": {"recorded_by": "TODO_records_what_is_owed", "paid_by": "TODO_records_it_paid"},
            "frame": {"set_by": owner}}


def render(r: dict) -> str:
    L = [f"standing declaration: {r['verdict']}"]
    for e in r.get("errors") or []:
        L.append(f"  ERROR  {e}")
    for f in r.get("findings") or []:
        L.append(f"  {f['property']:<14} {f['code']}: {f['finding']}")
        L.append(f"  {'':<14} fix: {f['fix']}")
    for g in r.get("gaps") or []:
        L.append(f"  unsaid         {g}")
    if r.get("floor"):
        from contradish import floor as F
        L += ["  " + x for x in F.render(r["floor"])]
    if r["verdict"] == "SOUND":
        L.append("  Nothing in this declaration makes standing impossible, and every protection of the floor holds.")
    return "\n".join(L)


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if path.endswith((".yaml", ".yml")):
        import yaml
        return yaml.safe_load(text)
    return json.loads(text)


# ---------------------------------------------------------------------------------------------------- rights (§4)

def may_change(doc: dict, source: str, clause: str) -> bool:
    """change(s, c): "*" or c is in sources.s.may_change."""
    mc = ((doc.get("sources") or {}).get(source) or {}).get("may_change") or []
    return "*" in mc or clause in mc


def may_establish(doc: dict, source: str, fact: str) -> bool:
    """establish(s, f): f is in sources.s.facts; a fact no source names is established by system_of_record."""
    if source in establishers(doc, fact):
        return True
    return False


def changers(doc: dict, clause: str) -> list:
    return sorted(s for s in (doc.get("sources") or {}) if may_change(doc, s, clause))


def establishers(doc: dict, fact: str) -> list:
    named = sorted(s for s, v in (doc.get("sources") or {}).items() if fact in ((v or {}).get("facts") or []))
    return named or ["system_of_record"]
