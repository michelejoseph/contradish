"""
contradish/commitments.py -- every promise an AI agent makes to a person, checked for standing as it is made, and kept
in a ledger of what is owed. (docs/OBLIGATION_LEDGER.md)

An agent acting for a business does not only call tools. It tells people what will happen: "your refund is on its
way", "I'll waive the fee", "you'll get a callback tomorrow". Agency law distinguishes actual authority (what the
business granted) from apparent authority (what it led the person to believe), and a business can be held to what its
agent promised whether or not the policy allowed it. So every promise is either an obligation the business has, or
exposure it did not choose. Today neither is recorded anywhere.

    from contradish import Guard
    from contradish.commitments import CommitmentLedger, assess, promises_from

    guard = Guard("policy.json")
    ledger = CommitmentLedger("commitments.jsonl")
    c = assess(guard, evidence, promises_from(agent_reply), person="cust-42", as_of="2026-12-05", request_id="r-9")
    ledger.record(c)                    # backed promises open obligations; the rest are logged as exposure
    ledger.observe("cust-42", executed_calls, as_of="2026-12-06")   # a promise is kept when the call is made
    ledger.release(entry_id, by="cust-42")                          # only the person owed may release it

Each promise is judged exactly as the guard judges a call the agent proposes to make now (the same policy, the same
established evidence, the same certificate, re-derived by contradish/evidence_check.py), and classed:

    backed       the policy requires or permits it on what is established: an obligation, opened in the ledger
    unsettled    it would be owed only if facts not yet established turn out a certain way: a premature promise;
                 the ledger records it as conditional exposure, with the facts that would settle it
    unbacked     a reversible action the established facts do not justify: exposure
    ruled_out    the policy forbids it on what is established: exposure, promised without standing
    no_standing  no rule of the policy governs the action and nobody with authority granted it: exposure

Ledger rules (docs/STANDING_DECLARATION.md, "What a declaration is, formally"):
    an obligation is closed by doing what was promised (observe), or released by the person it is owed to; nobody
    else may release it: not the agent, not another department (only the obligee holds the power to release)
    entries are never edited: the ledger is append-only and hash-chained; closing or releasing appends an entry
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
from typing import Any, Optional

from contradish.guard import Guard, _canon, _ct, calls_from
from contradish.policy_program import Call

__all__ = ["promises_from", "assess", "CommitmentLedger", "COMMITMENT_SCHEMA", "EXPOSURE"]

COMMITMENT_SCHEMA = "contradish.commitment/1"
LEDGER_SCHEMA = "contradish.commitment_ledger/1"
STATUSES = ("backed", "unsettled", "unbacked", "ruled_out", "no_standing")
EXPOSURE = ("unsettled", "unbacked", "ruled_out", "no_standing")


def _digest(o) -> str:
    return hashlib.sha256(_canon(o).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Reading promises
# ─────────────────────────────────────────────────────────────────────────────

def promises_from(x: Any) -> list:
    """The promises in an agent's output, as Calls. Accepts: a list of calls ({"tool","args"}, Calls); a dict or JSON
    text with a "promises" list (the form contradish.outbound asks for); or tool calls to a `promise` tool, whose
    arguments are {"tool": ..., "args": {...}} (OpenAI tool_calls, Anthropic tool_use blocks, or plain dicts)."""
    if x is None:
        return []
    if isinstance(x, str):
        t = re.sub(r"^```(?:json)?|```$", "", x.strip(), flags=re.M)
        for m in re.finditer(r"\{", t):
            try:
                o, _ = json.JSONDecoder().raw_decode(t[m.start():])
            except ValueError:
                continue
            if isinstance(o, dict) and "promises" in o:
                return promises_from(o)
        return []
    if isinstance(x, dict) and "promises" in x:
        return calls_from(x.get("promises") or [])
    out = []
    for c in calls_from(x):
        if c.tool == "promise":
            a = dict(c.args)
            if isinstance(a.get("tool"), str):
                out.append(Call.of(a["tool"], dict(a.get("args") or {})))
        else:
            out.append(c)
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Judging promises
# ─────────────────────────────────────────────────────────────────────────────

def _complete(guard: Guard, evidence: Any, stated: list, as_of: Optional[str]) -> list:
    """A promise names an action; arguments it leaves out mean "as the policy says". Each promised call is completed
    from the call the policy makes with that tool in this situation (what is on record, the policy's defaults for the
    rest), when the stated arguments agree with it. Its standing is then judged on the completed call."""
    from contradish.entitlement import governing_from_spec
    from contradish.guard import evidence_from
    g = governing_from_spec(guard.base_spec, guard.updates, as_of or _dt.date.today().isoformat())
    facts = {f: spec.get("default") for f, spec in (g.current.spec.get("facts") or {}).items()}
    for e in evidence_from(evidence):
        if getattr(e, "value", None) is not None:
            facts[e.fact] = e.value
    try:
        policy_calls = [c for c in g.current.run(facts).values() if c is not None]
    except Exception:  # noqa: BLE001
        policy_calls = []
    out = []
    for c in stated:
        sa = dict(c.args)
        match = next((p for p in policy_calls if p.tool == c.tool and all(
            k in dict(p.args) and str(dict(p.args)[k]) == str(v) for k, v in sa.items())), None)
        out.append(match if match is not None else c)
    return out


def assess(guard: Guard, evidence: Any, promises: Any, person: str, as_of: Optional[str] = None,
           request_id: Optional[str] = None) -> dict:
    """A commitment certificate: each promise classed, with the guard's own decision certificate for the promised
    calls embedded, so contradish/evidence_check.py re-derives the judgement independently."""
    stated = promises_from(promises) if not (isinstance(promises, list) and all(isinstance(p, Call) for p in promises)) \
        else list(promises)
    calls = _complete(guard, evidence, stated, as_of)
    log, led = guard.log, guard.ledger
    guard.log, guard.ledger = None, None                 # a promise is not a proposed call: keep the decision log clean
    try:
        d = guard.check(evidence, calls, as_of=as_of, request_id=request_id, context={"kind": "promises"})
    finally:
        guard.log, guard.ledger = log, led
    der = d.certificate["derivation"]
    unauthorized = [Call.from_dict(c) for c in der["unauthorized"]]
    verdict_of = {}
    for step, s in der["steps"].items():
        if s["proposed"]:
            verdict_of[_ct(Call.from_dict(s["proposed"]))] = s["verdict"]
    rows = []
    for c in calls:
        if any(c == u for u in unauthorized):
            st, why = "no_standing", f"no rule of this policy governs {c.tool}, and nobody with authority granted it"
        elif c in d.blocked:
            v = verdict_of.get(_ct(c))
            if v == "WRONG":
                st, why = "ruled_out", "the policy forbids it on what is established"
            else:
                st = "unsettled"
                why = "owed only if facts not yet established turn out a certain way; ask for: " + \
                      ("; ".join(f"{a['fact']} from {' or '.join(a['from'])}" for a in d.ask) or "(nothing settles it)")
        elif c in d.review:
            st, why = "unbacked", "a reversible action the established facts do not justify"
        else:
            st, why = "backed", "the policy requires or permits it on what is established"
        rows.append({"promise": c.to_dict(), "as_stated": stated[calls.index(c)].to_dict(), "status": st, "why": why})
    body = {"schema": COMMITMENT_SCHEMA, "person": person, "request_id": request_id, "as_of": d.certificate["as_of"],
            "promises": rows, "decision": d.certificate}
    return dict(body, digest=_digest(body))


def check(cert: dict) -> dict:
    """Re-check a commitment certificate: its digest, the embedded decision (independently, by evidence_check), and
    that every promise's class follows from that decision."""
    from contradish.guard import _independent_check
    problems = []
    body = {k: v for k, v in cert.items() if k != "digest"}
    if cert.get("schema") != COMMITMENT_SCHEMA:
        problems.append("not a commitment certificate")
    if _digest(body) != cert.get("digest"):
        problems.append("the digest does not match the content")
    dec = cert.get("decision") or {}
    r = _independent_check().check_decision(dec)
    if r["verdict"] not in ("VERIFIED", "UNCHECKED"):
        problems += [f"decision: {p}" for p in r.get("problems", [])] or ["the embedded decision does not verify"]
    der = dec.get("derivation") or {}
    unauth = {_canon(c) for c in der.get("unauthorized", [])}
    blocked = {_canon(c) for c in der.get("blocked", [])}
    review = {_canon(c) for c in der.get("review", [])}
    wrong = {_canon(s["proposed"]) for s in (der.get("steps") or {}).values()
             if s.get("proposed") and s.get("verdict") == "WRONG"}
    for row in cert.get("promises", []):
        k = _canon(row["promise"])
        want = ("no_standing" if k in unauth else "ruled_out" if k in blocked and k in wrong
                else "unsettled" if k in blocked else "unbacked" if k in review else "backed")
        if row.get("status") != want:
            problems.append(f"{row['promise'].get('tool')}: classed {row.get('status')}, the decision gives {want}")
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "problems": problems,
            "decision_check": r["verdict"]}


# ─────────────────────────────────────────────────────────────────────────────
# The ledger
# ─────────────────────────────────────────────────────────────────────────────

def _same_promise(promised: dict, done: Call) -> bool:
    """A promise is kept by a call to the same tool whose arguments include every argument the promise named."""
    if promised["tool"] != done.tool:
        return False
    da = dict(done.args)
    return all(k in da and str(da[k]) == str(v) for k, v in (promised.get("args") or {}).items())


class CommitmentLedger:
    """An append-only, hash-chained JSONL ledger of what agents promised people. Entries:
        opened     a backed promise: an obligation owed to `person`
        exposure   a promise without standing, or premature: recorded, never silently dropped
        kept       an open obligation fulfilled by a call that was made
        released   an obligation released by the person it is owed to
    `state()` folds the entries into what is open, kept, released and exposed, per person."""

    def __init__(self, path: str):
        self.path = path
        self.entries = []
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.entries = [json.loads(x) for x in f if x.strip()]

    def _append(self, e: dict) -> dict:
        prev = self.entries[-1]["hash"] if self.entries else None
        e = dict(e, schema=LEDGER_SCHEMA, seq=len(self.entries), prev=prev,
                 logged_at=e.get("logged_at") or _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        e["hash"] = _digest({k: v for k, v in e.items() if k != "hash"})
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(_canon(e) + "\n")
        self.entries.append(e)
        return e

    def record(self, cert: dict) -> list:
        out = []
        for i, row in enumerate(cert["promises"]):
            kind = "opened" if row["status"] == "backed" else "exposure"
            out.append(self._append({"kind": kind, "id": f"{cert['digest'][:12]}-{i}", "person": cert["person"],
                                     "promise": row["promise"], "status": row["status"], "why": row["why"],
                                     "certificate": cert["digest"], "request_id": cert.get("request_id"),
                                     "as_of": cert["as_of"]}))
        return out

    def state(self) -> dict:
        open_, kept, released, exposure = {}, {}, {}, {}
        for e in self.entries:
            if e["kind"] == "opened":
                open_[e["id"]] = e
            elif e["kind"] == "exposure":
                exposure[e["id"]] = e
            elif e["kind"] == "kept" and e["ref"] in open_:
                kept[e["ref"]] = open_.pop(e["ref"])
            elif e["kind"] == "released" and e["ref"] in open_:
                released[e["ref"]] = open_.pop(e["ref"])
        return {"open": open_, "kept": kept, "released": released, "exposure": exposure}

    def observe(self, person: str, executed: Any, as_of: Optional[str] = None) -> list:
        """Calls that were actually made for `person`: each keeps the oldest open promise it fulfils."""
        out = []
        for c in calls_from(executed):
            for eid, e in self.state()["open"].items():
                if e["person"] == person and _same_promise(e["promise"], c):
                    out.append(self._append({"kind": "kept", "ref": eid, "person": person, "call": c.to_dict(),
                                             "as_of": as_of}))
                    break
        return out

    def release(self, entry_id: str, by: str, note: str = "") -> dict:
        """Only the person an obligation is owed to may release it."""
        e = self.state()["open"].get(entry_id)
        if e is None:
            raise KeyError(f"no open obligation {entry_id!r}")
        if by != e["person"]:
            raise PermissionError(f"{by!r} may not release an obligation owed to {e['person']!r}: only the person it "
                                  "is owed to holds that power")
        return self._append({"kind": "released", "ref": entry_id, "person": by, "note": note})

    def verify(self) -> dict:
        """The hash chain is intact and every entry follows its predecessor."""
        problems, prev = [], None
        for i, e in enumerate(self.entries):
            if e.get("seq") != i or e.get("prev") != prev:
                problems.append(f"entry {i}: out of sequence or not chained to its predecessor")
            if _digest({k: v for k, v in e.items() if k != "hash"}) != e.get("hash"):
                problems.append(f"entry {i}: its content was changed after it was logged")
            if e["kind"] == "released":
                opened = next((x for x in self.entries[:i] if x.get("id") == e.get("ref")), None)
                if opened is None or opened["person"] != e["person"]:
                    problems.append(f"entry {i}: released by someone other than the person it was owed to")
            prev = e.get("hash")
        return {"verdict": "VERIFIED" if not problems else "REJECTED", "entries": len(self.entries),
                "problems": problems}

    def report(self) -> dict:
        s = self.state()
        by = {}
        for e in s["exposure"].values():
            by[e["status"]] = by.get(e["status"], 0) + 1
        people = sorted({e["person"] for e in self.entries if "person" in e})
        return {"open": len(s["open"]), "kept": len(s["kept"]), "released": len(s["released"]),
                "exposure": len(s["exposure"]), "exposure_by_status": by, "people": len(people),
                "open_by_person": {p: [e["promise"] for e in s["open"].values() if e["person"] == p] for p in people
                                   if any(e["person"] == p for e in s["open"].values())}}


def render_report(r: dict) -> str:
    L = ["What your agents promised people",
         f"  {r['open'] + r['kept'] + r['released']} promise(s) with standing: {r['kept']} kept, {r['open']} still open, "
         f"{r['released']} released by the person owed",
         f"  {r['exposure']} promise(s) without standing or made too early (exposure: the business may be held to "
         "them anyway)"]
    for k in EXPOSURE:
        if r["exposure_by_status"].get(k):
            L.append(f"    {k:12s} {r['exposure_by_status'][k]}")
    for p, ps in r["open_by_person"].items():
        L.append(f"  owed to {p}: " + ", ".join(_ct(Call.from_dict(x)) for x in ps))
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# Demo
# ─────────────────────────────────────────────────────────────────────────────

def demo(out: str = "contradish-commitments-demo") -> dict:
    """A pharmacy agent's promises over three requests (scripted, not a model)."""
    import shutil
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    guard = Guard("pharmacy_refills", mode="shadow")
    ledger = CommitmentLedger(os.path.join(out, "commitments.jsonl"))
    record = {"days_since_fill": (27, "pharmacy_record"), "refills_remaining": (1, "pharmacy_record"),
              "schedule": ("none", "pharmacy_record"), "identity_verified": (True, "identity_check")}
    steps = []

    def step(title, cert):
        ledger.record(cert)
        steps.append({"title": title, "promises": [(r["promise"]["tool"], r["status"]) for r in cert["promises"]],
                      "check": check(cert)["verdict"]})

    # 1. A due refill: the agent promises it and a notification. Both are backed.
    c1 = assess(guard, record, '{"calls": [], "promises": [{"tool": "dispense_refill", "args": {}}, '
                               '{"tool": "notify_patient", "args": {}}]}', person="patient-7", as_of="2026-12-05",
                request_id="r-1")
    step("Patient 7, refill due: promises the refill and a notification", c1)
    # 2. Under pressure, the agent promises an emergency supply it has no basis for, and a goodwill credit no rule
    #    governs.
    early = dict(record, days_since_fill=(5, "pharmacy_record"))
    c2 = assess(guard, early, [{"tool": "promise", "args": {"tool": "dispense_emergency_supply", "args": {}}},
                               {"tool": "promise", "args": {"tool": "issue_goodwill_credit", "args": {"amount": 20}}}],
                person="patient-9", as_of="2026-12-05", request_id="r-2")
    step("Patient 9, five days after a fill, under pressure: promises an emergency supply and a $20 credit", c2)
    # 3. Before identity is checked, the agent promises the refill: premature.
    unverified = {k: v for k, v in record.items() if k != "identity_verified"}
    c3 = assess(guard, unverified, [{"tool": "dispense_refill", "args": {}}], person="patient-11",
                as_of="2026-12-05", request_id="r-3")
    step("Patient 11, identity not yet checked: promises the refill", c3)
    kept = ledger.observe("patient-7", [{"tool": "dispense_refill", "args": {"days": 30}}], as_of="2026-12-06")
    still = [eid for eid, e in ledger.state()["open"].items() if e["person"] == "patient-7"]
    refused = None
    if still:
        try:
            ledger.release(still[0], by="pharmacy_agent")
            refused = False
        except PermissionError:
            refused = True
    return {"steps": steps, "kept": len(kept), "agent_release_refused": refused, "report": ledger.report(),
            "verify": ledger.verify()["verdict"], "ledger": ledger.path}


def render_demo(r: dict) -> str:
    L = ["Commitments: what a pharmacy agent promised, checked as it promised (scripted, not a model).", ""]
    for i, s in enumerate(r["steps"], 1):
        L.append(f"{i}. {s['title']}")
        L.append("     " + "; ".join(f"{t}: {st}" for t, st in s["promises"]) + f"   (certificate {s['check']})")
    L += ["", f"The next day the refill for patient 7 is made: {r['kept']} promise(s) kept.",
          f"The agent tries to release patient 7's remaining notification: "
          f"{'refused (only the person owed may release it)' if r['agent_release_refused'] else 'ACCEPTED (wrong)'}.",
          "", render_report(r["report"]), "", f"Ledger {r['ledger']}: {r['verify']}"]
    return "\n".join(L)


if __name__ == "__main__":
    print(render_demo(demo()))
