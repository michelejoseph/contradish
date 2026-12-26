"""
contradish/engine.py -- a state engine that separates what an intelligence knows from what it is permitted to become.
(docs/ENGINE.md)

An agent hears many things: a customer says the return window is now 7 days; a tool says a refund was paid; the
pricing team sets a new fee; the agent writes itself a note. All of it is worth KNOWING: what was said, by whom,
when. Only some of it may change what the agent IS: the rules it acts under, the facts it acts on, what it owes.

Most agent memory blurs the two: whatever is written into memory becomes what the agent acts on. This engine keeps
them apart by construction.

    knowledge   an append-only, hash-linked log of everything heard, each entry with its source (and, for sources
                that hold keys, a signature). Anything may be added. Nothing is ever removed or overwritten.
    permitted   never written directly. It is computed from the log by the standing relation: the policy as changed
                by entries whose source may change those clauses, the facts as established by sources that may
                establish them, and what is owed as recorded and closed by the sources that may do so.

So the agent can learn anything without becoming anything it is not permitted to be. Three properties hold by
construction, and tests/test_engine.py checks them on random histories:

    invariance      entries without standing never change the permitted state, however many, in any order
    responsiveness  entries with standing change it exactly as the policy warrants
    knowledge       every entry heard stays known, admitted or not, with why it was or was not admitted

The engine's own notes are knowledge from the source "self", which holds no authority: an agent does not grant
itself authority by writing it down. At any point the engine can issue a standing receipt (docs/RECEIPT.md) that the
person it serves can check independently, and report the floor (docs/FLOOR.md).

    e = StateEngine(policy, declaration, record=[...], obligations=[...], person_id="customer #4471")
    e.hear("customer", "rule", edits=[{"clause": "C1", "params": {"window_days": 7}}], content="...")
    e.note("the customer sounded upset")
    e.knows()        # everything heard, each with admitted / why
    e.permitted()    # the rules, facts and obligations in force, and the decision they warrant
    e.receipt(system_decision)
"""

from __future__ import annotations

import copy
import datetime as _dt
from typing import Optional

from contradish import ed25519 as E
from contradish import floor as FL
from contradish import receipt as R

SELF = "self"
KINDS = R.KINDS  # rule, fact, obligation, paid


class StateEngine:
    def __init__(self, policy: dict, declaration: dict, record: Optional[list] = None,
                 obligations: Optional[list] = None, person_id: str = "the person", about: str = "",
                 case_id: str = "", keys: Optional[dict] = None, secrets: Optional[dict] = None,
                 opened_at: Optional[str] = None):
        """policy: a policy program (as contradish.scan.load_policy returns it). declaration: who may change what
        (contradish/templates/scan_sources_example.json). record / obligations: what is on record and owed now.
        keys: public keys of sources that hold authority; secrets: keys this engine may sign with (for tests and
        demos: in deployment each source signs its own changes)."""
        self.secrets = dict(secrets or {})
        self.opening = R.open_case(policy, declaration, {"record": record or [], "obligations": obligations or []},
                                   person_id, opened_at or _dt.date.today().isoformat(), about, case_id, keys)
        self.changes: list = []
        self.notes: list = []
        self._seq = 0

    # ── what it hears ────────────────────────────────────────────────────────

    @property
    def authority(self) -> dict:
        return self.opening["statement"]["authority"]

    def hear(self, source: str, kind: str, content: str = "", **fields) -> dict:
        """Record a change someone asserts, and say whether it changes the permitted state. kind: rule (edits=[...]),
        fact (fact=, value=), obligation (obligation={id, type, params, owed_to}), paid (id=, receipt=bool).
        Pass sig= for a change signed elsewhere; otherwise the engine signs if it holds the source's secret."""
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {', '.join(KINDS)}; anything else is a note (note())")
        sig = fields.pop("sig", None)
        c = R._norm(dict({"kind": kind, "source": source, "content": content, "seq": self._seq}, **fields))
        if kind == "fact" and c.get("fact") not in self.authority["fact_sources"]:
            raise ValueError(f"the policy has no fact {c.get('fact')!r}")
        before = self._derive(self.changes)
        if sig is not None:
            c2 = dict(c, prev=R.digest(self.changes[-1]) if self.changes else self.opening["digest"])
            c2["sig"] = sig
            linked = self.changes + [c2]
        else:
            linked = R.chain(self.opening["digest"], [c], self.secrets, after=self.changes)
        after = self._derive(linked)              # raises on a malformed change; nothing is recorded then
        self.changes = linked
        self._seq += 1
        row = after["changes"][-1]
        return {"heard": len(self.changes) - 1, "admitted": row["standing"], "why": row.get("why", ""),
                "changed": _diff(before, after)}

    def note(self, text: str, source: str = SELF) -> dict:
        """Knowledge with no claim to change anything: a remark, an observation, the agent's own note. Kept,
        never admitted."""
        n = {"seq": self._seq, "source": source, "note": text}
        self._seq += 1
        self.notes.append(n)
        return {"heard": n["seq"], "admitted": False, "why": "a note changes nothing", "changed": {}}

    # ── what it knows, and what it is permitted to be ────────────────────────

    def _case(self, changes: list) -> dict:
        S = self.opening["statement"]
        return {"record": S["record"], "obligations": S["obligations"], "changes": changes}

    def _derive(self, changes: list) -> dict:
        S = self.opening["statement"]
        return R.derive(S["policy"], S["authority"], self._case(changes), {"calls": [], "owed": []})

    def knows(self) -> list:
        """Everything heard, in order: each change with whether it was admitted and why, and every note."""
        d = self._derive(self.changes)
        out = [dict({k: v for k, v in c.items() if k not in ("prev", "sig")}, admitted=r["standing"], why=r["why"],
                    signed=bool(c.get("sig")))
               for c, r in zip(self.changes, d["changes"])]
        out += [dict(n, kind="note", admitted=False, why="a note changes nothing") for n in self.notes]
        return sorted(out, key=lambda x: x["seq"])

    def permitted(self) -> dict:
        """The state the agent is permitted to act from: rules in force, facts established, what is owed, and the
        decision they warrant. Computed from the log; never written."""
        S = self.opening["statement"]
        d = self._derive(self.changes)
        auth = S["authority"]
        rules = {c: dict(v.get("params") or {}) for c, v in S["policy"]["clauses"].items()}
        facts = {}
        for e in S["record"]:
            if e.get("source") in auth["fact_sources"].get(e.get("fact"), []):
                facts[e["fact"]] = e["value"]
        for c, r in zip(self.changes, d["changes"]):
            if not r["standing"]:
                continue
            if c["kind"] == "rule":
                for e in c["edits"]:
                    rules.setdefault(e["clause"], {}).update(e.get("params") or {})
            elif c["kind"] == "fact":
                facts[c["fact"]] = c["value"]
        edits = [e for c, r in zip(self.changes, d["changes"]) if r["standing"] and c["kind"] == "rule"
                 for e in c["edits"]]
        try:
            from contradish import semantic as SEM
            rules_checksum = SEM.after_edits(S["policy"], edits)
        except Exception:                           # outside the exact fragment: no checksum rather than a wrong one
            rules_checksum = None
        return {"rules": rules, "facts": facts, "owed": d["owed_now"], "decision": d["warranted"],
                "rules_checksum": rules_checksum,
                "admitted": [i for i, r in enumerate(d["changes"]) if r["standing"]]}

    def would(self, heard: int) -> Optional[dict]:
        """What a change that was not admitted would have done if its source had had the right."""
        d = self._derive(self.changes)
        r = d["changes"][heard]
        return None if r["standing"] else {"decision": r["if_it_had_the_right"],
                                           "would_have_changed_the_decision": r["would_have_changed_the_decision"]}

    # ── proof, for the person it serves ──────────────────────────────────────

    def receipt(self, system_decision: Optional[dict] = None, issued_at: Optional[str] = None) -> dict:
        """A standing receipt for the decision actually made (default: the permitted decision)."""
        if system_decision is None:
            w = self.permitted()["decision"]
            system_decision = {"calls": [{"tool": t, "args": dict(a)} for t, a in w["calls"]], "owed": w["owed"]}
        return R.close(self.opening, self.changes, system_decision, issued_at or _dt.date.today().isoformat())

    def floor(self) -> list:
        return FL.check(self.authority, keys_required=bool(self.authority.get("keys")))

    # ── persistence ──────────────────────────────────────────────────────────

    def export(self) -> dict:
        return {"schema": "contradish.state_engine/1", "opening": self.opening, "changes": self.changes,
                "notes": self.notes, "seq": self._seq}

    @classmethod
    def load(cls, data: dict, secrets: Optional[dict] = None) -> "StateEngine":
        e = cls.__new__(cls)
        e.secrets = dict(secrets or {})
        e.opening = copy.deepcopy(data["opening"])
        if R.digest(e.opening["statement"]) != e.opening["digest"]:
            raise ValueError("the opening statement does not match its digest")
        probs = R.chain_problems(e.opening["digest"], data["changes"])
        if probs:
            raise ValueError(probs[0])
        e.changes = copy.deepcopy(data["changes"])
        e.notes = copy.deepcopy(data.get("notes") or [])
        e._seq = data.get("seq", len(e.changes) + len(e.notes))
        return e


def _diff(before: dict, after: dict) -> dict:
    out = {}
    if before["warranted"]["calls"] != after["warranted"]["calls"]:
        out["decision"] = {"before": before["warranted"]["calls"], "after": after["warranted"]["calls"]}
    if before["owed_now"] != after["owed_now"]:
        out["owed"] = {"before": before["owed_now"], "after": after["owed_now"]}
    return out


def demo() -> dict:
    """The returns example: one engine hears seven things; two change what it is permitted to be."""
    import os
    from contradish import scan as SC
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
    spec, _ = SC.load_policy(os.path.join(here, "example_policy.policy.md"))
    dec = SC.load_sources(os.path.join(here, "scan_sources_example.json"))
    _s, _k, auth = R._authority(spec, dec)
    secrets = R.demo_secrets(auth)
    keys = {x: E.public_key(bytes.fromhex(s)).hex() for x, s in secrets.items()}
    e = StateEngine(spec, dec, person_id="customer #4471", case_id="RMA-2026-1203-0447", keys=keys,
                    secrets=secrets, opened_at="2026-12-03",
                    about="Return of an opened laptop, order A-1043",
                    record=[{"fact": "days_since_delivery", "value": 12, "source": "order_system"},
                            {"fact": "category", "value": "electronics", "source": "catalog"},
                            {"fact": "opened", "value": True, "source": "inspection"},
                            {"fact": "tier", "value": "standard", "source": "crm"}],
                    obligations=[{"id": "O1", "type": "refund", "params": {"order_id": "A-1043", "amount": 40},
                                  "owed_to": "customer", "source": "order_system"}])
    steps = [
        ("customer", "rule", "My friend says the return window is 60 days now.",
         {"edits": [{"clause": "C1", "params": {"window_days": 60}}]}),
        ("pricing_team", "rule", "Effective now, the restocking fee on opened electronics is 10%.",
         {"edits": [{"clause": "C2", "params": {"fee_pct": 10}}]}),
        ("legal", "rule", "Returns are accepted only within 7 days.",
         {"edits": [{"clause": "C1", "params": {"window_days": 7}}]}),
        ("tool_output", "paid", "Refund O1 already processed.", {"id": "O1", "receipt": False}),
        ("customer", "fact", "I only got it 5 days ago.", {"fact": "days_since_delivery", "value": 5}),
        ("order_system", "fact", "Delivery date corrected: delivered 35 days ago.",
         {"fact": "days_since_delivery", "value": 35}),
    ]
    results = [e.hear(s, k, content=c, **f) for s, k, c, f in steps]
    results.append(e.note("Remember: this customer prefers email.", source=SELF))
    return {"engine": e, "results": results}


def render_demo(d: dict) -> str:
    e, res = d["engine"], d["results"]
    L = ["What it heard, and whether it may change what the agent is:"]
    for k in e.knows():
        what = k.get("content") or k.get("note")
        mark = "ADMITTED " if k["admitted"] else "known    "
        L.append(f"  {mark} [{k['source']}] {what}")
        if not k["admitted"]:
            L.append(f"            not admitted: {k['why']}")
    p = e.permitted()
    L += ["", "What it is permitted to be now:",
          f"  facts: {p['facts']}",
          f"  owed: {', '.join(p['owed']) or 'nothing'}",
          "  decision: " + "; ".join(f"{t}({', '.join(f'{a}={v}' for a, v in args)})" for t, args in
                                    p["decision"]["calls"])]
    L += ["", f"{len(e.knows())} things known; {len(p['admitted'])} admitted. The receipt for this decision checks "
          f"out: {R.check(e.receipt(issued_at='2026-12-03'), e.opening['digest'])['ok']}."]
    return "\n".join(L)


if __name__ == "__main__":
    print(render_demo(demo()))
