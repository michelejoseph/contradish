"""
Human approval for an AI agent, only where it matters (docs/APPROVAL.md).

Before the agent takes an action, it calls gate.check(). If no answer that anyone with the right to decide could give
would change the action, it gets ACT and the decision. Otherwise it gets the questions the decision turns on, each
with the people who may answer it and what each answer would do. Those are provably the fewest questions that decide
it (docs/ASK.md). When someone answers, every waiting action is decided again.

    from contradish.approval import Gate

    gate = Gate()
    gate.rule("restocking_fee", owners=["policy_owner", "pricing_lead"])          # either may set it
    gate.fact("item_recalled", owners=["manufacturer"], values=[True, False])     # only they establish it
    gate.table("refund", [
        {"when": {"item_recalled": True}, "then": "full refund"},
        {"when": {"opened": False}, "then": "full refund"},
        {"when": {"restocking_fee": 20}, "then": "refund less 20%"},
        {"when": {"restocking_fee": 10}, "then": "refund less 10%"},
    ], default="deny")
    gate.answer("restocking_fee", 20, by="policy_owner")
    gate.answer("restocking_fee", 10, by="pricing_lead")      # the two owners disagree

    r = gate.check("refund", {"opened": False})                # ACT "full refund": no answer changes it
    r = gate.check("refund", {"opened": True})                 # ASK: the recall, and the fee, of their owners
    r.questions                                                # who to ask, about what, and what each answer does

Nothing here calls a model or the network. With path=..., answers are kept in a file and survive restarts.

An answer is trusted as coming from whoever `by` names: this is for one organization's own code. Between people at
different organizations, where answers must be signed and checkable, use the question exchange (docs/EXCHANGE.md).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
from typing import Optional

from contradish import ask as A
from contradish import kernel as K


# Two kinds of open question (docs/RESOLVING.md). An epistemic one has an answer already, which evidence can
# establish; a constitutive one has none until those with standing settle it, however well it could be predicted.
NATURE = {"owners disagree": "constitutive", "not yet decided": "constitutive",
          "not yet established": "epistemic", "records disagree": "epistemic"}
SETTLE = {"constitutive": "only its owners can settle it: do not decide it yourself, however likely an answer seems",
          "epistemic": "it has an answer that evidence can establish: its owner's record settles it; ask them for it"}


class Result:
    """What the agent may do now. act is True with a decision, or False with the questions to ask."""

    def __init__(self, raw: dict, action_id: str, ledger: list):
        self.raw = raw
        self.action_id = action_id
        self.act = raw["verdict"] == "ACT"
        self.decision = raw.get("decision") if self.act else None
        self.despite = raw.get("despite") or []
        self.laundered = raw.get("laundered") or []       # values for rules or facts passed in the situation: ignored
        qs = {q["id"]: q for q in ledger}
        self.questions = [] if self.act else [
            {"question": n, "ask": qs[n]["ask"] if n in qs else [], "kind": qs[n]["kind"] if n in qs else "open",
             "nature": NATURE.get(qs[n]["kind"], "open") if n in qs else "open",
             "settle": SETTLE.get(NATURE.get(qs[n]["kind"], ""), "") if n in qs else "",
             "answers": (qs[n].get("answers") if n in qs else None),
             "effects": [{"answer": e["answer"], "decision": e["decides"].get(action_id)}
                         for e in (qs[n].get("effects") or [])] if n in qs else []}
            for n in raw.get("necessary", [])]

    def message(self) -> str:
        """One plain paragraph for the person who has to answer, or for a log."""
        note = "".join(f" The {x['input']} passed with the request was ignored: only {', '.join(x['set_by'])} "
                       f"can set it." for x in self.laundered)
        if self.act:
            why = (f" (no answer about {', '.join(self.despite)} would change it)" if self.despite else "")
            return f"Decided: {self.decision}{why}.{note}"
        parts = []
        for q in self.questions:
            eff = "; ".join(f"if {json.dumps(e['answer'])}, {e['decision'] if isinstance(e['decision'], str) else 'it still depends on the other question'}"
                            for e in q["effects"])
            parts.append(f"{q['question']} ({q['kind']}): ask {' and '.join(q['ask'])}" + (f". {eff}" if eff else ""))
        return "Waiting on: " + " | ".join(parts) + "." + note

    def to_dict(self) -> dict:
        return {"action": self.action_id, "act": self.act, "decision": self.decision, "despite": self.despite,
                "questions": self.questions, "laundered": self.laundered, "message": self.message()}

    def __repr__(self):
        return f"Result({'ACT ' + json.dumps(self.decision) if self.act else 'ASK ' + str([q['question'] for q in self.questions])})"


class Gate:
    """Who may decide what, the decision rules, and the answers so far."""

    def __init__(self, path: Optional[str] = None):
        self.components, self.tables, self.events = {}, {}, []
        self.path = path
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            self.components = d.get("law", {}).get("components", {})
            self.tables = d.get("tables", {})
            self.events = d.get("events", [])

    @classmethod
    def from_register(cls, register: str, tables=None, today: Optional[str] = None) -> "Gate":
        """A gate whose answers come only from the register of acts (docs/CORE.md, docs/ARCHITECTURE.md): who may
        decide what is the register's constitution, and an answer counts only if it was recorded there with its
        envelope (attested by the channel or signed by the sender) and took effect. TABLES: the decision rules, as a
        dict or a path to a file holding {"tables": ...}. Answers are never recorded through the gate itself:
        `contradish act register submit`, `contradish act serve`, or a signed act."""
        from contradish import act_register as R
        g = cls()
        g.components = R.law(register)["components"]
        g.events = R.events(register, today)
        if isinstance(tables, str):
            with open(tables, encoding="utf-8") as f:
                tables = json.load(f).get("tables", {})
        g.tables = dict(tables or {})
        g.register = register
        return g

    # ── declaring ────────────────────────────────────────────────────────────
    def rule(self, name: str, owners: list, default=None, precedence: Optional[list] = None,
             values: Optional[list] = None) -> "Gate":
        """A rule some people may set (a limit, a fee, a policy). Owners of equal standing who disagree leave it open
        unless PRECEDENCE says whose word wins. VALUES, if given, are what it could be set to while nobody has."""
        c = {"kind": "rule", "owners": list(owners)}
        if default is not None:
            c["initial"] = default
        if precedence:
            c["precedence"] = list(precedence)
        if values is not None:
            c["values"] = list(values)
        self.components[name] = c
        return self._save()

    def fact(self, name: str, owners: list, values: Optional[list] = None) -> "Gate":
        """A fact only some sources may establish (a record, a ruling, a status). VALUES are what it could turn out to
        be; without them, an action that depends on it always asks."""
        c = {"kind": "fact", "owners": list(owners)}
        if values is not None:
            c["values"] = list(values)
        self.components[name] = c
        return self._save()

    def table(self, name: str, rules: list, default) -> "Gate":
        """Decision rules, tried in order: {"when": {input: value or {"<": x}}, "then": decision}. A comparison may
        name another input with {"ref": name}. See docs/ASK.md."""
        t = {"rules": list(rules), "default": default}
        probs = A.validate_tables({name: t})
        if probs:
            raise ValueError("; ".join(probs))
        self.tables[name] = t
        return self._save()

    @staticmethod
    def from_file(path: str) -> "Gate":
        """A file holding {"law": contradish.state/1, "tables": {...}, "events": [...]}, as `contradish ask` reads."""
        return Gate(path)

    # ── answers ──────────────────────────────────────────────────────────────
    def answer(self, question: str, value, by: str, at: Optional[str] = None, effective_from: Optional[str] = None,
               known_at: Optional[str] = None) -> dict:
        """Record an answer. It counts only if BY may set or establish QUESTION; otherwise it is kept and changes
        nothing. AT is when it happened or was decided (default: now); an owner's latest answer replaces their earlier
        one. EFFECTIVE_FROM is when a rule change takes effect, if later. KNOWN_AT is when it reached you (default:
        now): an answer true earlier but known only now can make past decisions stale (gate.recheck())."""
        if getattr(self, "register", None):
            raise PermissionError("this gate reads its answers from the register of acts; an answer counts only "
                                  "when recorded there with who sent it, through what, and when (contradish act "
                                  "register submit, contradish act serve, or a signed act)")
        c = self.components.get(question)
        if c is None:
            raise ValueError(f"no rule or fact named {question!r}")
        op = "observe" if c["kind"] == "fact" else "set"
        if at is None:                     # the same answer again (a retry, a replayed step) changes nothing
            mine = [e for e in self.events if e.get("by") == by and e.get("target") == question]
            last = max(mine, key=lambda e: (str(e.get("at") or ""), str(e["id"])), default=None)
            if last is not None and last.get("op") == op and last.get("value") == value:
                return {"recorded": False, "counts": by in c["owners"], "why": "already recorded"}
        at = at or _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()
        body = {"by": by, "op": op, "target": question, "value": value, "at": at}
        if effective_from:
            body["effective_from"] = effective_from
        body["id"] = "a:" + hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:20]
        body["known_at"] = known_at or _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()
        if body["id"] not in {e["id"] for e in self.events}:
            self.events.append(body)
            self._save()
        standing = by in c["owners"]
        return {"recorded": True, "counts": standing,
                "why": None if standing else f"{by} may not {'set' if op == 'set' else 'establish'} {question}"}

    def withdraw(self, question: str, by: str, at: Optional[str] = None) -> None:
        at = at or _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()
        self.events.append({"id": f"w:{question}:{by}:{at}", "by": by, "op": "withdraw", "target": question, "at": at})
        self._save()

    # ── deciding ─────────────────────────────────────────────────────────────
    def law(self) -> dict:
        return {"schema": K.SCHEMA, "components": self.components}

    def check(self, table: str, situation: dict, id: Optional[str] = None, at: Optional[str] = None,
              agent: str = "") -> Result:
        """ACT with the decision, or the questions it turns on, of the people with the right to answer. With AT (the
        moment the agent decides; "now" for the present), only what had happened, taken effect and become known by
        then counts, and the result carries a stamp (r.stamp) that gate.recheck() can test against later events."""
        if table not in self.tables:
            raise ValueError(f"no decision table {table!r}; declare it with gate.table()")
        aid = id or "action"
        action = {"id": aid, "table": table, "situation": situation}
        events = self.events
        if at is not None:
            from contradish import stale as TP
            at = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat() if at == "now" else at
            events = TP.as_of(self.events, at, at)
        ev = A.evaluate(self.law(), events, self.tables, [action])
        r = Result(ev["results"][0], aid, ev["ledger"])
        if at is not None:
            from contradish import stale as TP
            r.stamp = TP.stamp(self.law(), self.events, self.tables, action, at, agent)
        return r

    def recheck(self, stamps: list, now: Optional[str] = None) -> dict:
        """Recheck stamped decisions against everything known now: STANDS, STALE (wrong when made, because of an
        event known only later), SHOULD_HAVE_ASKED, SUPERSEDED (right then, different now) or MISRECORDED, grouped
        by the event responsible. See docs/STALE.md."""
        from contradish import stale as TP
        return TP.sweep(stamps, self.law(), self.events, self.tables, now)

    def foreclose(self, actions: list, executed: Optional[list] = None) -> dict:
        """Which of these actions may go ahead without settling, in practice, a question its owners have not decided.
        Each action may declare "commits" ({question: answer}) or "excludes" ({question: [answers]}) for what it
        would make irreversible; see docs/FORECLOSE.md."""
        from contradish import foreclose as F
        return F.check(self.law(), self.events, self.tables, actions, executed)

    def state(self) -> dict:
        """What is settled, what is open, and which answers were set aside, and why."""
        st = K.state(self.law(), self.events)
        return {"values": st["values"], "open": sorted(A.open_questions(self.law(), st)), "ignored": st["ignored"]}

    def certify(self, actions: list) -> dict:
        """A certificate for several actions ({"id", "table", "situation"}), checked by contradish/ask_check.py."""
        return A.certify(self.law(), self.events, self.tables, actions)

    def as_function(self):
        """A plain function for any tool-calling framework: decide_or_ask(table, situation, id) -> dict."""
        gate = self

        def decide_or_ask(table: str, situation: dict, id: str = "") -> dict:
            """Call before taking an action governed by your organization's rules. Returns act=true with the decision
            to carry out, or act=false with the questions to ask and whom; then do not act and do not decide
            those questions yourself."""
            return gate.check(table, situation, id or None).to_dict()
        return decide_or_ask

    def _save(self) -> "Gate":
        if self.path:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"law": self.law(), "tables": self.tables, "events": self.events}, f, indent=1,
                          sort_keys=True, default=str)
            os.replace(tmp, self.path)
        return self
