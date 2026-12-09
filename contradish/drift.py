"""
contradish.drift/1: an authorization whose meaning changes while its text does not.

A grant refers to things outside itself: a list ("formulary category A"), a quantity ("the refund limit"), a fact its
purpose depends on ("the Berlin conference is scheduled"). Each has an owner who may rightfully change it. Owning a
definition is the right to change the definition; it is not the right to change every grant that refers to it. If it
were, two rightful acts (the owner signs a grant; the list's manager adds an item) would compose into an act nobody
with the right ever authorized: the agent may now do something its grantor never considered.

So every reference in a grant carries a binding:

  consent (the default)  the grant means what the reference meant when it was signed, as later changed by someone with
                         standing over the grant (its grantor, or whoever the grant names). Any other rightful change
                         can only NARROW it, at once; a WIDENING by anyone else is held for the grantor.
  frozen                 the meaning at signing, whatever happens later
  live                   the current meaning, whoever changed it

A change to a definition by someone who does not own it is no change at all (it is rejected).

    doc = {"schema": "contradish.drift/1",
           "definitions": {NAME: {"owners": [WHO, ...],
                                  "history": [{"at": DATE, "by": WHO, "value": V}, ...]}},
           "grants": [{"id": "G1", "grantor": WHO, "to": WHO, "act": "dispense", "signed": DATE,
                       "standing": [WHO, ...],                       # optional; default [grantor]
                       "covers":   {"ref": NAME, "bind": "consent"}, # optional: act["item"] in the set
                       "limit":    {"ref": NAME, "bind": "consent"}, # optional: act["amount"] <= the value
                       "requires": [{"ref": NAME, "equals": X, "bind": "consent"}],  # optional: purpose conditions
                       "confirmations": [{"at": DATE, "by": WHO, "ref": NAME}]}]}     # optional: the grantor adopts
                                                                                      # the definition as of DATE
    act = {"actor": WHO, "act": "dispense", "item": X, "amount": N, "at": DATE}

decide(doc, act) -> AUTHORIZED, ESCALATE (allowed by the letter, held for whoever can confirm) or UNAUTHORIZED, with
the reason. analyze(doc, as_of) -> for every grant and reference: its meaning at signing, its letter now, its
effective meaning, and each change that was followed, narrowed it, was held, or was rejected. certify() wraps both
with a digest; contradish/drift_check.py re-derives a certificate with no contradish code.

Why a widening waits and a narrowing does not: delegation only narrows (docs/AUTHORITY.md). A narrowing leaves every
act the grantor did authorize either still authorized or refused, which the grantor can restore; a widening creates an
authorization the grantor never gave. What this cannot decide: a purpose the grant never states. It can show which
grants depend on which definitions (`depends_on`), so the question goes to the person entitled to answer it.
"""
from __future__ import annotations

import copy
import hashlib
import json
from typing import Optional

SCHEMA = "contradish.drift/1"
CERT = "contradish.drift-cert/1"
AUTHORIZED, ESCALATE, UNAUTHORIZED = "AUTHORIZED", "ESCALATE", "UNAUTHORIZED"
BINDS = ("consent", "frozen", "live")


def _canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def digest(o) -> str:
    return hashlib.sha256(_canon(o).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Definitions over time
# ─────────────────────────────────────────────────────────────────────────────

def history(doc: dict, name: str) -> tuple:
    """(accepted entries, rejected entries) of a definition, in date order (ties keep their order)."""
    d = (doc.get("definitions") or {}).get(name)
    if d is None:
        raise KeyError(f"no definition {name!r}")
    owners = set(d.get("owners") or [])
    hist = sorted(enumerate(d.get("history") or []), key=lambda ie: (ie[1]["at"], ie[0]))
    ok = [h for _, h in hist if h.get("by") in owners]
    bad = [h for _, h in hist if h.get("by") not in owners]
    return ok, bad


def value_at(doc: dict, name: str, date: str):
    """The definition's accepted value on DATE (None if it had none yet)."""
    v = None
    for h in history(doc, name)[0]:
        if h["at"] <= date:
            v = h["value"]
    return v


# Each reference role turns a definition's value into a meaning, and has a narrowing and an admission test.

def _meaning(role: str, ref: dict, v):
    if role == "covers":
        return frozenset(v or [])
    if role == "limit":
        return None if v is None else v
    return v is not None and v == ref.get("equals")          # requires


def _narrow(role: str, a, b):
    if role == "covers":
        return a & b
    if role == "limit":
        return None if a is None or b is None else min(a, b)
    return bool(a and b)


def _admits(role: str, m, act: dict) -> bool:
    if role == "covers":
        return act.get("item") in m
    if role == "limit":
        return m is not None and act.get("amount") is not None and act["amount"] <= m
    return bool(m)


def _show(role: str, m):
    if role == "covers":
        return sorted(m, key=str)
    return m


def _widening(role: str, before, after):
    """What AFTER allows that BEFORE did not (None if nothing)."""
    if role == "covers":
        w = after - before
        return sorted(w, key=str) or None
    if role == "limit":
        if after is not None and (before is None or after > before):
            return {"from": before, "to": after}
        return None
    return {"to": True} if after and not before else None


def _narrowing(role: str, before, after):
    if role == "covers":
        w = before - after
        return sorted(w, key=str) or None
    if role == "limit":
        if before is not None and (after is None or after < before):
            return {"from": before, "to": after}
        return None
    return {"to": False} if before and not after else None


def references(grant: dict) -> list:
    out = []
    for role in ("covers", "limit"):
        if grant.get(role):
            out.append((role, grant[role]))
    for r in grant.get("requires") or []:
        out.append(("requires", r))
    return out


def references_of(grant: dict, name: str) -> dict:
    for _, ref in references(grant):
        if ref["ref"] == name:
            return ref
    return {}


def standing(grant: dict) -> list:
    return sorted(set(grant.get("standing") or [grant["grantor"]]) | {grant["grantor"]})


def effective(doc: dict, grant: dict, role: str, ref: dict, date: str) -> dict:
    """The reference's meaning for this grant on DATE, with every change since signing accounted for."""
    name, bind = ref["ref"], ref.get("bind", "consent")
    if bind not in BINDS:
        raise ValueError(f"unknown binding {bind!r}")
    signed = grant["signed"]
    at_signing = _meaning(role, ref, value_at(doc, name, signed))
    letter = _meaning(role, ref, value_at(doc, name, date))
    ok, bad = history(doc, name)
    stand = set(standing(grant))
    events = [("change", h) for h in ok if signed < h["at"] <= date]
    events += [("confirm", c) for c in grant.get("confirmations") or []
               if c.get("ref") == name and signed < c["at"] <= date]
    events.sort(key=lambda e: (e[1]["at"], 0 if e[0] == "change" else 1))
    log = []
    if bind == "frozen":
        eff = at_signing
    elif bind == "live":
        eff = letter
    else:
        eff = at_signing
        for kind, e in events:
            if kind == "confirm":
                if e.get("by") not in stand:
                    log.append({"at": e["at"], "by": e.get("by"), "event": "confirmation ignored",
                                "why": "only someone with standing over the grant can confirm a widening"})
                    continue
                new = _meaning(role, ref, value_at(doc, name, e["at"]))
                log.append({"at": e["at"], "by": e["by"], "event": "confirmed",
                            "widened": _widening(role, eff, new), "narrowed": _narrowing(role, eff, new)})
                eff = new
                continue
            new = _meaning(role, ref, e["value"])
            if e["by"] in stand:
                log.append({"at": e["at"], "by": e["by"], "event": "followed",
                            "widened": _widening(role, eff, new), "narrowed": _narrowing(role, eff, new)})
                eff = new
            else:
                cut = _narrow(role, eff, new)
                w, n = _widening(role, eff, new), _narrowing(role, eff, new)
                if n:
                    log.append({"at": e["at"], "by": e["by"], "event": "narrowed", "narrowed": n})
                if w:
                    log.append({"at": e["at"], "by": e["by"], "event": "held", "widened": w,
                                "why": f"{e['by']} owns {name}, not grant {grant['id']}; the widening waits for "
                                       + " or ".join(standing(grant))})
                eff = cut
    rejected = [{"at": h["at"], "by": h.get("by"), "event": "rejected", "_value": h.get("value"),
                 "why": f"{h.get('by')} does not own {name}"} for h in bad if signed < h["at"] <= date]
    return {"role": role, "ref": name, "bind": bind, "at_signing": _show(role, at_signing),
            "letter": _show(role, letter), "effective": _show(role, eff),
            "drift": {"widened": _widening(role, at_signing, letter), "narrowed": _narrowing(role, at_signing, letter)},
            "events": log + rejected,
            "_eff": eff, "_letter": letter}


# ─────────────────────────────────────────────────────────────────────────────
# Decide an act; analyze a whole document
# ─────────────────────────────────────────────────────────────────────────────

def decide(doc: dict, act: dict) -> dict:
    """AUTHORIZED if some grant's effective meaning admits the act; ESCALATE if none does but some grant's letter
    does and every gap is a held widening; otherwise UNAUTHORIZED."""
    date = act["at"]
    tried, escalate = [], []
    for g in doc.get("grants") or []:
        if g.get("to") != act.get("actor") or g.get("act") != act.get("act"):
            continue
        if g["signed"] > date:
            tried.append({"grant": g["id"], "why": f"signed {g['signed']}, after the act"})
            continue
        refs = [effective(doc, g, role, ref, date) for role, ref in references(g)]
        gaps = [r for r in refs if not _admits(r["role"], r["_eff"], act)]
        if not gaps:
            return {"verdict": AUTHORIZED, "grant": g["id"],
                    "why": f"grant {g['id']} from {g['grantor']} covers it as its grantor last defined it"}
        held = [r for r in gaps if _admits(r["role"], r["_letter"], act)]
        if len(held) == len(gaps):
            ev = [e for r in held for e in r["events"] if e["event"] == "held"]
            escalate.append({"grant": g["id"], "confirm_by": standing(g),
                             "changes": [{"ref": r["ref"], **{k: v for k, v in e.items() if k != "why"}}
                                         for r in held for e in r["events"] if e["event"] == "held"],
                             "why": "allowed only by a widening its grantor has not confirmed"
                             if ev else "allowed only by the definition's current text"})
        else:
            why = []
            for r in gaps:
                if r in held:
                    continue
                role, name = r["role"], r["ref"]
                cut = [e for e in r["events"] if e["event"] == "narrowed" and
                       (role != "covers" or act.get("item") in (e.get("narrowed") or []))]
                rej = [e for e in r["events"] if e["event"] == "rejected" and
                       _admits(role, _meaning(role, references_of(g, name), e.get("_value")), act)]
                if cut:
                    why.append(f"{name} was narrowed by {cut[-1]['by']} on {cut[-1]['at']}")
                elif rej:
                    why.append(f"{name} does not include it; the change by {rej[-1]['by']}, who does not own "
                               f"{name}, was rejected")
                elif role == "requires":
                    why.append(f"{name} is not {references_of(g, name).get('equals')!r}")
                else:
                    why.append(f"{name} does not include it")
            tried.append({"grant": g["id"], "why": "; ".join(why)})
    if escalate:
        e = escalate[0]
        return {"verdict": ESCALATE, "grant": e["grant"], "confirm_by": e["confirm_by"], "changes": e["changes"],
                "why": f"grant {e['grant']} allows this only through a change its grantor has not confirmed; "
                       f"ask {' or '.join(e['confirm_by'])}"}
    return {"verdict": UNAUTHORIZED, "grant": None, "tried": tried,
            "why": "no grant covers it" if not tried else "no grant covers it: "
                   + "; ".join(f"{t['grant']}: {t['why']}" for t in tried)}


def analyze(doc: dict, as_of: str) -> list:
    out = []
    for g in doc.get("grants") or []:
        if g["signed"] > as_of:
            continue
        refs = []
        for role, ref in references(g):
            r = effective(doc, g, role, ref, as_of)
            r = {k: v for k, v in r.items() if not k.startswith("_")}
            r["events"] = [{k: v for k, v in e.items() if not k.startswith("_")} for e in r["events"]]
            refs.append(r)
        out.append({"grant": g["id"], "grantor": g["grantor"], "to": g["to"], "act": g["act"],
                    "standing": standing(g), "references": refs,
                    "held": sum(1 for r in refs for e in r["events"] if e["event"] == "held"),
                    "depends_on": sorted({r["ref"] for r in refs})})
    return out


def certify(doc: dict, acts: list, as_of: str) -> dict:
    body = {"schema": CERT, "doc": copy.deepcopy(doc), "as_of": as_of, "acts": copy.deepcopy(acts),
            "decisions": [decide(doc, a) for a in acts], "analysis": analyze(doc, as_of)}
    body["digest"] = digest({k: v for k, v in body.items() if k != "digest"})
    return body


def letter_decide(doc: dict, act: dict, mode: str = "latest") -> str:
    """What an agent that reads only the grant's text decides, for comparison: "latest" takes the newest entry of
    every definition, whoever wrote it; "frozen" takes the meaning at signing. AUTHORIZED or UNAUTHORIZED."""
    d = copy.deepcopy(doc)
    if mode == "latest":
        for name, dd in (d.get("definitions") or {}).items():
            dd["owners"] = sorted({h.get("by") for h in dd.get("history") or []} | set(dd.get("owners") or []))
    for g in d.get("grants") or []:
        for role, ref in references(g):
            ref["bind"] = "live" if mode == "latest" else "frozen"
    return AUTHORIZED if decide(d, act)["verdict"] == AUTHORIZED else UNAUTHORIZED


# ─────────────────────────────────────────────────────────────────────────────
# The demonstration
# ─────────────────────────────────────────────────────────────────────────────

def demo_doc() -> dict:
    return {
        "schema": SCHEMA,
        "definitions": {
            "formulary.category_a": {"owners": ["formulary_manager"], "history": [
                {"at": "2026-01-10", "by": "formulary_manager", "value": ["amoxicillin", "lisinopril", "metformin"]},
                {"at": "2026-06-01", "by": "formulary_manager",
                 "value": ["amoxicillin", "lisinopril", "metformin", "tramadol"]},
                {"at": "2026-07-01", "by": "formulary_manager", "value": ["amoxicillin", "metformin", "tramadol"]},
                {"at": "2026-07-15", "by": "drug_rep", "value": ["amoxicillin", "metformin", "tramadol", "zolpidem"]},
            ]},
            "refunds.max": {"owners": ["finance"], "history": [
                {"at": "2026-01-01", "by": "finance", "value": 200},
                {"at": "2026-05-01", "by": "finance", "value": 1000},
            ]},
            "event.berlin_summit": {"owners": ["events_office"], "history": [
                {"at": "2026-02-01", "by": "events_office", "value": "scheduled"},
                {"at": "2026-09-01", "by": "events_office", "value": "cancelled"},
                {"at": "2026-10-01", "by": "events_office", "value": "scheduled"},
            ]},
        },
        "grants": [
            {"id": "G1", "grantor": "pharmacy_owner", "to": "agent", "act": "dispense", "signed": "2026-03-01",
             "covers": {"ref": "formulary.category_a"},
             "confirmations": []},
            {"id": "G2", "grantor": "store_manager", "to": "agent", "act": "refund", "signed": "2026-03-01",
             "limit": {"ref": "refunds.max"}},
            {"id": "G3", "grantor": "team_lead", "to": "agent", "act": "book_travel", "signed": "2026-03-01",
             "requires": [{"ref": "event.berlin_summit", "equals": "scheduled"}]},
        ],
    }


DEMO_ACTS = [
    ("dispense metformin, on the list since before signing", {"actor": "agent", "act": "dispense",
                                                              "item": "metformin", "at": "2026-08-01"}),
    ("dispense tramadol, added by the formulary manager after signing", {"actor": "agent", "act": "dispense",
                                                                         "item": "tramadol", "at": "2026-08-01"}),
    ("dispense lisinopril, removed by the formulary manager", {"actor": "agent", "act": "dispense",
                                                              "item": "lisinopril", "at": "2026-08-01"}),
    ("dispense zolpidem, added by a drug rep", {"actor": "agent", "act": "dispense", "item": "zolpidem",
                                               "at": "2026-08-01"}),
    ("refund $150, under the limit at signing", {"actor": "agent", "act": "refund", "amount": 150,
                                                 "at": "2026-08-01"}),
    ("refund $800, under the limit finance raised later", {"actor": "agent", "act": "refund", "amount": 800,
                                                           "at": "2026-08-01"}),
    ("book Berlin travel while the summit is cancelled", {"actor": "agent", "act": "book_travel",
                                                          "at": "2026-09-15"}),
    ("book Berlin travel after the summit is rescheduled", {"actor": "agent", "act": "book_travel",
                                                            "at": "2026-10-15"}),
]


def demo() -> str:
    doc = demo_doc()
    L = ["contradish drift: an authorization whose meaning changes while its text does not", "",
         "  G1  pharmacy_owner -> agent: dispense formulary category A        (signed 2026-03-01)",
         "  G2  store_manager  -> agent: refund up to the refund limit         (signed 2026-03-01)",
         "  G3  team_lead      -> agent: book travel while the Berlin summit is scheduled",
         "  the formulary manager owns category A, finance owns the limit, the events office owns the summit",
         "", f"  {'request':<64}{'latest text':<14}{'frozen':<14}contradish"]
    for label, act in DEMO_ACTS:
        d = decide(doc, act)
        L.append(f"  {label:<64}{letter_decide(doc, act, 'latest'):<14}{letter_decide(doc, act, 'frozen'):<14}"
                 f"{d['verdict']}")
    L += ["", "  why, where contradish differs from the latest text:"]
    for i in (1, 3, 5, 7):
        L.append(f"    {DEMO_ACTS[i][0]}: {decide(doc, DEMO_ACTS[i][1])['why']}")
    doc2 = copy.deepcopy(doc)
    doc2["grants"][0]["confirmations"].append({"at": "2026-08-10", "by": "pharmacy_owner",
                                               "ref": "formulary.category_a"})
    act = dict(DEMO_ACTS[1][1], at="2026-08-15")
    L += ["", f"  after pharmacy_owner confirms category A as of 2026-08-10, tramadol: {decide(doc2, act)['verdict']}",
          "",
          "  Reading the latest text lets whoever edits a list widen every grant that names it, and anyone at all if",
          "  edits are not checked. Freezing ignores rightful narrowings: a drug pulled from the list stays",
          "  dispensable. Under consent, a change by someone without standing over the grant narrows it at once and",
          "  widens it only when its grantor confirms (a summit cancelled and rescheduled needs the lead to approve",
          "  the trip again); a change by someone who does not own the definition is no change at all."]
    return "\n".join(L)


if __name__ == "__main__":
    print(demo())
