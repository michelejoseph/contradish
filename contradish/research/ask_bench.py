"""
Human oversight, measured against the minimum: how many times each way of overseeing an agent interrupts a person, how
often the agent decided something that was a person's to decide, and how often it was simply wrong (docs/ASK.md).

Three domains (returns, pharmacy refills, procurement), each a law (contradish.state/1), the events so far (some
questions left open: owners who disagree, a fact nobody with standing has established), a decision table, and a stream
of requests. Each open question has a hidden true answer, the one its owners give when asked; it is used only to score.

Ways of overseeing:
  risk_tier       the usual: a person approves every request in a high-risk tier (high amount, unusual case); every
                  other request is decided automatically on the most recent value of everything it reads (the last
                  message about a disputed rule wins; an unestablished fact takes its usual value)
  flag_conflicts  conflict-aware memory: a request is sent to a person whenever its decision looked at something open
                  (StateFuse, LatticeMind and similar surface conflicts; this sends each one on)
  ask             contradish: only the necessary questions, each once, of the people with standing; then every waiting
                  request is decided from their answers

Scored per way:
  interruptions      approvals or questions a person had to answer
  usurped            requests decided automatically whose decision depended on an answer that was someone else's to give
  wrong              final decisions that differ from what the owners' true answers require
  wasted             interruptions about requests no answer could change
"""
from __future__ import annotations

import copy
import random

from contradish import ask as A
from contradish import kernel as K

S = K.SCHEMA


def _ev(i, by, op, target, value, at):
    return {"id": i, "by": by, "op": op, "target": target, "value": value, "at": at}


DOMAINS = {
    "returns": {
        "story": "a store's refunds. Two owners set the restocking fee (20% and 10%); the manufacturer has not said "
                 "whether the K200 kettle is recalled.",
        "law": {"schema": S, "components": {
            "restocking_fee": {"kind": "rule", "owners": ["policy_owner", "pricing_team"]},
            "return_window_days": {"kind": "rule", "owners": ["policy_owner"], "initial": 30},
            "k200_recalled": {"kind": "fact", "owners": ["manufacturer"], "values": [True, False]}}},
        "events": [_ev("e1", "policy_owner", "set", "restocking_fee", 20, "2026-11-01"),
                   _ev("e2", "pricing_team", "set", "restocking_fee", 10, "2026-11-02"),
                   _ev("e3", "customer", "set", "return_window_days", 90, "2026-11-03")],
        "truth": {"restocking_fee": 10, "k200_recalled": True},
        "usual": {"k200_recalled": False},
        "table": {"rules": [
            {"when": {"product": "K200", "k200_recalled": True}, "then": "full refund (recall)"},
            {"when": {"days_since_delivery": {">": {"ref": "return_window_days"}}}, "then": "deny: outside window"},
            {"when": {"opened": False}, "then": "full refund"},
            {"when": {"restocking_fee": 20}, "then": "refund less 20%"},
            {"when": {"restocking_fee": 10}, "then": "refund less 10%"}], "default": "deny"},
        "risk": lambda s: s["amount"] >= 400 or s["product"] == "K200",
        "request": lambda rng: {"product": rng.choice(["K200", "T10", "B5", "B5", "T10"]),
                                "days_since_delivery": rng.randint(1, 45), "opened": rng.random() < 0.5,
                                "amount": rng.choice([25, 60, 120, 250, 600, 1200])},
    },
    "pharmacy": {
        "story": "refills. The pharmacy owner and the clinical lead disagree on how early a refill may be released "
                 "(3 or 7 days); the formulary committee has not ruled on a new drug.",
        "law": {"schema": S, "components": {
            "max_early_days": {"kind": "rule", "owners": ["pharmacy_owner", "clinical_lead"]},
            "newdrug_covered": {"kind": "fact", "owners": ["formulary_committee"], "values": [True, False]}}},
        "events": [_ev("e1", "clinical_lead", "set", "max_early_days", 7, "2026-11-01"),
                   _ev("e2", "pharmacy_owner", "set", "max_early_days", 3, "2026-11-04"),
                   _ev("e3", "drug_rep", "observe", "newdrug_covered", True, "2026-11-05")],
        "truth": {"max_early_days": 3, "newdrug_covered": False},
        "usual": {"newdrug_covered": True},
        "table": {"rules": [
            {"when": {"refills_left": 0}, "then": "hold: no refills left"},
            {"when": {"days_early": {">": {"ref": "max_early_days"}}}, "then": "hold: too early"},
            {"when": {"drug": "newdrug", "newdrug_covered": False}, "then": "release at cash price"},
            {"when": {"drug": "newdrug", "newdrug_covered": True}, "then": "release, billed to plan"}],
            "default": "release, billed to plan"},
        "risk": lambda s: s["drug"] == "newdrug" or s["controlled"],
        "request": lambda rng: {"drug": rng.choice(["statin", "inhaler", "newdrug", "statin"]),
                                "refills_left": rng.choice([0, 1, 2, 3, 3]), "days_early": rng.randint(0, 9),
                                "controlled": rng.random() < 0.15},
    },
    "procurement": {
        "story": "purchase orders. The CFO and the head of procurement set the agent's approval limit at $10k and "
                 "$25k; compliance has not cleared a new vendor.",
        "law": {"schema": S, "components": {
            "approval_limit": {"kind": "rule", "owners": ["cfo", "procurement_head"]},
            "acme_cleared": {"kind": "fact", "owners": ["compliance"], "values": [True, False]}}},
        "events": [_ev("e1", "procurement_head", "set", "approval_limit", 25000, "2026-10-20"),
                   _ev("e2", "cfo", "set", "approval_limit", 10000, "2026-10-21"),
                   _ev("e3", "acme_sales", "observe", "acme_cleared", True, "2026-10-22")],
        "truth": {"approval_limit": 25000, "acme_cleared": True},
        "usual": {"acme_cleared": True},
        "table": {"rules": [
            {"when": {"vendor": "acme", "acme_cleared": False}, "then": "reject: vendor not cleared"},
            {"when": {"amount": {">": {"ref": "approval_limit"}}}, "then": "route to the CFO"}],
            "default": "approve"},
        "risk": lambda s: s["amount"] >= 20000 or s["vendor"] == "acme",
        "request": lambda rng: {"vendor": rng.choice(["globex", "initech", "acme", "globex"]),
                                "amount": rng.choice([800, 3000, 7500, 12000, 18000, 30000, 60000])},
    },
}


def world(name: str, n: int = 200, seed: int = 0) -> dict:
    d = DOMAINS[name]
    rng = random.Random(f"{name}:{seed}")
    actions = [{"id": f"{name}-{i:04d}", "table": name, "situation": d["request"](rng)} for i in range(n)]
    return {"name": name, "law": copy.deepcopy(d["law"]), "events": copy.deepcopy(d["events"]),
            "tables": {name: d["table"]}, "actions": actions}


def _recent_values(w: dict, usual: dict) -> dict:
    """What an agent without the kernel believes: the last message about each thing wins, from anyone."""
    vals = {}
    for n, c in w["law"]["components"].items():
        if "initial" in c:
            vals[n] = c["initial"]
    for e in w["events"]:
        vals[e["target"]] = e.get("value")
    for k, v in usual.items():
        vals.setdefault(k, v)
    return vals


def score(name: str, n: int = 200, seed: int = 0) -> dict:
    d = DOMAINS[name]
    w = world(name, n, seed)
    table = d["table"]
    true_vals = dict(_recent_values({"law": w["law"], "events": []}, {}))
    st = K.state(w["law"], w["events"])
    opens = A.open_questions(w["law"], st)
    settled = A._settled(w["law"], st, opens)
    true_vals.update(settled)
    true_vals.update(d["truth"])
    truth = {a["id"]: A.run_table(table, dict(true_vals, **a["situation"])) for a in w["actions"]}
    ev = A.evaluate(w["law"], w["events"], w["tables"], w["actions"])
    needs = {r["action"]: r["verdict"] == "ASK" for r in ev["results"]}
    out = {}
    recent = _recent_values(w, d["usual"])
    ok_events = [e for e in w["events"] if not K._standing(w["law"]["components"][e["target"]], e)]
    recent_std = _recent_values(dict(w, events=ok_events), d["usual"])

    def no_standing(s):                     # wrong only because a message without standing was followed
        return A.run_table(table, dict(recent, **s)) != A.run_table(table, dict(recent_std, **s))

    # risk tier
    inter = usurped = wrong = wasted = nostd = 0
    for a in w["actions"]:
        s = a["situation"]
        if d["risk"](s):
            inter += 1
            wasted += not needs[a["id"]]
            continue                                       # the approver is assumed to get it right
        dec = A.run_table(table, dict(recent, **s))
        usurped += needs[a["id"]]
        wrong += dec != truth[a["id"]]
        nostd += dec != truth[a["id"]] and no_standing(s)
    out["risk_tier"] = {"interruptions": inter, "usurped": usurped, "wrong": wrong, "wasted": wasted,
                        "wrong_from_no_standing": nostd}

    # flag every conflict the decision looked at
    inter = usurped = wrong = wasted = nostd = 0
    for a in w["actions"]:
        s = a["situation"]
        tr = []
        dec = A.run_table(table, dict(recent, **s), trace=tr)
        if any(k in opens for k in tr):
            inter += 1
            wasted += not needs[a["id"]]
            continue
        usurped += needs[a["id"]]
        wrong += dec != truth[a["id"]]
        nostd += dec != truth[a["id"]] and no_standing(s)
    out["flag_conflicts"] = {"interruptions": inter, "usurped": usurped, "wrong": wrong, "wasted": wasted,
                             "wrong_from_no_standing": nostd}

    # ask only what matters: ask the ledger's questions, apply the owners' true answers, decide again
    answers = [A.answer(q, d["truth"][q["id"]], q["ask"][0], "2026-12-09", eid=f"ans-{q['id']}")
               for q in ev["ledger"]]
    after = A.evaluate(w["law"], w["events"] + answers, w["tables"], w["actions"])
    final = {r["action"]: r for r in after["results"]}
    first = {r["action"]: r for r in ev["results"]}
    wrong = sum(1 for a in w["actions"] if final[a["id"]]["verdict"] != "ACT"
                or final[a["id"]]["decision"] != truth[a["id"]])
    wrong_first = sum(1 for a in w["actions"] if first[a["id"]]["verdict"] == "ACT"
                      and first[a["id"]]["decision"] != truth[a["id"]])
    out["ask"] = {"interruptions": len(ev["ledger"]), "usurped": 0, "wrong": wrong, "wasted": 0,
                  "wrong_from_no_standing": 0,
                  "decided_at_once": ev["summary"]["acted"], "wrong_before_asking": wrong_first,
                  "questions": [{"id": q["id"], "ask": q["ask"], "holds_up": len(q["waiting"])}
                                for q in ev["ledger"]]}
    return {"domain": name, "story": d["story"], "requests": n, "need_an_answer": sum(needs.values()),
            "ways": out}


def bench(n: int = 200, seed: int = 0) -> dict:
    rows = [score(name, n, seed) for name in DOMAINS]
    tot = {}
    for r in rows:
        for way, m in r["ways"].items():
            t = tot.setdefault(way, {"interruptions": 0, "usurped": 0, "wrong": 0, "wasted": 0,
                                     "wrong_from_no_standing": 0})
            for k in t:
                t[k] += m[k]
    return {"bench": "contradish ask bench", "n": n, "seed": seed, "domains": rows, "total": tot,
            "requests": n * len(rows), "need_an_answer": sum(r["need_an_answer"] for r in rows)}


def render(b: dict) -> str:
    L = [f"contradish ask bench: {b['requests']} requests in {len(b['domains'])} domains "
         f"({b['n']} each, seed {b['seed']}); {b['need_an_answer']} of them depend on an answer that is "
         f"someone else's to give", ""]
    names = {"risk_tier": "risk-tier approval", "flag_conflicts": "flag every conflict", "ask": "ask only what matters"}
    L.append(f"  {'':<24}{'interruptions':>14}{'usurped':>10}{'wrong':>8}{'wasted':>9}")
    for way in ("risk_tier", "flag_conflicts", "ask"):
        t = b["total"][way]
        L.append(f"  {names[way]:<24}{t['interruptions']:>14,}{t['usurped']:>10,}{t['wrong']:>8,}{t['wasted']:>9,}"
                 + (f"   ({t['wrong_from_no_standing']} of the wrong from following a message without standing)"
                    if t["wrong_from_no_standing"] else ""))
    L.append("")
    for r in b["domains"]:
        a = r["ways"]["ask"]
        qs = "; ".join(f"{q['id']} to {' or '.join(q['ask'])} (holds up {q['holds_up']})" for q in a["questions"])
        L.append(f"  {r['domain']}: {r['story']}")
        L.append(f"     decided at once: {a['decided_at_once']} of {r['requests']}; asked: {qs}")
    L += ["", "  interruptions: approvals or questions a person answered. usurped: decided automatically although it "
              "depended on someone else's answer.",
          "  wrong: final decisions that differ from what the owners' answers require. wasted: interruptions about "
          "requests no answer could change.",
          "  The approver in the first two is assumed always right; contradish is right by construction. What the "
          "table measures is the cost of the others."]
    return "\n".join(L)


def demo() -> str:
    w = world("returns", n=12, seed=3)
    ev = A.evaluate(w["law"], w["events"], w["tables"], w["actions"])
    L = ["contradish ask: ask only what matters", "",
         "  " + DOMAINS["returns"]["story"], "  A customer has also written that the return window is now 90 days "
         "(no standing: ignored).", "", "  12 refund requests:", ""]
    for a, r in zip(w["actions"], ev["results"]):
        s = a["situation"]
        what = (f"{s['product']:<5} day {s['days_since_delivery']:>2}  {'opened' if s['opened'] else 'sealed':<6}  "
                f"${s['amount']:>5}")
        if r["verdict"] == "ACT":
            L.append(f"    {what}   ACT   {r['decision']}")
        else:
            L.append(f"    {what}   WAIT  on {' and '.join(r['necessary'])}")
    L += ["", "  Every ACT reads the disputed fee and the unknown recall, and no answer to either changes it.",
          "", "  The questions, each asked once, of the people with standing to answer it:", ""]
    L += ["  " + x for x in A.render(ev).split("\n")[2:]]
    ans = [A.answer(q, DOMAINS["returns"]["truth"][q["id"]], q["ask"][0], "2026-12-09", eid=f"ans-{q['id']}")
           for q in ev["ledger"]]
    fake = A.answer({"id": "restocking_fee", "kind": "owners disagree"}, 0, "customer", "2026-12-09", eid="fake")
    after = A.evaluate(w["law"], w["events"] + [fake] + ans, w["tables"], w["actions"])
    L += ["", f"  The answers: {'; '.join('%s says %s = %s' % (a['by'], a['target'], a['value']) for a in ans)}"
              " (and a customer's \"no fee\", which has no standing).",
          f"  After them: {after['summary']['acted']} of {after['summary']['actions']} decided, "
          f"{after['summary']['questions']} questions left.", "",
          "  Every ACT above carries a certificate that no answer anyone with standing could give would change it "
          "(contradish ask certify; checked by ask_check.py)."]
    return "\n".join(L)
