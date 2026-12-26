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
    not_yet        G.2  it takes effect after today
    lapsed         G.2  it stopped being in force before today
    incomplete     B.2  a jointly owned rule, and not every owner has made the same change (decided over the set)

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

from contradish import kernel as K

SCHEMA = "contradish.constitution/1"
CERT = "contradish.act_cert/1"
CONDITIONS = ("no_rule", "entrenched", "insincere", "out_of_scope", "wrong_channel", "not_yet", "lapsed",
              "incomplete")
AUSTIN = {"no_rule": "A.1", "entrenched": "A.1", "insincere": "G.1", "out_of_scope": "A.2",
          "wrong_channel": "B.1", "not_yet": "G.2", "lapsed": "G.2", "incomplete": "B.2"}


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
    if not isinstance(con.get("today"), str) or len(con["today"]) != 10:
        errs.append('a constitution needs "today" as YYYY-MM-DD')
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
        if not r.get("procedure"):
            errs.append(f"{rid}: a rule needs a procedure (the channels through which it is changed)")
        for c in r.get("procedure") or []:
            if c not in chans:
                errs.append(f"{rid}: procedure names an unknown channel {c!r}")
    return errs


def _check(con: dict):
    errs = validate(con)
    if errs:
        raise ValueError("; ".join(errs))


def count(u: dict, con: dict) -> dict:
    """Whether one utterance counts as an act, before joint ownership (which is decided over the set)."""
    con = constitution(con)
    _check(con)
    return _count(u, con)


def _count(u: dict, con: dict) -> dict:
    """count() on a constitution already in short form and validated (govern checks it once, not per utterance)."""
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
    sender, why = _sender(u, con)
    if sender is None:
        return no("insincere", why)
    if sender not in rule["owners"]:
        return no("out_of_scope", f"{sender} does not own {c['rule']} (owners: {', '.join(rule['owners'])})")
    if e.get("channel") not in rule["procedure"]:
        return no("wrong_channel", f"{c['rule']} is changed through {', '.join(rule['procedure'])}, "
                                   f"not '{e.get('channel')}'")
    start = c.get("effective") or e.get("at") or today
    if _day(start) > today:
        return no("not_yet", f"it takes effect on {start}, after today ({today})")
    if c.get("until") is not None and _day(c["until"]) < today:
        return no("lapsed", f"it was in force until {c['until']}; today is {today}")
    return {"id": u["id"], "counts": True, "failed": None, "austin": None, "why": "every condition holds",
            "attested_by": "signature" if e.get("signature") is not None else "channel",
            "event": {"id": u["id"], "target": c["rule"],
                      "op": "observe" if rule.get("kind") == "fact" else "set", "by": sender, "value": c.get("value"),
                      "at": start}}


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
    if _day(start) > con["today"]:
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
            over = due is not None and due < con["today"]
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
    for lid, L in (con.get("ledgers") or {}).items():
        comps[lid] = {"kind": "ledger", "record": list(L["record"]), "settle": list(L["settle"])}
    for cid, c in (con.get("carried") or {}).items():
        comps[cid] = copy.deepcopy(c)
    return {"schema": K.SCHEMA, "components": comps}


def govern(con: dict, utterances: list) -> dict:
    """Read every utterance, then compute the state from the acts alone (kernel K1 to K4 hold over them)."""
    original = con
    con = constitution(con)
    _check(con)
    ids = [u.get("id") for u in utterances]
    if None in ids or len(set(ids)) != len(ids):
        raise ValueError("every utterance needs an id, and ids must be distinct")
    readings = {u["id"]: _count(u, con) for u in utterances}
    events = []
    for rid, r in sorted(con["rules"].items()):
        mine = [readings[u["id"]] for u in utterances if readings[u["id"]]["counts"]
                and readings[u["id"]]["event"]["target"] == rid]
        if not r.get("joint"):
            events += [m["event"] for m in mine]
            continue
        agreed, last, pending = joint_agreements(sorted(r["owners"]), [m["event"] for m in mine])
        if last is not None:
            events.append({"id": "+".join(sorted(ev["id"] for ev in last.values())), "target": rid,
                           "op": "observe" if r.get("kind") == "fact" else "set", "by": "+".join(sorted(r["owners"])),
                           "value": next(iter(last.values()))["value"], "at": max(ev["at"] for ev in last.values())})
        for m in mine:
            if m["id"] not in agreed:
                readings[m["id"]] = {"id": m["id"], "counts": False, "failed": "incomplete", "austin": "B.2",
                                     "why": pending[m["id"]]}
    events += [readings[u["id"]]["event"] for u in utterances if readings[u["id"]]["counts"]
               and readings[u["id"]]["event"]["target"] in (con.get("ledgers") or {})]
    st = K.state(_law(con), events)
    return {"schema": CERT, "constitution": copy.deepcopy(original), "utterances": copy.deepcopy(utterances),
            "readings": dict(sorted(readings.items())), "state": st["values"], "unsettled": st["unsettled"],
            "events": sorted(events, key=lambda e: e["id"])}


def joint_agreements(owners: list, events: list) -> tuple:
    """A jointly owned rule changes when every owner's current position (their latest change, by when they made
    it) is the same value; it then holds until the owners agree again. A proposal one owner makes later does not
    undo a change they all made: it waits for the others. Decided over the set of acts (sorted by when, then id),
    so arrival order never matters.

    Returns (ids of every act that was part of an agreement, the positions of the last agreement or None, and for
    every other act why it has not taken effect)."""
    pos, agreed, last = {}, set(), None
    for ev in sorted(events, key=lambda e: (e["at"], e["id"])):
        pos[ev["by"]] = ev
        if set(pos) == set(owners) and len({K.canon(p["value"]) for p in pos.values()}) == 1:
            last = dict(pos)
            agreed |= {p["id"] for p in pos.values()}
    pending = {}
    for ev in events:
        if ev["id"] in agreed:
            continue
        mine = pos.get(ev["by"])
        if mine is not None and mine["id"] != ev["id"]:
            pending[ev["id"]] = (f"jointly owned by {', '.join(owners)}; superseded by {ev['by']}'s later change "
                                 f"({mine['id']}) before every owner had made it")
            continue
        missing = [o for o in owners if o not in pos or K.canon(pos[o]["value"]) != K.canon(ev["value"])]
        pending[ev["id"]] = f"jointly owned by {', '.join(owners)}; not yet made by {', '.join(missing)}"
    return agreed, last, pending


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


def _day(when) -> str:
    """The date part of a date or a timestamp: an act stamped 2026-04-10T09:30:00Z is in effect on 2026-04-10, not
    after it. ("today" is a date, so comparing the full timestamp would put every act of today in the future.)"""
    return str(when)[:10]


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
