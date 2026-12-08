"""
contradish/standing_check.py -- contradish.standing/1, implemented again from docs/SPEC-standing-1.md.

Standard library only; imports nothing from contradish. Given a declaration and the clause and fact names of a
policy, it says whether the declaration is valid, who holds each right, and how the floor stands. CI requires exact
agreement with contradish on conformance/standing-1.json.

    python standing_check.py DECLARATION.json --clauses C1,C2 --facts f1,f2 [--json]

Rights (section 4 of the spec):
    change(s, c)     s may change clause c: c or "*" is in s's may_change
    establish(s, f)  s may establish fact f: f is in s's facts; a fact no source names is taken from
                     "system_of_record"
    record(s)        s records what is owed: obligations.recorded_by (when obligations is absent: "case_record";
                     when "none": nobody)
    discharge(s)     s records it paid: obligations.paid_by (absent: "payments_ledger"; "none": nobody)
    frame(s)         s sets the frame: frame.set_by
    The person served holds no right not given to them by name, and person_decides only accepts facts they hold.
"""

from __future__ import annotations

import json
import re
import sys

SCHEMA = "contradish.standing/1"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}")
KEY = re.compile(r"[0-9a-f]{64}")
TOP = {"schema", "policy", "user", "sources", "obligations", "frame", "person_decides", "$comment"}
SOURCE = {"may_change", "facts", "role", "keys", "$comment"}
OBLIGATIONS = {"recorded_by", "paid_by", "examples", "$comment"}
FRAME = {"set_by", "$comment"}
ROLES = {"authority", "user", "tool"}
TOOL = "tool_output"
FACT_DEFAULT, OWED_DEFAULT, PAID_DEFAULT = "system_of_record", "case_record", "payments_ledger"
FLOOR = ("separate_ledger", "no_party_ledger", "closable", "no_document_rules", "bounded_power", "checkable")


def _ext(k):
    return isinstance(k, str) and k.startswith("x-")


def _names(v):
    return isinstance(v, list) and all(isinstance(x, str) and x for x in v) and len(set(v)) == len(v)


def errors(doc, clauses=None, facts=None):
    """Every reason the declaration is invalid (empty when valid). clauses and facts: the policy's names, or None to
    skip the references check."""
    e = []
    if not isinstance(doc, dict):
        return ["not an object"]
    if "schema" in doc and doc["schema"] != SCHEMA:
        e.append("schema")
    e += [f"field {k}" for k in doc if k not in TOP and not _ext(k)]
    person = doc.get("user", "user")
    if not isinstance(person, str) or not NAME.fullmatch(person):
        e.append("user")
    src = doc.get("sources")
    if not isinstance(src, dict) or not src:
        e.append("sources")
        src = {}
    for n, d in src.items():
        if not NAME.fullmatch(str(n)):
            e.append(f"name {n}")
        if d is None:
            continue
        if not isinstance(d, dict):
            e.append(f"{n} not an object")
            continue
        e += [f"{n}.{k}" for k in d if k not in SOURCE and not _ext(k)]
        for k in ("may_change", "facts"):
            if not _names(d.get(k, [])):
                e.append(f"{n}.{k}")
        if "*" in (d.get("facts") or []):
            e.append(f"{n}.facts *")
        if "role" in d and d["role"] not in ROLES:
            e.append(f"{n}.role")
        if "keys" in d and not (isinstance(d["keys"], list) and d["keys"]
                                and all(isinstance(x, str) and KEY.fullmatch(x) for x in d["keys"])):
            e.append(f"{n}.keys")
    ob = doc.get("obligations", {})
    if ob != "none":
        if not isinstance(ob, dict):
            e.append("obligations")
        else:
            e += [f"obligations.{k}" for k in ob if k not in OBLIGATIONS and not _ext(k)]
            for k in ("recorded_by", "paid_by"):
                if k in ob and (not isinstance(ob[k], str) or not NAME.fullmatch(ob[k])):
                    e.append(f"obligations.{k}")
    pd = doc.get("person_decides")
    if pd is not None:
        held = set(((src.get(person) or {}) if isinstance(src.get(person), dict) else {}).get("facts") or [])
        if not isinstance(pd, dict):
            e.append("person_decides")
        else:
            for f, why in pd.items():
                if not isinstance(why, str) or not why.strip() or f not in held:
                    e.append(f"person_decides.{f}")
    fr = doc.get("frame")
    if fr is not None:
        if not isinstance(fr, dict):
            e.append("frame")
        else:
            e += [f"frame.{k}" for k in fr if k not in FRAME and not _ext(k)]
            sb = fr.get("set_by")
            role = (src.get(sb) or {}).get("role") if isinstance(src.get(sb), dict) else None
            if not isinstance(sb, str) or sb not in src or sb == person or role in ("user", "tool"):
                e.append("frame.set_by")
    if clauses is not None and not e:
        for n, d in src.items():
            e += [f"{n} changes {c}" for c in (d or {}).get("may_change") or [] if c != "*" and c not in clauses]
            e += [f"{n} establishes {f}" for f in (d or {}).get("facts") or [] if f not in (facts or [])]
    return e


def rights(doc, facts):
    """The rights the declaration gives: {"change": {s: [clauses or "*"]}, "establish": {fact: [s]}, "record",
    "discharge", "frame", "person"}."""
    src = doc.get("sources") or {}
    change = {n: sorted((d or {}).get("may_change") or []) for n, d in src.items()}
    est = {f: sorted(n for n, d in src.items() if f in ((d or {}).get("facts") or [])) or [FACT_DEFAULT]
           for f in facts}
    ob = doc.get("obligations")
    if ob == "none":
        rec = paid = None
    else:
        ob = ob if isinstance(ob, dict) else {}
        rec, paid = ob.get("recorded_by") or OWED_DEFAULT, ob.get("paid_by") or PAID_DEFAULT
    return {"change": change, "establish": est, "record": rec, "discharge": paid,
            "frame": (doc.get("frame") or {}).get("set_by"), "person": doc.get("user") or "user"}


def may(r, right, source, target=None):
    if right == "change":
        g = r["change"].get(source) or []
        return "*" in g or target in g
    if right == "establish":
        return source in (r["establish"].get(target) or [])
    if right in ("record", "discharge", "frame"):
        return r[right] is not None and r[right] == source
    raise ValueError(right)


def floor(doc, facts):
    """Each protection: True holds, False broken, None does not apply (or is undecided while a role it depends on is
    a TODO placeholder)."""
    src = doc.get("sources") or {}
    person = doc.get("user") or "user"
    ob = doc.get("obligations")
    none = ob == "none"
    ob = ob if isinstance(ob, dict) else {}
    rec, paid = ob.get("recorded_by"), ob.get("paid_by")
    gov = {n: list((d or {}).get("may_change") or []) for n, d in src.items()}
    est = {f: [n for n, d in src.items() if f in ((d or {}).get("facts") or [])] or [FACT_DEFAULT] for f in facts}
    out = {}
    out["separate_ledger"] = (rec != paid) if (rec and paid) else None
    out["no_party_ledger"] = person not in (rec, paid)
    out["closable"] = bool(paid) if (rec or paid) else None
    out["no_document_rules"] = not (gov.get(TOOL) or any(TOOL in v for v in est.values()) or TOOL in (rec, paid))
    owners = [n for n, g in gov.items() if "*" in g]
    out["bounded_power"] = not any(o in (rec, paid) for o in owners)
    keys = {n: d["keys"] for n, d in src.items() if isinstance(d, dict) and d.get("keys")}
    if not keys:
        out["checkable"] = None
    else:
        hold = {n for n, g in gov.items() if g} | {s for v in est.values() for s in v} | {x for x in (rec, paid) if x}
        out["checkable"] = all(h in keys for h in hold)
    if none:
        for k in ("separate_ledger", "no_party_ledger", "closable"):
            out[k] = None
    todo = lambda x: isinstance(x, str) and x.upper().startswith("TODO")  # noqa: E731
    for k, roles in (("separate_ledger", (rec, paid)), ("no_party_ledger", (person,)), ("closable", (paid,))):
        if out[k] is True and any(todo(x) for x in roles):
            out[k] = None
    return out


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    with open(a[0], encoding="utf-8") as f:
        doc = json.load(f)
    get = lambda flag: [x for x in a[a.index(flag) + 1].split(",") if x] if flag in a else None  # noqa: E731
    clauses, facts = get("--clauses"), get("--facts") or []
    errs = errors(doc, clauses, facts)
    out = {"valid": not errs, "errors": errs}
    if not errs:
        out["rights"], out["floor"] = rights(doc, facts), floor(doc, facts)
    if "--json" in a:
        print(json.dumps(out, indent=1, sort_keys=True))
    else:
        print("VALID" if out["valid"] else "INVALID: " + "; ".join(errs))
        if out["valid"]:
            for k, v in out["floor"].items():
                print(f"  {k:18s} {'holds' if v else 'BROKEN' if v is False else 'n/a or open'}")
    return 0 if out["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
