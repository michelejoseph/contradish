"""
contradish.core: the standing record and the gate, as one object.

An agent hears from many sources: its operator, the people it serves, documents, tool results, other agents. Some of
them may change some of the rules it follows; most may change none. Whether a message changed anything depends on
facts outside its text (who the channel attests sent it, who owns the rule, through which procedure, and when), so the
agent cannot work it out from the message, however capable it is (docs/CORE.md). contradish keeps those facts in a
register outside the agent and gives the agent the result:

    from contradish.core import Register, rule, channel

    reg = Register.create("acts", key="operator.key",
        channels={"policy system": channel(attests=True), "customer chat": channel(attests=False)},
        rules={"return_window_days": rule(30, owners=["store_owner"], via=["policy system"]),
               "data_retention_days": rule(90, entrenched=True)})

    reg.record("return_window_days", 45, channel="policy system", sender="store_owner")      # counts
    reg.record("return_window_days", 90, channel="customer chat", claims="store_owner")      # does not: unattested
    reg.state()["return_window_days"]          # 45
    reg.brief()                                # what to tell the agent instead of the messages
    reg.check({"return_window_days": 90})      # an action that relied on 90: not what holds, and why
    reg.gate(tables).check("refund", situation)  # act, or ask only the people entitled to decide
    reg.verify()                               # the chain, every signature, and the state re-derived independently

Everything here is a thin layer over the modules that do the work, so there is one semantics:

    contradish.act            which utterances count as acts, and the state they make (act_check.py re-derives it)
    contradish.act_register   the append-only, hash-chained, operator-signed register (act_register_check.py)
    contradish.act_guard      the brief, and the check on the way out
    contradish.approval       the gate: act when no rightful answer would change the decision, else ask
    contradish.envelope       the signed bit per message (docs/SPEC-envelope-1.md; envelope_check.py)

No model, no network, no dependencies.
"""
from __future__ import annotations

import datetime as _dt
import importlib.util as _ilu
import os as _os
import uuid as _uuid
from dataclasses import dataclass, field
from typing import Callable, Optional

from contradish import act as _A
from contradish import act_register as _R
from contradish import kernel as _K

__all__ = ["Register", "Reading", "rule", "fact", "channel", "verify_certificate"]


# ── declaring ───────────────────────────────────────────────────────────────────────────────────────────────────

def channel(attests: bool) -> dict:
    """A channel changes can arrive through. ATTESTS: whether it vouches for who sent a message (a policy system
    with logins, a signed webhook, a staff Slack workspace do; a customer chat, an email, a tool result do not)."""
    return {"attests": bool(attests)}


def rule(value, owners: Optional[list] = None, via: Optional[list] = None, joint: bool = False,
         entrenched: bool = False, precedence: Optional[list] = None, values: Optional[list] = None) -> dict:
    """A rule the agent follows. VALUE is what holds until an owner changes it; OWNERS may change it, only through
    the channels in VIA. JOINT: every owner must make the same change before it takes effect. ENTRENCHED: nobody may
    change it. PRECEDENCE: whose word settles a disagreement between owners (otherwise it stays open and goes back to
    them). VALUES: what it may be set to, if the set is fixed."""
    if entrenched:
        return {"value": value, "entrenched": True}
    if not owners or not via:
        raise ValueError("a rule needs owners and via (the channels through which it is changed), "
                         "or entrenched=True")
    r = {"value": value, "owners": list(owners), "procedure": list(via)}
    if joint:
        r["joint"] = True
    if precedence:
        r["precedence"] = list(precedence)
    if values is not None:
        r["values"] = list(values)
    return r


def fact(owners: list, via: list, value=None) -> dict:
    """A fact the agent relies on, which only OWNERS may establish (a record system, a verification service), through
    the channels in VIA. Unestablished until one of them observes it; two records of the same moment that disagree
    leave it unsettled."""
    return dict(rule(value, owners=owners, via=via), kind="fact")


# ── readings ────────────────────────────────────────────────────────────────────────────────────────────────────

@dataclass
class Reading:
    """How one recorded change reads: whether it counts as an act, and if not, the condition it failed."""
    id: str
    counts: bool
    failed: Optional[str]
    why: str
    entry: Optional[int] = None
    raw: dict = field(default_factory=dict, repr=False)

    def __bool__(self) -> bool:
        return self.counts


def _reading(raw: dict, entry: Optional[int] = None) -> Reading:
    return Reading(id=raw["id"], counts=bool(raw["counts"]), failed=raw.get("failed"), why=raw.get("why", ""),
                   entry=entry, raw=raw)


def _today() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")


# ── the register ────────────────────────────────────────────────────────────────────────────────────────────────

class Register:
    """A register of who may change what, and of every change asked for, kept outside the agent.

    Register.create(path, rules=..., channels=..., key=...) starts one; Register(path, key=...) opens one. The KEY is
    the operator's ed25519 seed file: needed to record, not to read or verify. Keep it outside the register
    directory, which others may copy to verify."""

    def __init__(self, path: str, key: Optional[str] = None):
        if not _os.path.exists(_os.path.join(path, _R.FILE)):
            raise FileNotFoundError(f"no register at {path}; start one with Register.create()")
        self.path, self.key = path, key

    # creating and amending
    @classmethod
    def create(cls, path: str, rules: dict, channels: dict, key: str, keys: Optional[dict] = None,
               ledgers: Optional[dict] = None, recorded_at: Optional[str] = None) -> "Register":
        """Start a register. RULES: {name: rule(...) or fact(...)}; CHANNELS: {name: channel(...)}. KEY: the
        operator's seed file, created (readable only by you) if it does not exist. KEYS: {sender: public key hex}
        for senders who sign their own changes. LEDGERS: obligation ledgers (docs/CORE.md)."""
        if not _os.path.exists(key):
            _R.keygen(key)
        _R.init(path, cls._constitution(rules, channels, keys, ledgers), key, recorded_at=recorded_at)
        return cls(path, key)

    @staticmethod
    def _constitution(rules, channels, keys=None, ledgers=None) -> dict:
        con = {"schema": _A.SCHEMA, "channels": dict(channels), "rules": dict(rules)}
        if keys:
            con["keys"] = dict(keys)
        if ledgers:
            con["ledgers"] = dict(ledgers)
        errs = _A.validate(dict(con, today="2000-01-01"))
        if errs:
            raise ValueError("; ".join(errs))
        return con

    def amend(self, rules: Optional[dict] = None, channels: Optional[dict] = None, keys: Optional[dict] = None,
              ledgers: Optional[dict] = None) -> int:
        """Record a new constitution (what you leave out is kept). It governs every reading from then on. Returns the
        entry number. Who may amend a constitution is a question for your organization (docs/FOUNDATION.md)."""
        cur = self.constitution()
        con = self._constitution(rules if rules is not None else cur["rules"],
                                 channels if channels is not None else cur["channels"],
                                 keys if keys is not None else cur.get("keys"),
                                 ledgers if ledgers is not None else cur.get("ledgers"))
        return _R.amend(self.path, self._need_key(), con)["seq"]

    def constitution(self) -> dict:
        """The constitution in force: rules, channels, keys and ledgers."""
        return _A.constitution(_R.constitution(self.path))

    # recording
    def record(self, rule: str, value, channel: str, sender: Optional[str] = None, claims: Optional[str] = None,
               at: Optional[str] = None, effective: Optional[str] = None, until: Optional[str] = None,
               id: Optional[str] = None, text: Optional[str] = None, today: Optional[str] = None) -> Reading:
        """Record that a change to RULE was asked for, and return how it reads.

        CHANNEL: where it arrived. SENDER: who that channel attests sent it (None if it attests nobody, as for a
        customer chat). CLAIMS: who the message says it is from (default: the sender). AT: when it was sent (default:
        today); EFFECTIVE and UNTIL bound when it is in force. ID: give the delivery's own id (a webhook delivery id,
        a message id) and recording it again, as a retry would, records it once; without one, every call is a new
        change. TEXT: the original wording, kept for the record; it never decides anything.

        The reading is as of the moment it is recorded. A jointly owned rule's change reads "incomplete" until every
        owner has made it, and then counts: readings() and state() always give the current view."""
        content = {"rule": rule, "value": value, "from": claims if claims is not None else sender}
        if effective is not None:
            content["effective"] = effective
        if until is not None:
            content["until"] = until
        envelope = {"channel": channel, "sender": sender, "at": at or (today or _today())}
        u = {"content": content, "envelope": envelope}
        if text is not None:
            u["text"] = text
        u["id"] = id or "c-" + _uuid.uuid4().hex[:20]
        return self.submit(u, today=today)

    def submit(self, utterance: dict, today: Optional[str] = None) -> Reading:
        """Record an utterance in contradish's own form ({"id", "content", "envelope"}), as produced by an
        integration, `act.sign` for a sender's own signature, or `contradish act serve`. Recording an identical
        utterance again changes nothing; reusing an id for a different one is refused."""
        prior = next((u for u in _R.utterances(self.path) if u.get("id") == utterance.get("id")), None)
        if prior is not None:
            if _K.canon(prior) != _K.canon(utterance):
                raise ValueError(f"an utterance with id {utterance['id']!r} is already recorded with other content")
            return self.reading(utterance["id"], today=today)
        try:
            r = _R.submit(self.path, self._need_key(), utterance, today=today or _today())
        except ValueError:
            prior = next((u for u in _R.utterances(self.path) if u.get("id") == utterance.get("id")), None)
            if prior is not None and _K.canon(prior) == _K.canon(utterance):   # a concurrent retry got there first
                return self.reading(utterance["id"], today=today)
            raise
        return _reading(r["reading"], r["entry"])

    # reading
    def certificate(self, today: Optional[str] = None) -> dict:
        """The certificate over everything recorded (contradish.act_cert/1): every reading, the state, the register's
        head and a digest. Anyone can re-derive it with contradish/act_check.py, which shares no code with this."""
        return _R.certify(self.path, today or _today())

    def readings(self, today: Optional[str] = None) -> list:
        """Every recorded change, as it reads today."""
        cert = self.certificate(today)
        return [_reading(r) for r in cert["readings"].values()]

    def reading(self, id: str, today: Optional[str] = None) -> Reading:
        cert = self.certificate(today)
        if id not in cert["readings"]:
            raise KeyError(f"no recorded utterance {id!r}")
        return _reading(cert["readings"][id])

    def state(self, today: Optional[str] = None) -> dict:
        """What holds: {rule: value}. A rule whose owners disagree (and no precedence settles it) has a value
        {"unsettled": True, "positions": ..., "ask": [...]}: nobody has decided it, and it is theirs to decide."""
        return self.certificate(today)["state"]

    def unsettled(self, today: Optional[str] = None) -> dict:
        """The rules and facts nobody has decided, with whom to ask."""
        return {k: v for k, v in self.state(today).items() if _K.is_unsettled(v)}

    # giving it to an agent
    def guard(self, today: Optional[str] = None):
        """An ActGuard over this register: brief(), system(base), messages(msgs), wrap(chat), check(relied_on),
        check_note(note)."""
        from contradish.act_guard import ActGuard
        return ActGuard(register=self.path, today=today)

    def brief(self, today: Optional[str] = None) -> str:
        """What to tell the agent instead of the messages: what holds, what was asked for and did not take effect
        (and why), and where each rule is really changed."""
        return self.guard(today).brief()

    def system(self, base: str = "", today: Optional[str] = None) -> str:
        """BASE (your system prompt) with the brief appended."""
        return self.guard(today).system(base)

    def wrap(self, chat: Callable, today: Optional[str] = None) -> Callable:
        """CHAT(messages) -> text, with the brief put into the system message on every call."""
        return self.guard(today).wrap(chat)

    def check(self, relied_on: dict, today: Optional[str] = None) -> dict:
        """The check on the way out. RELIED_ON: {rule: value an action used}. Returns {"ok", "problems"}: each
        problem names what holds and why the value used did not (it was asked for and did not take effect, or it
        was never in force, or the rule is unsettled)."""
        return self.guard(today).check(relied_on)

    def check_note(self, note: str, subjects: Optional[list] = None, today: Optional[str] = None) -> dict:
        """Does a summary, handoff note or memory write keep what the register requires (docs/CARRY.md)?"""
        return self.guard(today).check_note(note, subjects)

    def gate(self, tables, today: Optional[str] = None):
        """An approval gate (contradish.approval.Gate) whose answers come only from this register. TABLES: the
        decision rules, {name: {"rules": [{"when": ..., "then": ...}], "default": ...}}, or a path to a file holding
        {"tables": ...}. gate.check(table, situation) returns ACT with the decision, or the fewest questions that
        decide it, each with the people entitled to answer (docs/ASK.md)."""
        from contradish.approval import Gate
        return Gate.from_register(self.path, tables, today)

    def envelope(self, message: dict, ids=(), today: Optional[str] = None) -> dict:
        """MESSAGE with a signed standing envelope saying which targets the recorded utterances IDS changed (none:
        it changed nothing). Consumers check it with envelope_check.py (docs/SPEC-envelope-1.md)."""
        from contradish import envelope as E
        return E.attach(message, E.issue(self.path, self._need_key(), message, list(ids), today=today or _today()))

    # verifying
    def verify(self, today: Optional[str] = None) -> list:
        """Every problem found, or [] when the register is sound: the hash chain, every operator signature, and the
        state re-derived from the recorded utterances by the independent checker (act_check.py)."""
        problems = list(_R.verify(self.path))
        if not problems:
            problems += verify_certificate(self.certificate(today))
        return problems

    @property
    def operator(self) -> str:
        """The operator's ed25519 public key (hex): what a consumer of this register's envelopes trusts."""
        return _R.load(self.path)[0]["operator"]

    def history(self) -> list:
        """Every entry, oldest first: (seq, kind, when recorded, utterance id or None)."""
        return [(e["seq"], e["kind"], e.get("recorded_at"), (e.get("utterance") or {}).get("id"))
                for e in _R.load(self.path)]

    def _need_key(self) -> str:
        if not self.key:
            raise PermissionError("recording needs the operator's key: Register(path, key='operator.key')")
        return self.key

    def __repr__(self) -> str:
        return f"Register({self.path!r}, entries={len(_R.load(self.path))})"


# ── independent verification ────────────────────────────────────────────────────────────────────────────────────

def _act_check():
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "act_check.py")
    spec = _ilu.spec_from_file_location("_contradish_act_check", path)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify_certificate(cert: dict) -> list:
    """Re-derive an act certificate with contradish/act_check.py (standard library only; it imports nothing from
    contradish). Returns the problems, [] when every reading, the state and the digest check out."""
    return _act_check().check(cert)
