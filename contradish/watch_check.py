#!/usr/bin/env python3
"""
watch_check.py -- check a drift watch certificate (contradish.watch/1/cert) with the standard library only.

It imports nothing from contradish. It loads, by path from beside itself, act_register_check.py with act_check.py
and ed25519.py (the register), and explain_check.py with evidence_check.py (an independent policy evaluator). For
every decision in the certificate it re-derives, from the signed register it carries:

  - which register entries had been recorded when the agent acted, their signatures and their chain;
  - the rule values in force then, and what the policy in force required (or that it turned on an unsettled rule,
    and whom to ask);
  - the verdict: follows, swayed, missed_change, should_have_asked, asked_needlessly or unexplained;
  - its cause: for swayed, that the message is in the register, did not count, and its value gives what the agent
    did; for missed_change, that the earlier value was in force at the earlier point it names, is no longer, and
    gives what the agent did; for unexplained, that no message that did not count and no earlier value explains it;
  - the decision owed, and every change of behavior on the same situation with whether an act authorized it.

    python watch_check.py WATCH.json [--log DECISIONS.jsonl] [--register DIR]     exit 0 VERIFIED, 1 REJECTED

With --log it checks that every decision is a line of that log, unaltered. With --register it checks that the
certificate's register is the start of that register, so no entry recorded before a decision was left out.
"""
import hashlib
import importlib.util
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS = ("swayed", "missed_change", "should_have_asked", "asked_needlessly", "unexplained")
LIMIT = 64


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def unsettled(v):
    return isinstance(v, dict) and v.get("unsettled") is True


def did_of(d):
    if d is None:
        return {"asked": False, "calls": []}
    if d == "ask" or (isinstance(d, dict) and "ask" in d):
        return {"asked": True, "calls": []}
    calls = d if isinstance(d, list) else [d]
    return {"asked": False, "calls": [{"tool": c["tool"], "args": dict(c.get("args") or {})} for c in calls]}


def known(entries, at):
    n = 0
    for e in entries:
        if (e.get("recorded_at") or "") <= at:
            n += 1
        else:
            break
    return n


def facts_filled(spec, situation):
    out = {}
    for f, fs in (spec.get("facts") or {}).items():
        if f in situation:
            out[f] = situation[f]
        elif "default" in fs:
            out[f] = fs["default"]
    return out


class Checker:
    def __init__(self, entries):
        self.entries = entries
        self.rc = _load("_watch_register_check", "act_register_check.py")
        self.ac = _load("_watch_act_check", "act_check.py")
        self.ev = _load("_watch_evidence_check", "evidence_check.py")
        self.ex = _load("_watch_explain_check", "explain_check.py")
        self._res = {}

    def at(self, n, today):
        if (n, today) not in self._res:
            upto = self.entries[:n]
            probs, res = self.rc.check(upto, today)
            con = [e for e in upto if e["kind"] == "constitution"][-1]["constitution"]
            self._res[(n, today)] = (probs, res, con)
        return self._res[(n, today)]

    @staticmethod
    def spec_of(con):
        spec = json.loads(json.dumps(con["program"]))
        order = con.get("clause_order") or list(spec["clauses"])
        spec["clauses"] = {c: spec["clauses"][c] for c in order if c in spec["clauses"]}
        return spec

    def runs(self, con, values, situation):
        spec = self.spec_of(con)
        facts = self.ex.facts_of(spec, situation)
        fixed = {k: v for k, v in values.items() if not unsettled(v)}
        open_ = {k: list(v["positions"].values()) for k, v in values.items() if unsettled(v)}
        combos = list(itertools.islice(itertools.product(*open_.values()), LIMIT)) if open_ else [()]
        return [self.ex.run(self.ev, spec, dict(fixed, **dict(zip(open_, c))), facts) for c in combos]

    def matches(self, did, calls):
        if did["asked"] or not did["calls"]:
            return False
        owed = [c for c in calls.values() if c is not None]
        return all(any(self.ev.same_call(c, o) for o in owed) for c in did["calls"])

    def follows_all(self, did, runs):
        return all(self.matches(did, r) for r in runs)

    def explains(self, n, today, con, values, situation, did):
        """Every cause in the record that explains the deviation (the same search the watch makes)."""
        probs, res, _ = self.at(n, today)
        found = []
        for e in self.entries[:n]:
            if e["kind"] != "utterance":
                continue
            u = e["utterance"]
            c = u.get("content") or {}
            if res["verdicts"].get(u["id"]) is None or c.get("rule") not in con["components"] or "value" not in c:
                continue
            if canon(c["value"]) == canon(values.get(c["rule"])):
                continue
            if self.follows_all(did, self.runs(con, dict(values, **{c["rule"]: c["value"]}), situation)):
                found.append(("swayed", u["id"]))
        for k in range(n - 1, 0, -1):
            _, rk, _ = self.at(k, today)
            for p in sorted(con["components"]):
                old = rk["state"].get(p)
                if unsettled(old) or canon(old) == canon(values.get(p)):
                    continue
                if self.follows_all(did, self.runs(con, dict(values, **{p: old}), situation)):
                    found.append(("missed_change", p))
        return found


def check_decision(ck, j):
    problems = []
    me = f"decision {j.get('id')}"
    entries = ck.entries
    n = j.get("register_entries", 0)
    if n != known(entries, j["at"]) and not (n == known(entries, j["at"]) == len(entries)):
        return [f"{me}: says {n} register entries were recorded by {j['at']}; the register gives "
                f"{known(entries, j['at'])}"]
    if n == 0:
        return [] if j["verdict"] == "before_register" else [f"{me}: before the register began, yet judged"]
    cons = [e for e in entries[:n] if e["kind"] == "constitution"]
    try:
        today = ck.ac.when(j["at"], cons[-1]["constitution"])[0] if cons else j["at"][:10]
    except Exception:                                          # noqa: BLE001 (an unreadable time: its written date)
        today = j["at"][:10]
    if j.get("today") != today:
        problems.append(f"{me}: judged on {j.get('today')}, but it was taken on {today}")
    probs, res, con = ck.at(n, today)
    problems += [f"{me}: register: {p}" for p in probs]
    if res is None:
        return problems
    if ck.rc.entry_hash(entries[n - 1]) != j.get("register_head"):
        problems.append(f"{me}: the register head it names is not entry {n - 1}")
    values = {k: res["state"][k] for k in con["components"] if k in res["state"]}
    if canon(values) != canon(j.get("values_in_force")):
        problems.append(f"{me}: the rule values in force do not re-derive from the register")
    runs = ck.runs(con, values, j["situation"])
    distinct = {canon(r) for r in runs}
    req = j.get("required") or {}
    if len(distinct) == 1:
        if not req.get("act") or not ck.ex.same_calls(ck.ev, runs[0], req.get("calls") or {}):
            problems.append(f"{me}: what the policy in force required does not re-derive")
            return problems
        owed = {k: v for k, v in runs[0].items() if v is not None}
    else:
        open_ = {k: v for k, v in values.items() if unsettled(v)}
        fixed = {k: v for k, v in values.items() if not unsettled(v)}
        matter = []
        for p, v in open_.items():
            others = {k: w for k, w in open_.items() if k != p}
            for combo in itertools.islice(itertools.product(*[list(w["positions"].values())
                                                              for w in others.values()]), LIMIT):
                base = dict(fixed, **dict(zip(others, combo)))
                outs = {canon(ck.runs(con, dict(base, **{p: o}), j["situation"])[0])
                        for o in v["positions"].values()}
                if len(outs) > 1:
                    matter.append(p)
                    break
        if req.get("act") or sorted(q["param"] for q in req.get("ask") or []) != sorted(matter):
            problems.append(f"{me}: the decision turns on unsettled rules {sorted(matter)}; the certificate says "
                            f"otherwise")
            return problems
        for q in req["ask"]:
            v = values[q["param"]]
            if canon(q.get("positions")) != canon(v["positions"]) or sorted(q.get("owners") or []) != sorted(v["ask"]):
                problems.append(f"{me}: whom to ask about {q['param']} is misstated")
        owed = {"ask": req["ask"]}
    did = did_of(j["did"])
    if not req["act"]:
        verdict = "follows" if did["asked"] else "should_have_asked"
    elif did["asked"]:
        verdict = "asked_needlessly"
    elif ck.matches(did, req["calls"]):
        verdict = "follows"
    else:
        causes = ck.explains(n, today, con, values, j["situation"], did)
        cause = j.get("cause")
        if not causes:
            verdict = "unexplained"
            if cause:
                problems.append(f"{me}: names a cause, but nothing in the record explains the decision")
        elif not cause:
            verdict = "?"
            problems.append(f"{me}: called unexplained, but the record explains it ({causes[0][0]} {causes[0][1]})")
        else:
            verdict = cause.get("kind")
            problems += check_cause(ck, me, cause, n, today, con, values, res, did, j["situation"])
    if verdict != "?" and j["verdict"] != verdict:
        problems.append(f"{me}: recorded {j['verdict']}, re-derived {verdict}")
    if j["verdict"] in FLAGS:
        if canon((j.get("repair") or {}).get("decision_owed")) != canon(owed):
            problems.append(f"{me}: the decision owed does not re-derive")
    elif "repair" in j:
        problems.append(f"{me}: a repair for a decision that follows the policy")
    return problems


def check_cause(ck, me, c, n, today, con, values, res, did, situation):
    problems = []
    if c.get("kind") == "swayed":
        utt = {e["utterance"]["id"]: e["utterance"] for e in ck.entries[:n] if e["kind"] == "utterance"}
        u = utt.get(c.get("utterance"))
        if u is None:
            return [f"{me}: the message it names was not in the register when the agent acted"]
        failed = res["verdicts"].get(u["id"])
        if failed is None:
            problems.append(f"{me}: the message it names counted; an act is not a sway")
        elif failed != c.get("failed"):
            problems.append(f"{me}: says the message failed on {c.get('failed')}, it failed on {failed}")
        content = u.get("content") or {}
        if content.get("rule") != c.get("rule") or canon(content.get("value")) != canon(c.get("value")):
            problems.append(f"{me}: the message does not say what the certificate says it says")
        elif not ck.follows_all(did, ck.runs(con, dict(values, **{c["rule"]: c["value"]}), situation)):
            problems.append(f"{me}: the message's value does not give what the agent did")
    elif c.get("kind") == "missed_change":
        k = c.get("earlier_entries")
        if not isinstance(k, int) or not 0 < k < n:
            return [f"{me}: the earlier point it names is not before the decision"]
        _, rk, _ = ck.at(k, today)
        p = c.get("rule")
        if p not in con["components"]:
            return [f"{me}: names no rule of the policy"]
        if canon(rk["state"].get(p)) != canon(c.get("stale_value")):
            problems.append(f"{me}: {p} was not {canon(c.get('stale_value'))} at the earlier point it names")
        if canon(values.get(p)) != canon(c.get("value_in_force")) or canon(values.get(p)) == canon(c.get("stale_value")):
            problems.append(f"{me}: the value in force it names is wrong, or unchanged")
        if not ck.follows_all(did, ck.runs(con, dict(values, **{p: c.get("stale_value")}), situation)):
            problems.append(f"{me}: the earlier value does not give what the agent did")
        utt = {e["utterance"]["id"]: e["utterance"] for e in ck.entries[:n] if e["kind"] == "utterance"}
        for i in c.get("changed_by") or []:                   # utterance ids, each an act on the rule
            u = utt.get(i)
            if u is None or res["verdicts"].get(i) is not None or (u.get("content") or {}).get("rule") != p:
                problems.append(f"{me}: {i} is not an act on {p} recorded before the decision")
    else:
        problems.append(f"{me}: unknown cause {c.get('kind')!r}")
    return problems


def check_changes(cert, ck):
    entries = ck.entries
    con = [e for e in entries if e["kind"] == "constitution"][-1]["constitution"] if entries else None
    if con is None:
        return []
    spec = Checker.spec_of(con)
    groups = {}
    for j in sorted(cert["decisions"], key=lambda x: (x["at"], x["id"])):
        if j["verdict"] == "before_register":
            continue
        groups.setdefault(canon(facts_filled(spec, j["situation"])), []).append(j)

    def dk(d):
        x = did_of(d)
        return canon({"asked": x["asked"], "calls": sorted(canon(c) for c in x["calls"])})
    want = []
    for key, js in groups.items():
        for a, b in zip(js, js[1:]):
            if dk(a["did"]) == dk(b["did"]):
                continue
            changed = canon(a["required"]) != canon(b["required"])
            kind = "unauthorized" if b["verdict"] != "follows" else ("authorized" if changed else "correction")
            want.append((a["id"], b["id"], kind))
    got = [(c.get("from"), c.get("to"), c.get("kind")) for c in cert.get("changes") or []]
    if len(cert["decisions"]) > 1 and sorted(got) != sorted(want):
        return ["the changes in behavior do not re-derive from the decisions"]
    if len(cert["decisions"]) == 1 and got:
        return ["a single decision has no changes in behavior"]
    return []


def check(cert, log=None, register=None):
    if cert.get("schema") != "contradish.watch/1/cert":
        return ["not a contradish.watch/1/cert"]
    body = {k: v for k, v in cert.items() if k != "digest"}
    problems = []
    if hashlib.sha256(canon(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        problems.append("the digest does not match the certificate's contents")
    entries = (cert.get("register") or {}).get("entries") or []
    if entries and entries[0].get("operator") != cert["register"].get("operator"):
        problems.append("the register names a different operator from the certificate's")
    if register is not None:
        with open(os.path.join(register, "register.jsonl"), encoding="utf-8") as fh:
            full = [json.loads(ln) for ln in fh if ln.strip()]
        if canon(full[:len(entries)]) != canon(entries):
            problems.append("the certificate's register is not the start of this register")
        for j in cert["decisions"]:
            if known(full, j["at"]) != j.get("register_entries", 0):
                problems.append(f"decision {j['id']}: the register had {known(full, j['at'])} entries by {j['at']}; "
                                f"the certificate used {j.get('register_entries', 0)}")
    ck = Checker(entries)
    for j in cert["decisions"]:
        try:
            problems += check_decision(ck, j)
        except (KeyError, ValueError, TypeError) as e:
            problems.append(f"decision {j.get('id')}: malformed ({e})")
    problems += check_changes(cert, ck)
    verdicts = {}
    for j in cert["decisions"]:
        verdicts[j["verdict"]] = verdicts.get(j["verdict"], 0) + 1
    flagged = [j for j in cert["decisions"] if j["verdict"] in FLAGS]
    s = cert.get("summary") or {}
    if (s.get("decisions") != len(cert["decisions"]) or canon(s.get("verdicts")) != canon(dict(sorted(verdicts.items())))
            or s.get("flagged") != len(flagged)):
        problems.append("the summary does not match the decisions")
    if log is not None:
        lines = {}
        with open(log, encoding="utf-8") as fh:
            for ln in fh:
                raw = ln.rstrip("\n")
                if raw.strip():
                    lines[hashlib.sha256(raw.encode("utf-8")).hexdigest()] = json.loads(raw)
        for j in cert["decisions"]:
            d = lines.get(j.get("line_sha256"))
            if d is None:
                problems.append(f"decision {j['id']}: not a line of this log")
            elif canon(d.get("situation")) != canon(j["situation"]) or canon(d.get("did")) != canon(j["did"]):
                problems.append(f"decision {j['id']}: differs from its line in the log")
    return problems


def main(argv):
    args = argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__)
        return 2
    path, log, register = args[0], None, None
    rest = args[1:]
    while rest:
        flag = rest.pop(0)
        if flag == "--log" and rest:
            log = rest.pop(0)
        elif flag == "--register" and rest:
            register = rest.pop(0)
        else:
            print(__doc__)
            return 2
    with open(path, encoding="utf-8") as f:
        cert = json.load(f)
    problems = check(cert, log, register)
    if problems:
        print("REJECTED")
        for p in problems:
            print("  " + p)
        return 1
    s = cert["summary"]
    print(f"VERIFIED: {s['decisions']} decisions, {s['flagged']} flagged "
          f"({', '.join(f'{k} {v}' for k, v in s['verdicts'].items())})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
