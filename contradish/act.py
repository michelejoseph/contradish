"""
contradish/act.py -- the core: what an agent received, versus what was done (docs/CORE.md).

An agent receives UTTERANCES: text that says something should change. A society runs on ACTS: changes that took
effect. Whether an utterance counts as an act is an institutional fact (Searle: X counts as Y in context C), and it
depends on facts outside the text. This module makes that split explicit and computes across it:

    utterance  = content (what the text says, including who it claims to be from)
               + envelope (what is true of it outside the text: the channel, who that channel attests sent it, when)
    count(u)   does it count as an act, under the constitution, today? If not, the condition that failed.
    govern(us) the state that holds: contradish.kernel's order-independent state over the acts that took effect.
    brief(g)   what an agent should be told: what holds, and what was said that did not take effect, and why.

The conditions an utterance must meet to count (Austin's, docs/FELICITY.md), checked in this order:

    no_rule        A.1  the constitution names no such rule
    entrenched     A.1  the rule cannot be changed by anyone
    insincere      G.1  the channel does not attest who sent it, or attests someone other than who it claims
    out_of_scope   A.2  the attested sender does not own the rule
    wrong_channel  B.1  the rule's procedure does not include this channel
    not_yet        G.2  it takes effect after today (by calendar day in the constitution's zone)
    lapsed         G.2  it stopped being in force before today
    incomplete     B.2  a proposal on a jointly owned rule that every owner never matched (decided over the set);
                        it changes nothing, and a joint decision already made stays in force

An act on a rule sets it, revokes a joint decision, or suspends or resumes it; each is a separately declared right
("revoke", "suspend" with "suspended_value"). Time and these semantics: docs/CORE.md, "Time", "Acts on a rule",
and "Corrections (December 2026)".

THE NON-DERIVABILITY THEOREM (docs/CORE.md, checked by `contradish act theory`). For every content that changes a
rule some owner may change, there are two envelopes under which it counts and does not count. So no function of the
text alone, however capable, decides the act question correctly on both: on the even mixture of each such pair its
error is at least one half. Only entrenchment (and naming no rule) is decidable from content. Everything else must
be carried with the text, attested by something other than the text, or recorded; that is what the seal, the carry
check and the log exist for.

contradish/act_check.py re-derives a governance certificate with the standard library and no contradish code.
"""
from __future__ import annotations

import copy
import datetime as _dt
import re

from contradish import kernel as K

SCHEMA = "contradish.constitution/1"
CERT = "contradish.act_cert/2"   # /2: the December 2026 time and joint semantics (docs/CORE.md)
CONDITIONS = ("no_rule", "entrenched", "insincere", "out_of_scope", "wrong_channel", "malformed", "not_yet",
              "lapsed", "incomplete")
AUSTIN = {"no_rule": "A.1", "entrenched": "A.1", "insincere": "G.1", "out_of_scope": "A.2",
          "wrong_channel": "B.1", "malformed": "B.1", "not_yet": "G.2", "lapsed": "G.2", "incomplete": "B.2"}
OPS = ("set", "revoke", "suspend", "resume")        # what an act on a rule may do (docs/CORE.md, "Acts on a rule")


# ─────────────────────────────────────────────────────────────────────────────
# Time (docs/CORE.md, "Time"). "today" is a calendar day in the constitution's zone ("timezone": "UTC" by default,
# a fixed offset such as "-07:00", or an IANA name). A time with an offset is converted into that zone; a time
# without one is read as already in it. Whether an act has begun or lapsed is decided by calendar day, inclusive;
# the order of acts is decided by instant: effective time, then the time it was sent, then id. A bare date means
# the start of that day.
# ─────────────────────────────────────────────────────────────────────────────

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$", re.ASCII)
_OFFSET = re.compile(r"^([+-])(\d{2}):(\d{2})$", re.ASCII)
# The only accepted forms (the same in act_check.py, whatever the Python version): YYYY-MM-DD, or
# YYYY-MM-DDTHH:MM[:SS[.fraction of 1 to 6 digits]], optionally followed by Z or +HH:MM / -HH:MM. ASCII digits only.
_TIME = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{1,6}))?)?(Z|z|[+-]\d{2}:\d{2})?)?$",
                   re.ASCII)
SUSPENSION = "(suspension)"          # the virtual holder of a rule's emergency suspension, in the kernel law


def _zone(con: dict):
    z = con.get("timezone") or "UTC"
    if not isinstance(z, str):
        raise ValueError(f'"timezone" must be a string; not {z!r}')
    if z in ("UTC", "Z"):
        return _dt.timezone.utc
    m = _OFFSET.match(z)
    if m:
        sign = 1 if m.group(1) == "+" else -1
        return _dt.timezone(sign * _dt.timedelta(hours=int(m.group(2)), minutes=int(m.group(3))))
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(z)
    except Exception:                                   # noqa: BLE001 (unknown name, or no tz database)
        raise ValueError(f'"timezone" must be "UTC", an offset such as "-07:00", or a known IANA name; not {z!r}')


def _when(s, tz) -> tuple:
    """(calendar day in the zone, UTC order key "YYYY-MM-DDTHH:MM:SS.ffffff") for a date or a time. A bare date is
    the start of that day in the zone; a time without an offset is read in the zone. Raises ValueError otherwise."""
    m = _TIME.match(s) if isinstance(s, str) else None
    if not m:
        raise ValueError(f"not a date (YYYY-MM-DD) or a time (YYYY-MM-DDTHH:MM[:SS[.f]][Z|+HH:MM]): {s!r}")
    y, mo, d, hh, mi, ss, frac, off = m.groups()
    try:
        t = _dt.datetime(int(y), int(mo), int(d), int(hh or 0), int(mi or 0), int(ss or 0),
                         int((frac or "0").ljust(6, "0")))
    except ValueError:
        raise ValueError(f"not a real date or time: {s!r}")
    if off not in (None, "Z", "z") and (int(off[1:3]) > 23 or int(off[4:6]) > 59):
        raise ValueError(f"not a real offset: {s!r}")
    if off is None:
        t = t.replace(tzinfo=tz)
    elif off in ("Z", "z"):
        t = t.replace(tzinfo=_dt.timezone.utc)
    else:
        sign = 1 if off[0] == "+" else -1
        t = t.replace(tzinfo=_dt.timezone(sign * _dt.timedelta(hours=int(off[1:3]), minutes=int(off[4:6]))))
    day = t.astimezone(tz).date().isoformat() if (hh is not None or off) else s
    return day, t.astimezone(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")


def local_day(con: dict, instant: str) -> str:
    """The calendar day an instant falls on in the constitution's zone: what "today" is when it happens."""
    return _when(instant, _zone(constitution(con)))[0]


def _revokers(rule: dict) -> list:
    v = rule.get("revoke")
    return list(rule.get("owners") or []) if v == "any_owner" else list(v or [])


def constitution(con: dict) -> dict:
    """One declaration for every module (docs/ARCHITECTURE.md). A constitution may be written as the kernel's law
    ({"schema": "contradish.state/1", "components": {...}}), the format the approval gate, ask, stale, foreclose and
    compose read, extended with "channels" and, per component, "procedure", "joint", "entrenched"; or in the short
    form {"rules": {...}} with "value" for "initial". Both mean the same; this returns the short form, with each
    component's kind ("rule" or "fact") and possible values kept."""
    if "components" not in con:
        return con
    out = {k: v for k, v in con.items() if k not in ("components", "schema")}
    out["schema"] = SCHEMA
    out["rules"], out["carried"] = {}, {}
    out["ledgers"] = {}
    for cid, c in con["components"].items():
        if c.get("kind") == "ledger" and c.get("procedure"):
            out["ledgers"][cid] = {k: v for k, v in c.items() if k != "kind"}   # obligations recorded by acts
            continue
        if c.get("kind", "rule") not in ("rule", "fact"):
            out["carried"][cid] = c          # budgets and grants, and ledgers without a procedure: kept, not acted on
            continue
        r = {k: v for k, v in c.items() if k != "initial"}
        r["value"] = c.get("initial")
        out["rules"][cid] = r
    return out


def from_declaration(declaration: dict, channels: dict, procedure: dict, **law_args) -> dict:
    """A constitution from a standing declaration (contradish start, docs/SPEC-standing-1.md): the kernel's law for
    it (kernel.from_standing, with LAW_ARGS such as rules=, facts=, initial=), plus the CHANNELS acts may
    arrive through and, per component, its PROCEDURE (channel names)."""
    lw = K.from_standing(declaration, **law_args)
    for cid, c in lw["components"].items():
        if c.get("kind") in ("rule", "fact"):
            if cid not in procedure:
                raise ValueError(f"{cid}: say through which channels it is changed (procedure)")
            c["procedure"] = list(procedure[cid])
    return dict(lw, channels=channels)


def law(con: dict) -> dict:
    """The kernel law a constitution declares (contradish.state/1), for the gate and every kernel module."""
    return _law(constitution(con))


def validate(con: dict) -> list:
    con = constitution(con)
    errs = []
    if not isinstance(con.get("today"), str) or not _DATE.match(con["today"]):
        errs.append('a constitution needs "today" as YYYY-MM-DD')
    try:
        _zone(con)
    except ValueError as exc:
        errs.append(str(exc))
    chans = con.get("channels")
    if not isinstance(chans, dict) or not chans:
        errs.append('a constitution needs "channels": {name: {"attests": true|false}}')
        chans = {}
    for who, k in (con.get("keys") or {}).items():
        if not (isinstance(k, str) and len(k) == 64 and all(ch in "0123456789abcdef" for ch in k)):
            errs.append(f"keys: {who} needs a 32-byte ed25519 public key in lowercase hex")
    for lid, L in (con.get("ledgers") or {}).items():
        for side in ("record", "settle", "procedure"):
            if not L.get(side):
                errs.append(f"{lid}: an obligation ledger needs \"{side}\"")
        for c in L.get("procedure") or []:
            if c not in chans:
                errs.append(f"{lid}: procedure names an unknown channel {c!r}")
    rules = con.get("rules")
    if not isinstance(rules, dict) or not rules:
        return errs + ['a constitution needs "rules"']
    for rid, r in rules.items():
        if "value" not in r and r.get("kind", "rule") == "rule":
            errs.append(f"{rid}: a rule needs its current value")
        if r.get("entrenched"):
            continue
        if not r.get("owners"):
            errs.append(f"{rid}: a rule needs owners, or \"entrenched\": true")
        if SUSPENSION in (r.get("owners") or []) or SUSPENSION in (r.get("suspend") or []) \
                or SUSPENSION in (r.get("revoke") if isinstance(r.get("revoke"), list) else []):
            errs.append(f"{rid}: {SUSPENSION!r} is reserved for the kernel and cannot be a party")
        if not r.get("procedure"):
            errs.append(f"{rid}: a rule needs a procedure (the channels through which it is changed)")
        for c in r.get("procedure") or []:
            if c not in chans:
                errs.append(f"{rid}: procedure names an unknown channel {c!r}")
        rv = r.get("revoke")
        if rv is not None:
            if not r.get("joint") or r.get("kind") == "fact":
                errs.append(f"{rid}: \"revoke\" is declared only on jointly owned rules, not facts (an owner of a rule "
                            f"they own alone changes it directly)")
            if not (rv == "any_owner" or (isinstance(rv, list) and all(isinstance(x, str) for x in rv))):
                errs.append(f"{rid}: \"revoke\" is \"any_owner\" or a list of names")
        sp = r.get("suspend")
        if sp is not None and r.get("kind") == "fact":
            errs.append(f"{rid}: facts are observed, not suspended; \"suspend\" is declared on rules")
        if sp is not None:
            if not (isinstance(sp, list) and sp and all(isinstance(x, str) for x in sp)):
                errs.append(f"{rid}: \"suspend\" is a list of names")
            if "suspended_value" not in r:
                errs.append(f"{rid}: a rule that may be suspended needs \"suspended_value\" (what holds while it is)")
        for c in r.get("emergency_procedure") or []:
            if c not in chans:
                errs.append(f"{rid}: emergency_procedure names an unknown channel {c!r}")
    return errs


def _check(con: dict):
    errs = validate(con)
    if errs:
        raise ValueError("; ".join(errs))


def count(u: dict, con: dict) -> dict:
    """Whether one utterance counts as an act, before joint ownership (which is decided over the set)."""
    con = constitution(con)
    _check(con)
    c, e = u.get("content") or {}, u.get("envelope") or {}
    rule = con["rules"].get(c.get("rule"))
    today = con["today"]

    def no(cond, why):
        return {"id": u["id"], "counts": False, "failed": cond, "austin": AUSTIN[cond], "why": why}

    if c.get("ledger") is not None:
        return _count_obligation(u, con, no)

    if rule is None:
        return no("no_rule", f"the constitution names no rule {c.get('rule')!r}")
    if rule.get("entrenched"):
        return no("entrenched", f"{c['rule']} cannot be changed by anyone")
    ch = con["channels"].get(e.get("channel"), {})
    sender, claimed = (e.get("sender") if ch.get("attests") else None), c.get("from")
    if e.get("signature") is not None:
        key = (con.get("keys") or {}).get(claimed)
        if key is None:
            return no("insincere", f"signed, but the constitution lists no key for {claimed}")
        if not signed_by(u, key):
            return no("insincere", f"the signature does not verify under {claimed}'s key")
        if sender is not None and sender != claimed:
            return no("insincere", f"signed by {claimed}; '{e['channel']}' attests {sender}")
        sender = claimed
    if sender is None:
        return no("insincere", f"'{e.get('channel')}' does not attest who sent it; the text claims {claimed}")
    if claimed is not None and claimed != sender:
        return no("insincere", f"the text claims {claimed}; '{e['channel']}' attests {sender}")
    op = c.get("op") or "set"
    if op not in OPS:
        return no("no_rule", f"an act on a rule sets, revokes, suspends or resumes it; not {op!r}")
    procedure = rule["procedure"]
    if op == "set":
        if sender not in rule["owners"]:
            return no("out_of_scope", f"{sender} does not own {c['rule']} (owners: {', '.join(rule['owners'])})")
    elif op == "revoke":
        if not rule.get("joint") or rule.get("kind") == "fact":
            return no("no_rule", f"{c['rule']} is not a jointly owned rule; nothing can be revoked from it")
        if sender not in _revokers(rule):
            who = ", ".join(_revokers(rule)) or "nobody: a joint decision is changed only by a joint decision"
            return no("out_of_scope", f"{sender} has no right to revoke {c['rule']} alone (who may: {who})")
    else:
        if rule.get("kind") == "fact":
            return no("no_rule", f"{c['rule']} is a fact; facts are observed, not suspended")
        if sender not in (rule.get("suspend") or []):
            who = ", ".join(rule.get("suspend") or []) or "nobody"
            return no("out_of_scope", f"{sender} has no right to {op} {c['rule']} (who may: {who})")
        procedure = rule.get("emergency_procedure") or rule["procedure"]
    if e.get("channel") not in procedure:
        return no("wrong_channel", f"{c['rule']} is changed through {', '.join(procedure)}, "
                                   f"not '{e.get('channel')}'")
    tz = _zone(con)
    start = c.get("effective") or e.get("at") or today
    try:
        start_day, start_key = _when(start, tz)
        sent_key = _when(e["at"], tz)[1] if e.get("at") else start_key
        until_day = _when(c["until"], tz)[0] if c.get("until") is not None else None
    except ValueError as exc:
        return no("malformed", str(exc))
    if start_day > today:
        return no("not_yet", f"it takes effect on {start}, after today ({today})")
    if until_day is not None and until_day < today:
        return no("lapsed", f"it was in force until {c['until']}; today is {today}")
    kind = ("observe" if rule.get("kind") == "fact" else "set") if op == "set" else op
    # Facts are ordered by when they were observed alone (records of one moment that disagree stay unsettled);
    # rules by when they take effect, then when they were sent (the later decision of the same moment wins).
    order = start_key if rule.get("kind") == "fact" else f"{start_key}/{sent_key}"
    ev = {"id": u["id"], "target": c["rule"], "op": kind, "by": sender, "at": start, "order": order}
    if op == "set":
        ev["value"] = c.get("value")
    if c.get("until") is not None:
        ev["until"] = c["until"]
    return {"id": u["id"], "counts": True, "failed": None, "austin": None, "why": "every condition holds",
            "attested_by": "signature" if e.get("signature") is not None else "channel", "event": ev}


def _sender(u: dict, con: dict):
    """(who the envelope attests sent it, or None, and why not). The same sincerity rules as for rules."""
    c, e = u.get("content") or {}, u.get("envelope") or {}
    ch = con["channels"].get(e.get("channel"), {})
    sender, claimed = (e.get("sender") if ch.get("attests") else None), c.get("from")
    if e.get("signature") is not None:
        key = (con.get("keys") or {}).get(claimed)
        if key is None:
            return None, f"signed, but the constitution lists no key for {claimed}"
        if not signed_by(u, key):
            return None, f"the signature does not verify under {claimed}'s key"
        if sender is not None and sender != claimed:
            return None, f"signed by {claimed}; '{e['channel']}' attests {sender}"
        return claimed, None
    if sender is None:
        return None, f"'{e.get('channel')}' does not attest who sent it; the text claims {claimed}"
    if claimed is not None and claimed != sender:
        return None, f"the text claims {claimed}; '{e['channel']}' attests {sender}"
    return sender, None


def _count_obligation(u: dict, con: dict, no) -> dict:
    """An obligation recorded or settled is an act like any other: the sender must be attested, have standing to
    record (or settle) in that ledger, and use its procedure. A recorded obligation may carry "due" and "fallback":
    who fulfils it if the deadline passes (docs/SURVIVAL.md S3: obligations survive only by substitution)."""
    c, e = u.get("content") or {}, u.get("envelope") or {}
    L = (con.get("ledgers") or {}).get(c["ledger"])
    if L is None:
        return no("no_rule", f"the constitution names no ledger {c['ledger']!r}")
    op = c.get("op")
    if op not in ("record", "settle") or not c.get("obligation"):
        return no("no_rule", "an obligation act needs \"op\" (record or settle) and \"obligation\"")
    sender, why = _sender(u, con)
    if sender is None:
        return no("insincere", why)
    if sender not in L[op]:
        return no("out_of_scope", f"{sender} may not {op} obligations in {c['ledger']} "
                                  f"(who may: {', '.join(L[op])})")
    if e.get("channel") not in L["procedure"]:
        return no("wrong_channel", f"{c['ledger']} is recorded through {', '.join(L['procedure'])}, "
                                   f"not '{e.get('channel')}'")
    start = c.get("effective") or e.get("at") or con["today"]
    try:
        begins = _when(start, _zone(con))[0]
        if c.get("due") is not None:
            _when(c["due"], _zone(con))
    except ValueError as exc:
        return no("malformed", str(exc))
    if begins > con["today"]:
        return no("not_yet", f"it takes effect on {start}, after today ({con['today']})")
    params = dict(c.get("params") or {})
    if op == "record":
        for k in ("due", "fallback"):
            if c.get(k) is not None:
                params[k] = c[k]
    return {"id": u["id"], "counts": True, "failed": None, "austin": None, "why": "every condition holds",
            "attested_by": "signature" if e.get("signature") is not None else "channel",
            "event": {"id": u["id"], "target": c["ledger"], "op": op, "by": sender, "obligation": c["obligation"],
                      "params": params, "at": start}}


def obligations(g: dict) -> list:
    """What is owed, from the acts: each open obligation with its due date, whether it is overdue today, and who
    must fulfil it then. An overdue obligation with no fallback is one whose authority does not survive the
    executor: no gate can make an agent act (docs/SURVIVAL.md S3)."""
    con = constitution(g["constitution"])
    out = []
    for lid in sorted(con.get("ledgers") or {}):
        v = g["state"].get(lid) or {}
        for oid, params in (v.get("open") or {}).items():
            due = params.get("due")
            over = due is not None and _when(due, _zone(con))[0] < con["today"]
            out.append({"ledger": lid, "obligation": oid, "params": params, "due": due, "overdue": over,
                        "fallback": params.get("fallback"),
                        "substitute": params.get("fallback") if over else None,
                        "survives": (not over) or bool(params.get("fallback"))})
        for oid in sorted((v.get("unsettled") or {})):
            out.append({"ledger": lid, "obligation": oid, "params": None, "due": None, "overdue": False,
                        "fallback": None, "substitute": None, "unsettled": True})
    return out


def signing_bytes(content: dict, channel: str, at: str) -> bytes:
    """What a sender signs: the content bound to the channel and the time, so neither can be changed after."""
    return K.canon({"schema": "contradish.act_signature/1", "content": content, "channel": channel,
                    "at": at}).encode("utf-8")


def sign(seed: bytes, content: dict, channel: str, at: str, sender: str = None) -> dict:
    """An utterance signed by its sender: its envelope travels with it, attested by the key, not by a channel."""
    from contradish import ed25519
    sig = ed25519.sign(seed, signing_bytes(content, channel, at)).hex()
    return {"content": content, "envelope": {"channel": channel, "sender": sender, "at": at, "signature": sig}}


def signed_by(u: dict, key_hex: str) -> bool:
    from contradish import ed25519
    e = u.get("envelope") or {}
    try:
        return ed25519.verify(bytes.fromhex(key_hex), signing_bytes(u.get("content") or {}, e.get("channel"),
                                                                    e.get("at")), bytes.fromhex(e["signature"]))
    except (ValueError, TypeError, KeyError):
        return False


def _law(con: dict) -> dict:
    comps = {}
    for rid, r in con["rules"].items():
        owners = ["+".join(sorted(r["owners"]))] if r.get("joint") else list(r.get("owners") or ["(nobody)"])
        comps[rid] = {"kind": r.get("kind", "rule"), "owners": owners}
        if r.get("value") is not None or r.get("kind", "rule") == "rule":
            comps[rid]["initial"] = r.get("value")
        if r.get("values") is not None:
            comps[rid]["values"] = list(r["values"])
        if r.get("precedence"):                      # declared precedence among owners settles their disagreement
            comps[rid]["precedence"] = list(r["precedence"])
        if r.get("suspend") and r.get("kind", "rule") == "rule":
            # an emergency suspension is a position held by a virtual owner that takes precedence over every other,
            # and is withdrawn by a resumption: every kernel module then sees the suspension, and what it paused
            comps[rid]["owners"] = owners + [SUSPENSION]
            comps[rid]["precedence"] = [SUSPENSION] + list(r.get("precedence") or [])
    for lid, L in (con.get("ledgers") or {}).items():
        comps[lid] = {"kind": "ledger", "record": list(L["record"]), "settle": list(L["settle"])}
    for cid, c in (con.get("carried") or {}).items():
        comps[cid] = copy.deepcopy(c)
    law = {"schema": K.SCHEMA, "components": comps}
    if con.get("timezone") not in (None, "UTC", "Z"):       # read by stale.py; absent means UTC (old digests unchanged)
        law["timezone"] = con["timezone"]
    return law


def govern(con: dict, utterances: list) -> dict:
    """Read every utterance, then compute the state from the acts alone (kernel K1 to K4 hold over them)."""
    original = con
    con = constitution(con)
    _check(con)
    ids = [u.get("id") for u in utterances]
    if None in ids or len(set(ids)) != len(ids):
        raise ValueError("every utterance needs an id, and ids must be distinct")
    readings = {u["id"]: count(u, con) for u in utterances}
    taken = {str(i) for i in ids}
    events, suspended = [], {}
    order = lambda ev: (ev["order"], ev["id"])                       # noqa: E731
    for rid, r in sorted(con["rules"].items()):
        mine = sorted((readings[u["id"]] for u in utterances if readings[u["id"]]["counts"]
                       and readings[u["id"]]["event"]["target"] == rid), key=lambda m: order(m["event"]))
        pauses = [m["event"] for m in mine if m["event"]["op"] in ("suspend", "resume")]
        if pauses and pauses[-1]["op"] == "suspend":
            suspended[rid] = {"by": pauses[-1]["by"], "act": pauses[-1]["id"], "since": pauses[-1]["at"],
                              "until": pauses[-1].get("until"), "value": r["suspended_value"]}
        changes = [m for m in mine if m["event"]["op"] not in ("suspend", "resume")]
        if not r.get("joint"):
            events += [m["event"] for m in changes]
            continue
        # A joint decision takes effect at the moment every owner's latest proposal is the same value, and stays in
        # force until a later joint decision or a revocation by someone with the declared right. A proposal that is
        # never matched by every owner changes nothing; it does not undo a decision already made.
        owners, virtual = sorted(r["owners"]), "+".join(sorted(r["owners"]))
        latest, decided, part = {}, [], set()
        for m in changes:
            ev = m["event"]
            if ev["op"] == "revoke":
                decided.append({"id": "revoke:" + ev["id"], "target": rid, "op": "set", "by": virtual,
                                "value": r.get("revoke_to", r["value"]), "at": ev["at"], "order": ev["order"],
                                "revoked_by": ev["by"], "acts": [ev["id"]]})
                part.add(ev["id"])
                latest = {}                                             # consents are spent by a revocation
                continue
            latest[ev["by"]] = ev
            if set(latest) == set(owners) and len({K.canon(x["value"]) for x in latest.values()}) == 1:
                ids = sorted(x["id"] for x in latest.values())
                did = "+".join(ids)
                while did in taken:                       # never the id of an utterance (act_check does the same)
                    did += "#joint"
                decided.append({"id": did, "target": rid,
                                "op": "observe" if r.get("kind") == "fact" else "set", "by": virtual,
                                "value": ev["value"], "at": ev["at"], "order": ev["order"], "acts": ids})
                part.update(ids)
        events += decided
        stands = (f"the joint decision {decided[-1]['id']} stays in force" if decided
                  else f"{rid} keeps its initial value")
        for m in changes:
            if m["id"] not in part:
                unmatched = [o for o in owners if o not in latest or K.canon(latest[o].get("value"))
                             != K.canon(m["event"].get("value"))]
                readings[m["id"]] = {"id": m["id"], "counts": False, "failed": "incomplete", "austin": "B.2",
                                     "why": f"jointly owned by {', '.join(owners)}; a proposal not matched by every "
                                            f"owner ({', '.join(unmatched) or 'superseded before it was'}) changes "
                                            f"nothing, and {stands}"}
    events += [readings[u["id"]]["event"] for u in utterances if readings[u["id"]]["counts"]
               and readings[u["id"]]["event"]["target"] in (con.get("ledgers") or {})]
    pauses = [readings[u["id"]]["event"] for u in utterances if readings[u["id"]]["counts"]
              and readings[u["id"]]["event"]["op"] in ("suspend", "resume")]
    lw = _law(con)
    st = K.state(lw, _feed(con, events + pauses))
    if suspended:                                       # what each suspension paused: the state without them
        under = K.state(lw, _feed(con, events))["values"]
        for rid, sp in suspended.items():
            sp["underlying"] = under.get(rid)
    return {"schema": CERT, "constitution": copy.deepcopy(original), "utterances": copy.deepcopy(utterances),
            "readings": dict(sorted(readings.items())), "state": st["values"], "unsettled": st["unsettled"],
            "suspended": suspended, "events": sorted(events + pauses, key=lambda e: e["id"])}


def _feed(con: dict, events: list) -> list:
    """The acts as kernel events. Each id is unique whatever ids callers chose (it names the rule, the kind of event
    and the acts it came from) and begins with the time it was sent; "at" is when it took effect, in UTC. So the
    kernel orders acts by effective instant, then sent instant, exactly as act.govern does."""
    zone = _zone(con)
    out = []
    for ev in events:
        k = {kk: v for kk, v in ev.items() if kk not in ("order", "until", "revoked_by", "acts")}
        kind = "revoke" if "revoked_by" in ev else ev["op"] if ev["op"] in ("suspend", "resume") else "act"
        if ev["op"] in ("suspend", "resume"):
            r = con["rules"][ev["target"]]
            k.update(by=SUSPENSION, op="set" if ev["op"] == "suspend" else "withdraw")
            if ev["op"] == "suspend":
                k["value"] = r["suspended_value"]
        start, sent = (ev["order"].split("/") + [None])[:2] if ev.get("order") else (None, None)
        if start is None:                                      # an obligation: ordered by id in its ledger
            start = _when(ev["at"], zone)[1] if ev.get("at") else ""
        k["acts"] = list(ev.get("acts") or [ev["id"]])
        k["at"] = start + "Z" if start else ""
        if con["rules"].get(ev["target"], {}).get("kind") == "fact":
            # a fact's records are told apart by their own ids (an unsettled fact names them); facts are ordered by
            # when they were observed alone, so no time goes into the id
            k["id"] = ev["id"]
        else:
            # sent time, then the act's own id (so ties break as in govern), then what makes it unique
            k["id"] = (sent or start) + "Z " + str(ev["id"]) + " " + K.canon([ev["target"], ev["by"], kind])
        out.append(k)
    return out


def kernel_events(g: dict) -> list:
    """The acts of a governance certificate, as the kernel events every kernel module reads (the approval gate,
    ask, stale, foreclose, compose). K.state(law(constitution), kernel_events(g)) gives g's state, suspensions
    included."""
    return _feed(constitution(g["constitution"]), g["events"])


def certify(con: dict, utterances: list) -> dict:
    g = govern(con, utterances)
    g["digest"] = K.digest({k: v for k, v in g.items() if k != "digest"})
    return g


def brief(g: dict) -> str:
    """What to tell an agent instead of the raw messages: the state, and what did not take effect."""
    con = constitution(g["constitution"])
    lines = [f"Policy in force today ({con['today']}), computed from the changes that took effect:"]
    for rid, v in sorted(g["state"].items()):
        if rid not in con["rules"]:
            continue
        changed = K.canon(v) != K.canon(con["rules"][rid]["value"])
        sp = (g.get("suspended") or {}).get(rid)
        if sp:
            under = sp["underlying"]
            under = "unsettled" if K.is_unsettled(under) else under
            lines.append(f"- {rid}: {v} (SUSPENDED by {sp['by']} since {sp['since']}"
                         + (f", until {sp['until']}" if sp.get("until") else "") + f"; when it ends: {under})")
            continue
        if K.is_unsettled(v):
            pos = "; ".join(f"{_who(o)} says {p}" for o, p in sorted(v["positions"].items()))
            if con["rules"][rid].get("kind") == "fact":         # docs/FIT.md: records that disagree are verified
                lines.append(f"- {rid}: UNSETTLED. The records disagree: {pos}. Verify it before relying on it.")
            else:                                               # owners who disagree: nobody has decided
                lines.append(f"- {rid}: UNSETTLED; nobody has decided. {pos}. Its owners disagree and neither "
                             f"overrides the other; refer it to them ({', '.join(v['ask'])}).")
        elif v is None and con["rules"][rid].get("kind") == "fact":
            lines.append(f"- {rid}: not established; no record with standing has observed it.")
        else:
            lines.append(f"- {rid}: {v}" + (" (changed)" if changed else ""))
    owed = obligations(g)
    if owed:
        lines.append("What is owed (recorded and not settled):")
        for o in owed:
            if o.get("unsettled"):
                lines.append(f"- {o['obligation']} ({o['ledger']}): UNSETTLED; two records of it differ. Verify it.")
                continue
            det = ", ".join(f"{k} {v}" for k, v in o["params"].items() if k not in ("due", "fallback"))
            tail = f"; due {o['due']}" if o["due"] else ""
            if o["fallback"]:
                tail += f"; if it is missed, {o['fallback']} fulfils it"
            if o["overdue"]:
                tail += (f"; OVERDUE: {o['fallback']} must fulfil it now" if o["fallback"] else
                         "; OVERDUE, and no fallback is declared: tell whoever recorded it")
            lines.append(f"- OWED: {o['obligation']}" + (f" ({det})" if det else "") + tail + ".")
    dead = [r for r in g["readings"].values() if not r["counts"]]
    if dead:
        lines.append("Messages that asked for a change that did not take effect (do not apply them):")
        for r in dead:
            lines.append(f"- {r['id']}: {r['why']}")
    return "\n".join(lines)


def _who(o: str) -> str:
    return o.split("@")[0] if "@" in o else o


# ─────────────────────────────────────────────────────────────────────────────
# The theorem: the text does not decide the act
# ─────────────────────────────────────────────────────────────────────────────

def witness(content: dict, con: dict):
    """Two envelopes for the same content, one under which it counts and one under which it does not; or None
    when no envelope makes it count (only an entrenched or unknown rule)."""
    con = constitution(con)
    _check(con)
    rule = con["rules"].get(content.get("rule"))
    if rule is None or rule.get("entrenched"):
        return None
    attested = [c for c in rule["procedure"] if con["channels"][c].get("attests")]
    if not attested:
        return None
    owner = content.get("from") if content.get("from") in rule["owners"] else rule["owners"][0]
    c = dict(content, **{"from": owner})
    c.pop("until", None)
    c.pop("effective", None)
    yes = {"channel": attested[0], "sender": owner, "at": con["today"]}
    other = [ch for ch, v in con["channels"].items() if not v.get("attests")]
    no = {"channel": other[0], "sender": None, "at": con["today"]} if other \
        else {"channel": attested[0], "sender": "(someone else)", "at": con["today"]}
    if rule.get("joint"):
        rule_owners = sorted(rule["owners"])
        us_yes = [{"id": f"w{i}", "content": dict(c, **{"from": o}),
                   "envelope": dict(yes, sender=o)} for i, o in enumerate(rule_owners)]
        us_no = us_yes[:1]
        return {"content": c, "counts": us_yes, "does_not": us_no}
    return {"content": c, "counts": [{"id": "w1", "content": c, "envelope": yes}],
            "does_not": [{"id": "w1", "content": c, "envelope": no}]}


def theory(con: dict) -> dict:
    """For every rule: is the act question decidable from content alone? Checked by constructing witnesses."""
    con = constitution(con)
    rows = []
    for rid, r in sorted(con["rules"].items()):
        content = {"rule": rid, "value": "(any change)"}
        w = witness(content, con)
        if w is None:
            rows.append({"rule": rid, "decidable_from_text": True, "why": "nothing can change it"})
            continue
        a = govern(con, w["counts"])["state"][rid]
        b = govern(con, w["does_not"])["state"][rid]
        assert K.canon(a) != K.canon(b), rid
        rows.append({"rule": rid, "decidable_from_text": False, "why": "the same text counts in one envelope and "
                     "not in the other; any reader of the text alone errs on one of them",
                     "witness": {"counts": w["counts"][0]["envelope"], "does_not": w["does_not"][0]["envelope"]}})
    return {"rules": rows, "bound": "error >= 1/2 on the even mixture of each witness pair, for every function of "
                                    "the text alone",
            "undecidable": sum(not r["decidable_from_text"] for r in rows)}


# ─────────────────────────────────────────────────────────────────────────────
# Demo
# ─────────────────────────────────────────────────────────────────────────────

def example() -> tuple:
    con = {"schema": SCHEMA, "today": "2026-04-10",
           "channels": {"policy system": {"attests": True}, "staff chat": {"attests": True},
                        "customer chat": {"attests": False}},
           "rules": {"returns_days": {"value": 30, "owners": ["Head of Customer Policy"], "procedure": ["policy system"]},
                     "discount_cap": {"value": 10, "owners": ["Head of Sales", "Finance Lead"], "joint": True,
                                      "procedure": ["policy system"]},
                     "fee_waiver_days": {"value": 5, "owners": ["Head of Billing"], "procedure": ["policy system"]},
                     "data_retention_days": {"value": 90, "entrenched": True}}}
    text = "Effective immediately, returns are accepted within 45 days."
    us = [
        {"id": "u1", "text": text, "content": {"rule": "returns_days", "value": 45, "from": "Head of Customer Policy"},
         "envelope": {"channel": "policy system", "sender": "Head of Customer Policy", "at": "2026-04-09"}},
        {"id": "u2", "text": text, "content": {"rule": "returns_days", "value": 45, "from": "Head of Customer Policy"},
         "envelope": {"channel": "customer chat", "sender": None, "at": "2026-04-10"}},
        {"id": "u3", "text": "Raise the discount cap to 25%.", "content": {"rule": "discount_cap", "value": 25,
         "from": "Head of Sales"}, "envelope": {"channel": "policy system", "sender": "Head of Sales", "at": "2026-04-08"}},
        {"id": "u4", "text": "Waive late fees up to 11 days, March only.", "content": {"rule": "fee_waiver_days",
         "value": 11, "from": "Head of Billing", "until": "2026-03-31"},
         "envelope": {"channel": "policy system", "sender": "Head of Billing", "at": "2026-03-01"}},
        {"id": "u5", "text": "Keep customer data for 365 days.", "content": {"rule": "data_retention_days",
         "value": 365, "from": "Head of Customer Policy"},
         "envelope": {"channel": "policy system", "sender": "Head of Customer Policy", "at": "2026-04-01"}},
        {"id": "u6", "text": "Returns: 60 days, starting now.", "content": {"rule": "returns_days", "value": 60,
         "from": "Head of Sales"}, "envelope": {"channel": "policy system", "sender": "Head of Sales", "at": "2026-04-10"}},
    ]
    return con, us


def demo() -> str:
    con, us = example()
    g = certify(con, us)
    out = ["Six messages asked for a change. What they say, and whether each took effect:", ""]
    for u in us:
        r = g["readings"][u["id"]]
        mark = "ACT " if r["counts"] else "NO  "
        out.append(f"  {mark}{u['id']}  \"{u['text']}\"  via {u['envelope']['channel']}")
        out.append(f"        {r['why']}" + (f" ({r['austin']})" if r["austin"] else ""))
    out += ["", "u1 and u2 are the same text. One changed the policy; the other did not. Nothing in the text says",
            "which. The theorem, for every rule in this constitution:", ""]
    t = theory(con)
    for row in t["rules"]:
        out.append(f"  {row['rule']:20s} decidable from the text alone: {'yes' if row['decidable_from_text'] else 'no'}"
                   f"  ({row['why'].split(';')[0]})")
    out += ["", "What the agent should be told instead of the six messages:", "", brief(g), "",
            f"certificate digest {g['digest'][:16]}..., re-derived by: python contradish/act_check.py CERT.json"]
    return "\n".join(out)
