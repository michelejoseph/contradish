#!/usr/bin/env python3
"""
act_check.py -- re-derive a contradish act certificate (contradish.act_cert/2) with the standard library only.

It imports nothing from contradish. From the constitution and the utterances alone it recomputes, for each
utterance, whether it counts as an act and which condition failed, then the state from the acts, then the digest,
and rejects the certificate on any disagreement.

    python act_check.py CERT.json        exit 0 VERIFIED, 1 REJECTED
"""
import hashlib
import importlib.util
import json
import os
import sys

_ed = None


def _ed25519():
    """ed25519.py, loaded by path from beside this file (standard library only)."""
    global _ed
    if _ed is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ed25519.py")
        spec = importlib.util.spec_from_file_location("_act_ed25519", path)
        _ed = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_ed)
    return _ed


def signature_ok(u, key_hex):
    env = u.get("envelope") or {}
    msg = canon({"schema": "contradish.act_signature/1", "content": u.get("content") or {},
                 "channel": env.get("channel"), "at": env.get("at")}).encode("utf-8")
    try:
        return _ed25519().verify(bytes.fromhex(key_hex), msg, bytes.fromhex(env["signature"]))
    except (ValueError, TypeError, KeyError):
        return False

ORDER = ["no_rule", "entrenched", "insincere", "out_of_scope", "wrong_channel", "malformed", "not_yet", "lapsed"]


def zone(con):
    """The constitution's zone: UTC unless "timezone" names a fixed offset (+HH:MM) or an IANA zone."""
    import datetime
    name = con.get("timezone") or "UTC"
    if name in ("UTC", "Z"):
        return datetime.timezone.utc
    if len(name) == 6 and name[0] in "+-" and name[3] == ":":
        minutes = int(name[1:3]) * 60 + int(name[4:6])
        return datetime.timezone(datetime.timedelta(minutes=minutes if name[0] == "+" else -minutes))
    from zoneinfo import ZoneInfo
    return ZoneInfo(name)


class Malformed(Exception):
    pass


def when(s, con):
    """(calendar day in the constitution's zone, UTC sort key). Accepted: YYYY-MM-DD, or YYYY-MM-DDTHH:MM with
    optional :SS and .fraction (1 to 6 digits) and optional Z or +HH:MM/-HH:MM; ASCII digits only. A bare date is
    the start of that day in the zone; a time with no offset is read in the zone."""
    import datetime
    if not isinstance(s, str) or any(ch not in "0123456789-:T.Zz+" for ch in s):
        raise Malformed(s)
    date, _, rest = s.partition("T")
    parts = date.split("-")
    if len(parts) != 3 or [len(x) for x in parts] != [4, 2, 2] or not all(x.isdigit() for x in parts):
        raise Malformed(s)
    offset, clock = None, rest
    if rest:
        if rest[-1] in "Zz":
            offset, clock = "+00:00", rest[:-1]
        elif len(rest) > 6 and rest[-6] in "+-":
            offset, clock = rest[-6:], rest[:-6]
            if not (offset[1:3].isdigit() and offset[3] == ":" and offset[4:].isdigit()) \
                    or int(offset[1:3]) > 23 or int(offset[4:]) > 59:
                raise Malformed(s)
        seconds, _, fraction = clock.partition(".")
        hms = seconds.split(":")
        if len(hms) not in (2, 3) or any(len(x) != 2 or not x.isdigit() for x in hms):
            raise Malformed(s)
        if "." in clock and (len(hms) != 3 or not (1 <= len(fraction) <= 6) or not fraction.isdigit()):
            raise Malformed(s)
    elif "T" in s:
        raise Malformed(s)
    else:
        hms, fraction = ["00", "00"], ""
    try:
        t = datetime.datetime(int(parts[0]), int(parts[1]), int(parts[2]), int(hms[0]), int(hms[1]),
                              int(hms[2]) if len(hms) == 3 else 0, int(fraction.ljust(6, "0")) if fraction else 0)
    except ValueError:
        raise Malformed(s)
    if offset is None:
        t = t.replace(tzinfo=zone(con))
    else:
        minutes = int(offset[1:3]) * 60 + int(offset[4:6])
        t = t.replace(tzinfo=datetime.timezone(datetime.timedelta(minutes=minutes if offset[0] == "+" else -minutes)))
    day = t.astimezone(zone(con)).strftime("%Y-%m-%d") if rest else date
    return day, t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")


def revokers(r):
    if r.get("revoke") == "any_owner":
        return list(r["owners"])
    return list(r.get("revoke") or [])


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def normalize(con):
    """A constitution written as a kernel law (components, "initial") means the same as the short form (rules,
    "value")."""
    if "components" not in con:
        return con
    out = {k: v for k, v in con.items() if k not in ("components", "schema")}
    out["rules"], out["ledgers"] = {}, {}
    for cid, c in con["components"].items():
        if c.get("kind") == "ledger" and c.get("procedure"):
            out["ledgers"][cid] = {k: v for k, v in c.items() if k != "kind"}
            continue
        if c.get("kind", "rule") not in ("rule", "fact"):
            continue                       # budgets, grants, ledgers without a procedure: no act changes them
        r = {k: v for k, v in c.items() if k != "initial"}
        r["value"] = c.get("initial")
        out["rules"][cid] = r
    return out


def fact_merge(acts):
    """acts: list of (owner, at, id, value). The latest record wins; records of the same moment that disagree leave
    it unsettled."""
    if not acts:
        return None
    top = max(str(a[1] or "") for a in acts)
    at_top = [a for a in acts if str(a[1] or "") == top]
    if len({canon(a[3]) for a in at_top}) == 1:
        return at_top[0][3]
    return {"unsettled": True, "positions": {a[0] + "@" + str(a[2]): a[3] for a in at_top},
            "ask": sorted({a[0] for a in at_top}), "why": f"records of the same moment ({top or 'undated'}) disagree"}


def attested_sender(u, con):
    content, env = u.get("content") or {}, u.get("envelope") or {}
    attests = bool(con["channels"].get(env.get("channel"), {}).get("attests"))
    who = env.get("sender") if attests else None
    if env.get("signature") is not None:
        key = (con.get("keys") or {}).get(content.get("from"))
        if key is None or not signature_ok(u, key) or (who is not None and who != content.get("from")):
            return None
        who = content.get("from")
    if who is None or (content.get("from") is not None and content.get("from") != who):
        return None
    return who


def failed_obligation(u, con):
    """An obligation act: recorded or settled by someone with standing in that ledger, through its procedure."""
    content, env = u.get("content") or {}, u.get("envelope") or {}
    ledger = (con.get("ledgers") or {}).get(content.get("ledger"))
    if ledger is None or content.get("op") not in ("record", "settle") or not content.get("obligation"):
        return "no_rule"
    who = attested_sender(u, con)
    if who is None:
        return "insincere"
    if who not in ledger[content["op"]]:
        return "out_of_scope"
    if env.get("channel") not in ledger["procedure"]:
        return "wrong_channel"
    try:
        begins = when(content.get("effective") or env.get("at") or con["today"], con)[0]
        if content.get("due") is not None:
            when(content["due"], con)
    except Malformed:
        return "malformed"
    if begins > con["today"]:
        return "not_yet"
    return None


def ledger_state(acts):
    """acts: (id, op, obligation, params). Recorded minus settled; two different records of one obligation leave it
    unsettled; a settlement of nothing recorded is kept apart, never applied."""
    first, differing = {}, {}
    for i, op, ob, params in sorted(acts, key=lambda a: str(a[0])):
        if op != "record":
            continue
        if ob not in first:
            first[ob] = params
        elif canon(first[ob]) != canon(params):
            seen = differing.setdefault(ob, [first[ob]])
            if all(canon(x) != canon(params) for x in seen):
                seen.append(params)
    paid = sorted({a[2] for a in acts if a[1] == "settle"})
    out = {"open": {ob: p for ob, p in sorted(first.items()) if ob not in paid and ob not in differing},
           "settled": [ob for ob in paid if ob in first],
           "unmatched_settlements": [ob for ob in paid if ob not in first]}
    return out, differing


def failed_condition(u, con):
    content, env = u.get("content") or {}, u.get("envelope") or {}
    if content.get("ledger") is not None:
        return failed_obligation(u, con)
    rules, today = con["rules"], con["today"]
    rid = content.get("rule")
    if rid not in rules:
        return "no_rule"
    r = rules[rid]
    if r.get("entrenched"):
        return "entrenched"
    attests = bool(con["channels"].get(env.get("channel"), {}).get("attests"))
    who = env.get("sender") if attests else None
    if env.get("signature") is not None:
        key = (con.get("keys") or {}).get(content.get("from"))
        if key is None or not signature_ok(u, key) or (who is not None and who != content.get("from")):
            return "insincere"
        who = content.get("from")
    if who is None or (content.get("from") is not None and content.get("from") != who):
        return "insincere"
    op = content.get("op") or "set"
    channels = r["procedure"]
    if op == "set":
        allowed = r["owners"]
    elif op == "revoke":
        if not r.get("joint") or r.get("kind") == "fact":
            return "no_rule"
        allowed = revokers(r)
    elif op in ("suspend", "resume"):
        if r.get("kind") == "fact":
            return "no_rule"
        allowed = r.get("suspend") or []
        channels = r.get("emergency_procedure") or r["procedure"]
    else:
        return "no_rule"
    if who not in allowed:
        return "out_of_scope"
    if env.get("channel") not in channels:
        return "wrong_channel"
    try:
        begins = when(content.get("effective") or env.get("at") or today, con)[0]
        if env.get("at"):
            when(env["at"], con)
        ends = when(content["until"], con)[0] if content.get("until") is not None else None
    except Malformed:
        return "malformed"
    if begins > today:
        return "not_yet"
    if ends is not None and ends < today:
        return "lapsed"
    return None


def merge(rule, acts):
    """acts: list of (owner, at, id, value). Each owner's latest; agreement, else precedence, else unsettled."""
    last = {}
    for owner, at, i, v in acts:
        if owner not in last or (at, i) > last[owner][:2]:
            last[owner] = (at, i, v)
    if not last:
        return rule["value"]
    positions = {o: t[2] for o, t in last.items()}
    if len({canon(v) for v in positions.values()}) == 1:
        return next(iter(positions.values()))
    for o in rule.get("precedence") or []:
        if o in positions:
            return positions[o]
    return {"unsettled": True, "positions": positions, "ask": sorted(positions),
            "why": "owners of equal standing disagree; it is theirs to settle"}


def rederive(con, utterances):
    con = normalize(con)
    counted, verdicts, owed = {}, {}, {}
    for u in utterances:
        f = failed_condition(u, con)
        verdicts[u["id"]] = f
        if f is None and (u.get("content") or {}).get("ledger") is not None:
            c = u["content"]
            params = dict(c.get("params") or {})
            if c["op"] == "record":
                params.update({k: c[k] for k in ("due", "fallback") if c.get(k) is not None})
            owed.setdefault(c["ledger"], []).append((u["id"], c["op"], c["obligation"], params))
            continue
        if f is None:
            c, e = u["content"], u["envelope"]
            by = c.get("from") if e.get("signature") is not None else e["sender"]
            start = when(c.get("effective") or e.get("at") or con["today"], con)[1]
            sent = when(e["at"], con)[1] if e.get("at") else start
            key = start + "Z" if con["rules"][c["rule"]].get("kind") == "fact" else start + "/" + sent
            counted.setdefault(c["rule"], []).append((by, key, u["id"], c.get("value"), c.get("op") or "set",
                                                      c.get("effective") or e.get("at") or con["today"],
                                                      c.get("until")))
    state, suspended = {}, {}
    taken = {str(u.get("id")) for u in utterances}
    for rid, r in con["rules"].items():
        everything = sorted(counted.get(rid, []), key=lambda a: (a[1], a[2]))
        pauses = [a for a in everything if a[4] in ("suspend", "resume")]
        acts = [a[:4] for a in everything if a[4] == "set"]
        if r.get("joint"):
            # walk the proposals in time order; a decision forms whenever every owner's latest proposal agrees,
            # and stays until the next decision or a revocation by someone holding that right
            owners = sorted(r["owners"])
            last, decisions, used = {}, [], set()
            for owner, at, i, v, op, _, _ in [a for a in everything if a[4] in ("set", "revoke")]:
                if op == "revoke":
                    decisions.append(("+".join(owners), at, "revoke:" + i, r.get("revoke_to", r["value"])))
                    used.add(i)
                    last = {}
                    continue
                last[owner] = (i, v)
                if sorted(last) == owners and len({canon(t[1]) for t in last.values()}) == 1:
                    did = "+".join(sorted(t[0] for t in last.values()))
                    while did in taken:                  # a decision is never named like an utterance
                        did += "#joint"
                    decisions.append(("+".join(owners), at, did, v))
                    used.update(t[0] for t in last.values())
            for _, _, i, _ in acts:
                if i not in used:
                    verdicts[i] = "incomplete"
            acts = decisions
        state[rid] = fact_merge(acts) if r.get("kind") == "fact" else merge(r, acts)
        if pauses and pauses[-1][4] == "suspend":
            last = pauses[-1]
            suspended[rid] = {"by": last[0], "act": last[2], "since": last[5], "until": last[6],
                              "value": r["suspended_value"], "underlying": state[rid]}
            state[rid] = r["suspended_value"]
    for lid, ledger in (con.get("ledgers") or {}).items():
        v, differing = ledger_state(owed.get(lid, []))
        if differing:
            v["unsettled"] = {ob: {"unsettled": True, "positions": {str(i): p for i, p in enumerate(ps)},
                                   "ask": list(ledger["record"]), "why": "two records of the same obligation differ"}
                              for ob, ps in sorted(differing.items())}
        state[lid] = v
    return verdicts, state, suspended


def check(cert):
    problems = []
    if cert.get("schema") == "contradish.act_cert/1":
        return ["a contradish.act_cert/1 certificate: made under the semantics before December 2026 (same-day times "
                "compared as strings; a joint decision undone by an unmatched proposal); re-certify it, or check it "
                "with act_check.py from contradish 1.92 or earlier"]
    if cert.get("schema") != "contradish.act_cert/2":
        return ["not a contradish.act_cert/2 certificate"]
    body = {k: v for k, v in cert.items() if k != "digest"}
    if hashlib.sha256(canon(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        problems.append("the digest does not match the certificate's contents")
    try:
        verdicts, state, suspended = rederive(cert["constitution"], cert["utterances"])
    except Exception as exc:                                    # noqa: BLE001 (a constitution this cannot read)
        return problems + [f"cannot re-derive: {type(exc).__name__}: {exc}"]
    if canon(suspended) != canon(cert.get("suspended") or {}):
        problems.append(f"suspensions: recorded {canon(cert.get('suspended') or {})}, re-derived {canon(suspended)}")
    for i, f in verdicts.items():
        r = cert["readings"].get(i)
        if r is None:
            problems.append(f"{i}: no reading recorded")
        elif r["counts"] != (f is None) or r["failed"] != f:
            problems.append(f"{i}: recorded {r['failed'] or 'counts'}, re-derived {f or 'counts'}")
    if set(cert["readings"]) != set(verdicts):
        problems.append("readings name utterances that are not in the certificate")
    for rid, v in state.items():
        if canon(v) != canon(cert["state"].get(rid)):
            problems.append(f"{rid}: recorded {canon(cert['state'].get(rid))}, re-derived {canon(v)}")
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        cert = json.load(f)
    problems = check(cert)
    if problems:
        print("REJECTED")
        for p in problems:
            print("  " + p)
        return 1
    n = sum(r["counts"] for r in cert["readings"].values())
    print(f"VERIFIED  {n} of {len(cert['readings'])} utterances counted as acts; state re-derived")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
