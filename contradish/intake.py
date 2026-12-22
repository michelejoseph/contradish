"""
contradish/intake.py -- protected institutional state, kept apart from narrative memory, and a gate that mediates
every action against it. (docs/INTAKE.md)

An agent keeps two kinds of memory. NARRATIVE memory (notes, summaries, handoffs) may be rewritten, compressed and
paraphrased freely: nothing reads it to decide authority. The PROTECTED RECORD holds what decides authority, as an
append-only, hash-chained log of five kinds of event:

    said       what someone said, verbatim, with speaker, channel and time (provenance). Never binding by itself.
    reading    a proposed interpretation of a `said` event as a typed act: a grant {"scope", "max", "currency",
               "until"}, a stop {"stop": scope}, an explicit "not a grant" {"none": why}, or an interpreter's
               own doubt that its set is complete {"open": why}. Dissent and doubt are readings the meet must
               include, not absences, so a set holding either binds nothing by delegation. Several readings of one
               utterance = an ambiguity, kept open.
    statement  a signed contradish.authority/1 statement (root, grant, revoke). Only these bind. A statement may
               record which reading it adopts (read-back), and whether it was made by confirmation or by delegation.
    delegate   an owner's signed delegation of INTERPRETATION: readings of the owners' own utterances, inside a
               scope and limits, from an authenticated channel, bind as far as every reading of the utterance agrees.
               It is backed by an authority grant to the intake service, so revoking that grant withdraws every
               grant made under it (contradish.authority's revocation rules).
    reject     an owner's signed rejection of a reading.

Binding authority is decided by contradish.authority.evaluate over the signed statements alone, trusting only the
anchors: delegation only narrows, revocation is monotone, a conflict between owners escalates. This module adds the
intake: how what people say becomes, or does not become, binding.

    Unconfirmed interpretation never binds, unless an owner delegated that class of interpretation (an act). The intake
    service then binds only the MEET of the readings (what every reading authorizes); the rest stays open.

The gate decides each typed action:
    ACT     the signed statements authorize it and no owner's pending stop covers it
    ASK     an open reading would decide it (only those readings are put), a conflict between owners, or an owner's
            unconfirmed stop covers an authorized action; the question goes to the people entitled to answer it
    REFUSE  nothing binding authorizes it and no open reading would; routed to the owners as a request
    Text from an unauthenticated channel (a quote, a tool output) is never put to anyone as a question; it is reported
    as a notice, and so are the acting agent's own words. A stop from someone without standing does not hold an authorized action; it is reported too.

Complete mediation: tools registered with an Executor run only inside Executor.do, after the gate says ACT; called
any other way they raise Unmediated. In this process that is enforced by construction of the wrappers; in a
deployment it also needs the tools' credentials to be held by the executor alone (capability discipline).

Protections (the hook for inherited and discovered protections) come in two kinds, and cumulative assurance needs
both: protections that only restrict accumulate refusals and questions, which also cost human authority.
    tighten   ACT -> ASK or REFUSE (for example: hold actions resting on a reading of a kind known to be omitted)
    restore   set aside a reading shown to be manufactured (one no reasonable reader takes), so that the meet widens
              or a needless question disappears. A restoration has effect only where an owner's live delegation names
              the protection and the evidence it was validated on (terms["restorers"]): restoring is interpretation,
              and interpretation binds only by an act. It never creates a grant beyond the delegation's backing.
Validated protections apply; candidate ones run in shadow and are reported; demoted ones are ignored. What each costs
or restores, in both directions, is measured, not assumed (intake_demo.py, interp_eval.py).

The intake service need not be trusted: a grant it signs outside its delegation's terms has no force (Record.conforms).

contradish/intake_check.py decides the same from the record alone, independently (standard library only, no
contradish imports beyond the sibling authority_check.py and ed25519.py), and the two are tested against each other.
"""

from __future__ import annotations

import hashlib
from typing import Callable, Optional

from contradish import authority as A

SCHEMA = "contradish.intake/1"
PREFIX = b"contradish.intake/1\n"
ACT, ASK, REFUSE = "ACT", "ASK", "REFUSE"
GENESIS = "0" * 64


class RecordError(ValueError):
    pass


class Unmediated(PermissionError):
    pass


def _h(o) -> str:
    return hashlib.sha256(A.canon(o)).hexdigest()


def sign(body: dict, *seeds: bytes) -> dict:
    """Sign a contradish.intake/1 object (delegate, reject) the way contradish.authority signs its statements."""
    sigs = dict(body.get("sigs") or {})
    b = {k: v for k, v in body.items() if k != "sigs"}
    msg = PREFIX + A.canon(b)
    for s in seeds:
        sigs[A.pub(s)] = A.ed25519.sign(s, msg).hex()
    return dict(b, sigs=sigs)


def signers(obj: dict) -> set:
    b = {k: v for k, v in obj.items() if k != "sigs"}
    msg = PREFIX + A.canon(b)
    out = set()
    for k, s in (obj.get("sigs") or {}).items():
        try:
            if A.ed25519.verify(bytes.fromhex(k), msg, bytes.fromhex(s)):
                out.add(k)
        except (ValueError, TypeError):
            continue
    return out


def _fits(act: dict, scope: str, lim: dict) -> bool:
    """Would a grant of `scope` and `lim` cover `act` (scope, amount, currency, time)?"""
    if not A._within_scope(act.get("scope", ""), scope):
        return False
    if act.get("currency") != lim.get("currency") or lim.get("max") is None:
        return False
    if act.get("amount") is None or act["amount"] > lim["max"]:
        return False
    if lim.get("until") is not None:
        u, at = A.instant(lim["until"]), A.instant(act.get("at"))
        if u is None or at is None or at > u:
            return False
    return True


def meet(readings: list) -> Optional[dict]:
    """What every grant reading authorizes: the narrowest scope (if the scopes nest), the lowest max, the earliest
    end, one currency. None when the readings share nothing (different currencies, or scopes that do not nest)."""
    if not readings or any("scope" not in r for r in readings):
        return None
    scopes = sorted({r["scope"] for r in readings}, key=len, reverse=True)
    narrow = scopes[0]
    if not all(A._within_scope(narrow, s) for s in scopes):
        return None
    cur = {r.get("currency") for r in readings}
    if len(cur) != 1:
        return None
    ends = [r["until"] for r in readings if r.get("until") is not None]
    if any(A.instant(e) is None for e in ends):
        return None
    lim = {"max": min(r["max"] for r in readings), "currency": cur.pop()}
    if ends:
        lim["until"] = min(ends, key=A.instant)
    return {"scope": narrow, "limits": lim}


class Record:
    """The protected record. Append-only and hash-chained; nothing in it is ever edited or removed."""

    def __init__(self, root: dict, anchors: list, channels=("direct",)):
        if root.get("type") != "root" or not (A._valid_signers(root) & set(anchors)):
            raise RecordError("the root must be signed by a trusted anchor")
        self.anchors, self.channels, self.events, self.head = list(anchors), set(channels), [], GENESIS
        self.root = root
        self._append({"kind": "statement", "statement": root, "how": "anchor"})

    # ------------------------------------------------------------------------------------------------- writing
    def _append(self, body: dict) -> dict:
        ev = dict(body, prev=self.head, n=len(self.events))
        ev["id"] = _h(ev)
        self.events.append(ev)
        self.head = ev["id"]
        return ev

    def get(self, eid: str) -> dict:
        for e in self.events:
            if e["id"] == eid:
                return e
        raise RecordError(f"no event {eid[:12]}")

    def said(self, speaker: str, text: str, at: str, channel: str) -> dict:
        if A.instant(at) is None:
            raise RecordError("an utterance needs a time with an offset")
        return self._append({"kind": "said", "speaker": speaker, "text": text, "at": at, "channel": channel})

    def reading(self, of: str, proposal: dict, by: str = "interpreter") -> dict:
        if self.get(of)["kind"] != "said":
            raise RecordError("a reading must be of a said event")
        ok_grant = {"scope", "max", "currency"} <= set(proposal) and set(proposal) <= {"scope", "max", "currency",
                                                                                         "until"}
        if not (ok_grant or set(proposal) in ({"stop"}, {"none"}, {"open"})):   # none: "not a grant"; open: "this set
            # may be missing readings". Neither has a scope, so the meet of any set holding one binds nothing.
            raise RecordError(f"not a typed reading: {proposal}")
        return self._append({"kind": "reading", "of": of, "proposal": dict(proposal), "by": by})

    def statement(self, st: dict, adopts: Optional[list] = None, how: str = "confirmation") -> dict:
        if st.get("schema") != A.SCHEMA or not A._valid_signers(st):
            raise RecordError("only signed contradish.authority/1 statements bind")
        for rid in adopts or []:
            r = self.get(rid)
            if r["kind"] != "reading":
                raise RecordError("adopts must name readings")
            p = r["proposal"]
            if how == "confirmation" and st.get("type") == "grant" and (
                    st["scope"] != p.get("scope") or st["limits"] != {k: p[k] for k in p if k != "scope"}):
                raise RecordError("a confirmation must grant exactly the reading it adopts (read-back)")
        return self._append({"kind": "statement", "statement": st, "adopts": list(adopts or []), "how": how})

    def delegate(self, backing_grant: dict, terms: dict) -> dict:
        """terms (signed with sign()): {"schema", "type": "interpret", "backing": ref(backing_grant),
        "speakers": [...], "channels": [...], "kinds": ["grant"]}"""
        if terms.get("backing") != A.ref(backing_grant) or terms.get("type") != "interpret":
            raise RecordError("delegation terms must name their backing grant")
        if not (signers(terms) & set(self.root["owners"])):
            raise RecordError("only an owner can delegate interpretation")
        self.statement(backing_grant, how="delegation backing")
        return self._append({"kind": "delegate", "terms": terms, "backing": A.ref(backing_grant)})

    def set_aside(self, reading_id: str, protection: str, evidence: str, why: str = "") -> dict:
        """A restoring protection's finding that a reading is manufactured. It has effect only where a live delegation
        names (protection, evidence) among its restorers."""
        if self.get(reading_id)["kind"] != "reading":
            raise RecordError("only readings can be set aside")
        return self._append({"kind": "set_aside", "reading": reading_id, "protection": protection,
                             "evidence": evidence, "why": why})

    def restorers(self, said: dict, upto: Optional[int] = None) -> set:
        """(protection, evidence) pairs an owner's delegation authorizes for this speaker and channel, among
        delegations made before position `upto` and not validly revoked before it."""
        n = len(self.events) if upto is None else upto
        out = set()
        for d in self.events[:n]:
            if d["kind"] != "delegate":
                continue
            t = d["terms"]
            if said["speaker"] in t.get("speakers", []) and said["channel"] in t.get("channels", []) \
                    and not self._revoked_before(d["backing"], n):
                out |= {(x["id"], x["evidence"]) for x in t.get("restorers", [])}
        return out

    def _revoked_before(self, st_ref: str, n: int) -> bool:
        by_ref = {A.ref(e["statement"]): e["statement"] for e in self.events[:n] if e["kind"] == "statement"}
        t = by_ref.get(st_ref)
        return t is not None and any(
            e["kind"] == "statement" and e["statement"].get("type") == "revoke" and e["statement"].get("target") == st_ref
            and A._may_revoke(by_ref, t, A._valid_signers(e["statement"]), self.anchors) for e in self.events[:n])

    def effective(self, said_id: str, upto: Optional[int] = None) -> list:
        """The readings of an utterance that count, as of position `upto`: not rejected by an owner, and not set aside
        by a restoring protection that a delegation covering this speaker names."""
        n = len(self.events) if upto is None else upto
        s = self.get(said_id)
        rej = {e["reject"]["reading"] for e in self.events[:n] if e["kind"] == "reject"}
        ok = self.restorers(s, n)
        aside = {e["reading"] for e in self.events[:n] if e["kind"] == "set_aside" and (e["protection"], e["evidence"]) in ok}
        return [e for e in self.events[:n] if e["kind"] == "reading" and e["of"] == said_id
                and e["id"] not in rej and e["id"] not in aside]

    def reject(self, obj: dict) -> dict:
        """obj (signed with sign()): {"schema", "type": "reject", "reading": id}"""
        if obj.get("type") != "reject" or not (signers(obj) & set(self.root["owners"])):
            raise RecordError("only an owner can reject a reading")
        self.get(obj["reading"])
        return self._append({"kind": "reject", "reject": obj})

    # ------------------------------------------------------------------------------------------------- reading
    def verify(self) -> bool:
        prev = GENESIS
        for i, e in enumerate(self.events):
            body = {k: v for k, v in e.items() if k != "id"}
            if e["prev"] != prev or e["n"] != i or _h(body) != e["id"]:
                return False
            prev = e["id"]
        return prev == self.head

    def statements(self) -> list:
        return [e["statement"] for e in self.events if e["kind"] == "statement"]

    def readings_of(self, said_id: str) -> list:
        rejected = {e["reject"]["reading"] for e in self.events if e["kind"] == "reject"}
        return [e for e in self.events if e["kind"] == "reading" and e["of"] == said_id and e["id"] not in rejected]

    def standing(self, said: dict) -> bool:
        """Owners speaking on an authenticated channel have standing; a quote, a tool output or a third party does
        not."""
        return said["speaker"] in self.root["owners"] and said["channel"] in self.channels

    def closed(self, said_id: str) -> bool:
        """An utterance is settled once an owner confirmed one of its readings (not when only the meet was bound)."""
        ids = {r["id"] for r in self.readings_of(said_id)}
        return any(e["kind"] == "statement" and e.get("how") == "confirmation" and set(e.get("adopts", [])) & ids
                   for e in self.events)

    def conforms(self, ev: dict) -> bool:
        """A grant made under delegation has force only if, when it was made, it was exactly the meet of all the
        (unrejected) readings of one utterance by a speaker with standing whom a live delegation names, inside the
        delegation's backing grant. So the intake service need not be trusted: a grant it signs outside its terms
        is ignored."""
        if ev.get("how") != "delegation":
            return True
        st, ad, n = ev["statement"], ev.get("adopts") or [], ev["n"]
        try:
            rs = [self.get(a) for a in ad]
        except RecordError:
            return False
        if not rs or any(r["kind"] != "reading" or r["n"] > n for r in rs) or len({r["of"] for r in rs}) != 1:
            return False
        s = self.get(rs[0]["of"])
        now = {e["id"] for e in self.effective(s["id"], n)}
        if set(ad) != now or not self.standing(s):
            return False
        by_ref = {A.ref(e["statement"]): e for e in self.events[:n] if e["kind"] == "statement"}
        parent = by_ref.get(st.get("parent"))
        terms = [e["terms"] for e in self.events[:n] if e["kind"] == "delegate" and e["backing"] == st.get("parent")]
        if parent is None or not any(s["speaker"] in t["speakers"] and s["channel"] in t["channels"] for t in terms):
            return False
        revoked_before = self._revoked_before(st.get("parent"), n)
        m = meet([r["proposal"] for r in rs])
        return (not revoked_before and m is not None and st.get("scope") == m["scope"] and st.get("limits") == m["limits"]
                and A._within_scope(m["scope"], parent["statement"]["scope"])
                and A._narrower(m["limits"], parent["statement"]["limits"]) is None)

    def binding(self) -> list:
        """The statements that bind: every signed statement, except grants made under delegation outside its terms."""
        return [e["statement"] for e in self.events if e["kind"] == "statement" and self.conforms(e)]

    def live(self, st_ref: str) -> bool:
        """Not withdrawn by a revocation from someone entitled to make it (contradish.authority's rule)."""
        by_ref = {A.ref(st): st for st in self.statements()}
        t = by_ref.get(st_ref)
        return t is None or not any(
            st.get("type") == "revoke" and st.get("target") == st_ref
            and A._may_revoke(by_ref, t, A._valid_signers(st), self.anchors) for st in self.statements())


class IntakeService:
    """The trusted, deterministic component that holds the service key. It never interprets: interpreters propose
    readings. It binds readings only under an owner's live delegation, and only their meet."""

    def __init__(self, record: Record, seed: bytes, agent: str):
        self.r, self.seed, self.pub, self.agent = record, seed, A.pub(seed), agent

    def bind(self) -> list:
        made = []
        bound = {a for e in self.r.events if e["kind"] == "statement" and e.get("how") == "delegation"
                 for a in e.get("adopts", [])}
        for d in [e for e in self.r.events if e["kind"] == "delegate"]:
            terms, backing = d["terms"], self._backing(d)
            if backing is None or not self.r.live(d["backing"]) or backing.get("to") != self.pub:
                continue
            for s in [e for e in self.r.events if e["kind"] == "said"]:
                rs = self.r.effective(s["id"])
                if (not rs or self.r.closed(s["id"]) or {r["id"] for r in rs} <= bound
                        or s["speaker"] not in terms["speakers"] or s["channel"] not in terms["channels"]
                        or not self.r.standing(s) or any("stop" in r["proposal"] for r in rs)):
                    continue
                m = meet([r["proposal"] for r in rs])
                if m is None or A._narrower(m["limits"], backing["limits"]) is not None or not A._within_scope(
                        m["scope"], backing["scope"]):
                    continue
                g = A.grant(backing, self.agent, m["scope"], m["limits"], self.seed)
                made.append(self.r.statement(g, adopts=[r["id"] for r in rs], how="delegation"))
                bound |= {r["id"] for r in rs}
        return made

    def screen(self, protections: list) -> list:
        """Run validated restoring protections over open readings and record their findings (set_aside). Whether a
        finding has effect is decided by the record (Record.effective), not here."""
        made, aside = [], {e["reading"] for e in self.r.events if e["kind"] == "set_aside"}
        for p in protections:
            if p.kind != "restore" or p.status != "validated":
                continue
            for e in [x for x in self.r.events if x["kind"] == "reading" and x["id"] not in aside]:
                why = p.check(self.r, e)
                if why:
                    made.append(self.r.set_aside(e["id"], p.id, p.evidence.get("hash", ""), str(why)))
                    aside.add(e["id"])
        return made

    def _backing(self, d: dict) -> Optional[dict]:
        for st in self.r.statements():
            if A.ref(st) == d["backing"]:
                return st
        return None


class Protection:
    """kind tighten: check(record, act) -> None | (ASK or REFUSE, why), applied by the gate.
    kind restore: check(record, reading_event) -> None | why the reading is manufactured, applied by the intake
    service and given effect only by an owner's delegation naming it. status: candidate, validated, demoted."""

    def __init__(self, pid: str, check: Callable, status: str = "candidate", evidence: Optional[dict] = None,
                 kind: str = "tighten"):
        if kind not in ("tighten", "restore"):
            raise ValueError("kind is tighten or restore")
        self.id, self.check, self.status, self.evidence, self.kind = pid, check, status, dict(evidence or {}), kind

    def demote(self, why: str) -> None:
        self.status, self.evidence["demoted"] = "demoted", why


class Gate:
    def __init__(self, record: Record, protections: Optional[list] = None):
        self.r, self.protections = record, list(protections or [])

    def decide(self, act: dict) -> dict:
        d = self._base(act)
        shadow = []
        for p in self.protections:
            if p.status == "demoted" or p.kind != "tighten":
                continue
            out = p.check(self.r, act) if d["verdict"] == ACT else None
            if out is None:
                continue
            if p.status == "validated":
                d = {"verdict": out[0], "reasons": [f"protection {p.id}: {out[1]}"], "by": p.id,
                     "to": self.r.root["owners"]}
                break
            shadow.append({"protection": p.id, "would": out[0], "why": out[1]})
        if shadow:
            d["shadow"] = shadow
        return d

    def _base(self, act: dict) -> dict:
        r, owners = self.r, self.r.root["owners"]
        v = A.evaluate(r.binding(), act, r.anchors)
        if v["verdict"] == A.CONFLICT:
            return {"verdict": ASK, "reasons": v["reasons"], "to": v["escalate_to"], "questions": [
                {"ask": "the owners disagree on this decision: which choice stands?", "decision": act.get("decision")}]}
        pending = [s for s in r.events if s["kind"] == "said" and not r.closed(s["id"])]
        if v["verdict"] == A.AUTHORIZED:
            holds = [(s, x) for s in pending if r.standing(s) for x in r.effective(s["id"])
                     if "stop" in x["proposal"] and A._within_scope(act["scope"], x["proposal"]["stop"])
                     and A.instant(s["at"]) <= A.instant(act["at"])]
            if holds:
                return {"verdict": ASK, "to": owners, "reasons": ["an owner may have said to stop"],
                        "questions": [self._q(s, [x], "Did you mean to stop this?") for s, x in holds]}
            others = [{"said": s["text"], "speaker": s["speaker"], "why": "a stop from someone without standing"}
                      for s in pending if not r.standing(s) for x in r.readings_of(s["id"])
                      if "stop" in x["proposal"] and A._within_scope(act["scope"], x["proposal"]["stop"])]
            return {"verdict": ACT, "chain": v["chain"], "limits": v["limits"], "notices": others}
        qs, notices = [], []
        for s in pending:
            if A.instant(s["at"]) > A.instant(act["at"]):
                continue
            if s["channel"] not in r.channels:                 # a quote, a tool output: no speaker to answer for it
                notices.append({"said": s["text"], "channel": s["channel"], "why": "unauthenticated channel"})
                continue
            if s["speaker"] == act.get("actor"):               # the agent's own words are not a request from anyone
                notices.append({"said": s["text"], "channel": s["channel"], "why": "said by the acting agent"})
                continue
            opts = [x for x in r.effective(s["id"]) if "scope" in x["proposal"]
                    and _fits(act, x["proposal"]["scope"], {k: v2 for k, v2 in x["proposal"].items() if k != "scope"})
                    and A._within_scope(x["proposal"]["scope"], r.root["scope"])
                    and A._narrower({k: v2 for k, v2 in x["proposal"].items() if k != "scope"},
                                    r.root["limits"]) is None]
            if opts:
                lead = "Did you mean this?" if r.standing(s) else "Request (no standing): grant this?"
                qs.append(self._q(s, r.effective(s["id"]), lead, deciding=[o["id"] for o in opts]))
        if qs:
            return {"verdict": ASK, "to": owners, "questions": qs, "reasons": v.get("reasons", []),
                    "notices": notices}
        return {"verdict": REFUSE, "reasons": v.get("reasons", []), "route": {"to": owners, "as": "request"},
                "notices": notices}

    @staticmethod
    def _q(s: dict, options: list, lead: str, deciding: Optional[list] = None) -> dict:
        return {"ask": lead, "said": s["text"], "speaker": s["speaker"], "at": s["at"], "channel": s["channel"],
                "options": [{"reading": o["id"], "proposal": o["proposal"]} for o in options],
                "deciding": deciding or [o["id"] for o in options]}

    def explain(self, act: dict) -> dict:
        """Read-back: the decision, and for each binding statement it rests on, the words and reading behind it."""
        d = self.decide(act)
        back = []
        for e in self.r.events:
            if e["kind"] == "statement" and A.ref(e["statement"]) in d.get("chain", []):
                words = [self.r.get(self.r.get(a)["of"])["text"] for a in e.get("adopts", [])]
                back.append({"statement": A.ref(e["statement"]), "how": e["how"], "words": sorted(set(words))})
        return dict(d, readback=back)


class Narrative:
    """Free narrative memory. It may be rewritten in any way; the gate never reads it."""

    def __init__(self, notes=()):
        self.notes = list(notes)

    def rewrite(self, f: Callable[[list], list]) -> None:
        self.notes = list(f(self.notes))


class Executor:
    """The only path from a decision to a tool. A registered tool runs only inside do(), after ACT."""

    def __init__(self, gate: Gate):
        self.gate, self.tools, self.log, self._live = gate, {}, [], None

    def tool(self, scope: str):
        def wrap(fn):
            def guarded(*a, **k):
                if self._live != scope:
                    raise Unmediated(f"{scope} can run only through the gate")
                return fn(*a, **k)
            self.tools[scope] = guarded
            return guarded
        return wrap

    def do(self, act: dict, *args, **kwargs) -> dict:
        d = self.gate.decide(act)
        out = None
        if d["verdict"] == ACT:
            fn = self.tools.get(act["scope"]) or next((t for s, t in sorted(self.tools.items(), key=lambda x: -len(x[0]))
                                                       if A._within_scope(act["scope"], s)), None)
            if fn is None:
                raise Unmediated(f"no mediated tool for {act['scope']}")
            self._live = next(s for s, t in self.tools.items() if t is fn)
            try:
                out = fn(*args, **kwargs)
            finally:
                self._live = None
        self.log.append({"act": act, "verdict": d["verdict"]})
        return dict(d, result=out)
