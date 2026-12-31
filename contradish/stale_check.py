"""
Independent checker for contradish.recheck_cert/1 (docs/STALE.md). Standard library only; imports nothing from
contradish. It loads ask_check.py (which loads kernel_check.py) from the same folder.

  python stale_check.py CERT.json

For every stamped decision it re-derives, from the law, the tables and the events with their times:
  - what the agent knew at its stated moment, and that the stamp records exactly that and what it gives (MISRECORDED);
  - what should have been decided then, from everything now known about that moment (STALE, SHOULD_HAVE_ASKED);
  - what would be decided now (SUPERSEDED);
  - the named events: that, with what the agent knew, they give the stated outcome, and that none can be dropped.
"""
import datetime
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ask_for_stale", os.path.join(_here, "ask_check.py"))
AC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(AC)
KC = AC.KC


_t = importlib.util.spec_from_file_location("_act_for_stale", os.path.join(_here, "act_check.py"))
ACT = importlib.util.module_from_spec(_t)
_t.loader.exec_module(ACT)
ZONE = [None]          # the law's "timezone" while a certificate is checked (UTC when absent)


def utc(x):
    """A time read as act_check reads it (a date is midnight in the law's zone; a time with no offset is in that
    zone), as a UTC string ending in Z."""
    if x is None or x == "":
        return ""
    try:
        return ACT.when(str(x).strip(), {"timezone": ZONE[0]})[1][:19] + "Z"
    except ACT.Malformed:
        raise ValueError(f"not a time: {x!r}")


def when_true(e):
    return max(utc(e.get("at")), utc(e.get("effective_from")))


def when_known(e):
    return utc(e.get("known_at")) or utc(e.get("at"))


def pick(events, valid, known_by=None):
    v = utc(valid)
    k = utc(known_by) if known_by else None
    return [e for e in events if when_true(e) <= v and (k is None or when_known(e) <= k)]


def outcome(law, tables, events, action):
    """("ACT", decision) or ("ASK", sorted necessary questions, {question: whom})."""
    vals, _ = KC.derive(law, events)
    qs = AC.questions(law, vals)
    env = {n: v for n, v in vals.items() if n not in qs and law["components"][n]["kind"] in ("rule", "fact")}
    env.update({k: v for k, v in (action.get("situation") or {}).items()   # a governed value supplied with the action counts for nothing
                if law["components"].get(k, {}).get("kind") not in ("rule", "fact")})
    t = tables[action["table"]]
    mine = [r for r in (action.get("reads") or AC.reads_of(t)) if r in qs]
    blind = [n for n in mine if qs[n]["answers"] is None]
    if blind:
        return ("ASK", blind, {n: qs[n]["ask"] for n in blind})
    doms = [qs[n]["answers"] for n in mine]
    grid = AC.outcome(t, env, mine, doms)
    if len({AC.cj(v) for v in grid.values()}) <= 1:
        return ("ACT", next(iter(grid.values())) if grid else AC.table(t, env))
    nec = [mine[i] for i in AC.needed(grid, doms)]
    return ("ASK", nec, {n: qs[n]["ask"] for n in nec})


def same_outcome(a, b):
    return a[0] == b[0] and (AC.cj(a[1]) == AC.cj(b[1]) if a[0] == "ACT" else True)


def smallest(law, tables, base, late, action, want):
    keep, changed = list(late), True
    while changed:
        changed = False
        for e in list(keep):
            trial = [x for x in keep if x is not e]
            if want(outcome(law, tables, base + trial, action)):
                keep, changed = trial, True
    return keep


def expected(law, tables, events, st, now):
    at = utc(st["decided_at"])
    action = st["action"]
    by = {str(e["id"]): e for e in events}
    knew = sorted(str(e["id"]) for e in pick(events, at, at))
    missing = [i for i in st["basis"] if i not in by]
    basis = [by[i] for i in st["basis"] if i in by]
    was = outcome(law, tables, basis, action)
    digest = hashlib.sha256(json.dumps(sorted(st["basis"])).encode()).hexdigest()
    stated = ("ACT", st["decision"]) if st["verdict"] == "ACT" else ("ASK",)
    if missing or knew != sorted(st["basis"]) or digest != st.get("basis_digest") or was[0] != st["verdict"] \
            or (was[0] == "ACT" and AC.cj(was[1]) != AC.cj(st["decision"])):
        return {"verdict": "MISRECORDED"}
    should = pick(events, at)
    late = [e for e in should if str(e["id"]) not in set(st["basis"])]
    full = outcome(law, tables, should, action)
    if full[0] == "ASK" and st["verdict"] == "ACT":
        named = smallest(law, tables, basis, late, action, lambda o: o[0] == "ASK")
        return {"verdict": "SHOULD_HAVE_ASKED", "questions": full[1],
                "ask": sorted({p for q in full[1] for p in full[2].get(q, [])}),
                "late_events": [str(e["id"]) for e in named]}
    if not same_outcome(full, stated) or full[0] != st["verdict"]:
        named = smallest(law, tables, basis, late, action, lambda o: same_outcome(o, full))
        return {"verdict": "STALE", "should_have_been": full[1] if full[0] == "ACT" else None,
                "late_events": [str(e["id"]) for e in named]}
    now = utc(now) if now else max([when_true(e) for e in events] + [at])
    if now > at:
        cur = outcome(law, tables, pick(events, now), action)
        if not same_outcome(cur, stated) or cur[0] != st["verdict"]:
            since = [e for e in pick(events, now) if when_true(e) > at]
            named = smallest(law, tables, should, since, action, lambda o: same_outcome(o, cur))
            return {"verdict": "SUPERSEDED", "now_decision": cur[1] if cur[0] == "ACT" else None,
                    "since": [str(e["id"]) for e in named]}
    return {"verdict": "STANDS"}


def check(cert):
    probs = []
    if cert.get("schema") != "contradish.recheck_cert/1":
        return ["not a contradish.recheck_cert/1"]
    body = {k: v for k, v in cert.items() if k != "digest"}
    if hashlib.sha256(AC.cj(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    law, tables, events = cert["law"], cert["tables"], cert["events"]
    ZONE[0] = law.get("timezone")
    results = cert["result"]["results"]
    if len(results) != len(cert["stamps"]):
        return probs + ["one result per stamp is required"]
    counts = {}
    for st, r in zip(cert["stamps"], results):
        want = expected(law, tables, events, st, cert.get("now"))
        counts[want["verdict"]] = counts.get(want["verdict"], 0) + 1
        aid = st["action"]["id"]
        if r.get("verdict") != want["verdict"]:
            probs.append(f"{aid}: {want['verdict']}, not {r.get('verdict')}")
            continue
        for k in ("should_have_been", "now_decision", "questions", "ask"):
            if k in want and AC.cj(r.get(k)) != AC.cj(want[k]):
                probs.append(f"{aid}: {k} is {AC.cj(want[k])}")
        for k in ("late_events", "since"):
            if k in want and [str(e.get("id")) for e in r.get(k, [])] != want[k]:
                probs.append(f"{aid}: the events named are {want[k]}")
    for v, n in counts.items():
        if cert["result"]["counts"].get(v) != n:
            probs.append(f"the counts say {cert['result']['counts'].get(v)} {v}, not {n}")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python stale_check.py CERT.json")
        return 2
    with open(a[0], encoding="utf-8") as f:
        cert = json.load(f)
    probs = check(cert)
    if probs:
        print("REJECTED")
        for p in probs[:20]:
            print("  " + p)
        return 1
    c = cert["result"]["counts"]
    print("VERIFIED  " + ", ".join(f"{n} {v.lower().replace('_', ' ')}" for v, n in c.items() if n)
          + "; every verdict and every named event re-derived")
    return 0


if __name__ == "__main__":
    sys.exit(main())
