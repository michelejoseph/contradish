#!/usr/bin/env python3
"""
act_check.py -- re-derive a contradish act certificate (contradish.act_cert/1) with the standard library only.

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

ORDER = ["no_rule", "entrenched", "insincere", "out_of_scope", "wrong_channel", "not_yet", "lapsed"]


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
    if str(content.get("effective") or env.get("at") or con["today"])[:10] > con["today"]:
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
    if who not in r["owners"]:
        return "out_of_scope"
    if env.get("channel") not in r["procedure"]:
        return "wrong_channel"
    begins = content.get("effective") or env.get("at") or today
    if str(begins)[:10] > today:          # compare dates: an act stamped today at 09:30 is in effect today
        return "not_yet"
    if content.get("until") is not None and str(content["until"])[:10] < today:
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
            counted.setdefault(c["rule"], []).append(
                (by, c.get("effective") or e.get("at") or con["today"], u["id"], c.get("value")))
    state = {}
    for rid, r in con["rules"].items():
        acts = counted.get(rid, [])
        if r.get("joint"):
            # A joint change takes effect when every owner's current position is the same value, and holds until
            # they agree again: a later proposal by one owner waits for the others and undoes nothing.
            owners = sorted(r["owners"])
            current, agreed, final = {}, set(), None
            for owner, at, i, v in sorted(acts, key=lambda a: (a[1], a[2])):
                current[owner] = (at, i, v)
                if sorted(current) == owners and len({canon(t[2]) for t in current.values()}) == 1:
                    final = dict(current)
                    agreed.update(t[1] for t in current.values())
            for _, _, i, _ in acts:
                if i not in agreed:
                    verdicts[i] = "incomplete"
            acts = [] if final is None else [("+".join(owners), max(t[0] for t in final.values()),
                                              "+".join(sorted(t[1] for t in final.values())),
                                              next(iter(final.values()))[2])]
        state[rid] = fact_merge(acts) if r.get("kind") == "fact" else merge(r, acts)
    for lid, ledger in (con.get("ledgers") or {}).items():
        v, differing = ledger_state(owed.get(lid, []))
        if differing:
            v["unsettled"] = {ob: {"unsettled": True, "positions": {str(i): p for i, p in enumerate(ps)},
                                   "ask": list(ledger["record"]), "why": "two records of the same obligation differ"}
                              for ob, ps in sorted(differing.items())}
        state[lid] = v
    return verdicts, state


def check(cert):
    problems = []
    if cert.get("schema") != "contradish.act_cert/1":
        return ["not a contradish.act_cert/1 certificate"]
    body = {k: v for k, v in cert.items() if k != "digest"}
    if hashlib.sha256(canon(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        problems.append("the digest does not match the certificate's contents")
    verdicts, state = rederive(cert["constitution"], cert["utterances"])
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
    if len(argv) != 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) == 2 else 2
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
