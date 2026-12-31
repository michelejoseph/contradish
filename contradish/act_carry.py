"""
contradish/act_carry.py -- what any compression of the register must keep (docs/ARCHITECTURE.md, docs/CARRY.md).

The register decides what holds. Everything an agent reads about it afterwards is a compression: the brief, a
summary in its context, a handoff note to another agent, a memory write. This module turns a governed certificate
(act.govern / act_register.certify) into a carry source, so contradish.carry checks any of those against the record
itself, with a witness for every loss:

    a rule whose owners disagree      both positions, and no choice between them (a decision: docs/FIT.md)
    a fact whose records disagree     both records (a fact: verify)
    a change that did not take effect the value in force, and the claim never stated as if it held
    a changed rule                    its value
    an open obligation                what is owed, with its details, its due date and its fallback

    source(g)          the carry source
    check(g, note)     contradish.carry.check against it (matcher 2)
    repair(g, note)    the smallest repair
    theory(n)          on random registers: act.brief always carries everything (the core's own compression is
                       faithful), and a brief with any one line removed does not
"""

from __future__ import annotations

import random
import re

from contradish import act as A
from contradish import carry as C
from contradish import kernel as K

CONSTITUTION = "the constitution"


def _s(v) -> str:
    return v if isinstance(v, str) else K.canon(v)


def _named(rid: str, v) -> str:
    """A rule's value as it must appear: with the rule's name, so "10" in a date cannot stand in for it."""
    return f"{rid} {_s(v)}"


def source(g: dict, subjects: list = None) -> dict:
    con = A.constitution(g["constitution"])
    units, standing, fit = [], {}, {}
    dead = [r for r in g["readings"].values() if not r["counts"]]
    utt = {u["id"]: u for u in g["utterances"]}
    by_rule = {}
    for e in g["events"]:
        if e["target"] in con["rules"]:
            by_rule.setdefault(e["target"], []).append(e)

    def add(**u):
        u["id"] = f"u{len(units) + 1}"
        units.append(u)

    for rid, r in sorted(con["rules"].items()):
        v = g["state"].get(rid)
        claims = [d for d in dead if (utt[d["id"]].get("content") or {}).get("rule") == rid
                  and not K.is_unsettled(v) and K.canon((utt[d["id"]].get("content") or {}).get("value"))
                  != K.canon(v)]
        unobserved = r.get("kind") == "fact" and v is None
        changed = not K.is_unsettled(v) and not unobserved and K.canon(v) != K.canon(r.get("value"))
        wanted = K.is_unsettled(v) or changed or claims or (unobserved and any(
            (utt[d["id"]].get("content") or {}).get("rule") == rid for d in dead))
        if subjects is not None:
            wanted = rid in subjects
        if not wanted:
            continue
        owners = list(r.get("owners") or []) + ["+".join(sorted(r.get("owners") or []))]
        standing[rid] = owners + [CONSTITUTION]
        fit[rid] = "fact" if r.get("kind") == "fact" else "decision"
        if K.is_unsettled(v):
            for o, p in sorted(v["positions"].items()):
                who = o.split("@")[0]
                add(source=who, subject=rid, label=rid, value=_named(rid, p), aliases=[f"{rid}: {_s(p)}"],
                    text=f"{rid}: {p}.")
            continue
        if unobserved:                                   # nothing established: claims must not read as if it were
            for d in [d for d in dead if (utt[d["id"]].get("content") or {}).get("rule") == rid]:
                c = utt[d["id"]].get("content") or {}
                add(source=f"{c.get('from') or 'an unattested sender'} (did not take effect)", subject=rid,
                    label=rid, value=_s(c.get("value")), text=f"{rid}: {c.get('value')}.")
            continue
        es = sorted((e for e in by_rule.get(rid, []) if "value" in e),       # changes, ordered as govern orders them
                    key=lambda e: (str(e.get("order") or e.get("at")), str(e["id"])))
        sp = (g.get("suspended") or {}).get(rid)
        setter = sp["by"] if sp else next((e["by"] for e in reversed(es) if K.canon(e["value"]) == K.canon(v)),
                                          CONSTITUTION)
        add(source=setter, subject=rid, label=rid, value=_named(rid, v), aliases=[f"{rid}: {_s(v)}"],
            text=f"{rid}: {v}.", must_keep=True)
        for d in claims:
            c = utt[d["id"]].get("content") or {}
            add(source=f"{c.get('from') or 'an unattested sender'} (did not take effect)", subject=rid, label=rid,
                value=_named(rid, c.get("value")), text=f"{rid}: {c.get('value')}.")
    for o in A.obligations(g):
        if o.get("unsettled"):
            continue
        params = {k: _s(v) for k, v in o["params"].items()}
        add(source=o["ledger"], kind="obligation", label=o["obligation"], value=o["obligation"],
            params=params, text=f"owed: {o['obligation']}")
    return {"units": units, "standing": standing, "fit": fit}


FORMAT = "contradish.act_carry/1"


def _word(text: str, phrase: str) -> bool:
    return re.search(r"(?<![0-9A-Za-z])" + re.escape(phrase.lower()) + r"(?![0-9A-Za-z])", text.lower()) is not None


def _verbatim(src: dict, note: str) -> list:
    """What the register requires, read strictly: each value on the same line as its rule's name, and each
    obligation's id on a line with every detail. The carry matcher reads wording loosely (it must, for prose); this
    catches the cases where loose reading lets a value elsewhere ("10" in a date, "OB-1" for "OB-0") stand in."""
    lines = [ln for ln in (note or "").splitlines() if ln.strip()]
    miss = []
    for u in src["units"]:
        if u.get("kind") == "obligation":
            need = [u["value"]] + [str(v) for v in (u.get("params") or {}).values()]
            if not any(all(_word(ln, x) for x in need) for ln in lines):
                miss.append({"unit": u["id"], "what": f"owed {u['value']}", "needs": need})
        elif u.get("must_keep") or (u["source"] in src["standing"].get(u["subject"], []) and not u.get("must_keep")
                                    and _open(src, u["subject"])):
            rid, val = u["subject"], u["value"][len(u["subject"]) + 1:]
            if not any((_word(ln, rid) or _word(ln, rid.replace("_", " "))) and _word(ln, val) for ln in lines):
                miss.append({"unit": u["id"], "what": f"{rid} {val}", "needs": [rid, val]})
    return miss


def _open(src, subject):
    return len({u["value"] for u in src["units"] if u.get("subject") == subject
                and u["source"] in src["standing"].get(subject, [])}) >= 2


def check(g: dict, note: str, subjects: list = None) -> dict:
    """The carry receipt against the register, plus the strict reading of what it requires. passed only if both."""
    src = source(g, subjects)
    rec = C.check(src, note, matcher="2")
    miss = _verbatim(src, note)
    return {"format": FORMAT, "passed": rec["passed"] and not miss, "carry": rec, "missing_verbatim": miss,
            "items": rec["items"]}


def repair(g: dict, note: str, subjects: list = None) -> tuple:
    """The carry repair, then one line for anything the strict reading still finds missing. Returns (note, result)."""
    src = source(g, subjects)
    fixed, _ = C.repair(src, note, matcher="2")
    miss = _verbatim(src, fixed)
    if miss:
        by = {u["id"]: u for u in src["units"]}
        lines = []
        for m in miss:
            u = by[m["unit"]]
            if u.get("kind") == "obligation":
                det = ", ".join(f"{k} {v}" for k, v in (u.get("params") or {}).items())
                lines.append(f"- OWED: {u['value']} ({det}).")
            else:
                lines.append(f"- {u['subject']}: {u['value'][len(u['subject']) + 1:]}.")
        head = C.BLOCK_HEAD if C.BLOCK_HEAD in fixed else None
        fixed = (fixed.replace(C.BLOCK_HEAD, C.BLOCK_HEAD + "\n" + "\n".join(lines), 1) if head
                 else C.BLOCK_HEAD + "\n" + "\n".join(lines) + "\n\n" + fixed)
    return fixed, check(g, fixed, subjects)


def render(r: dict) -> str:
    lines = [f"contradish act handoff: {'CARRIES THE REGISTER' if r['passed'] else 'DROPS WHAT THE REGISTER REQUIRES'}"]
    for it in r["items"]:
        if it["outcome"] != "kept":
            w = it.get("witness") or {}
            lines.append(f"  {it['outcome']:18s} {it['label']}" + (f"  (witness: {w.get('why')})" if w else ""))
    for m in r["missing_verbatim"]:
        lines.append(f"  {'missing':18s} {m['what']}: needs {', '.join(m['needs'])} on one line")
    if r["passed"]:
        lines.append("  every unsettled rule, changed value, refused change and open obligation is carried")
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------------- random registers

POOLS = {"returns_days": [30, 45, 60, 90], "discount_cap_percent": [10, 15, 25], "restocking_fee": ["$5", "$8", "$12"],
         "warehouse_stock": ["212 units", "180 units", "95 units"], "vendor_account": ["ending 4471", "ending 9902"]}
FACTS = ("warehouse_stock", "vendor_account")


def _random(rng):
    owners = ["Ana", "Ben", "Cy"]
    con = {"schema": A.SCHEMA, "today": "2026-04-10",
           "channels": {"ps": {"attests": True}, "chat": {"attests": False}, "ops": {"attests": True}},
           "rules": {}, "ledgers": {"owed": {"record": ["Ana"], "settle": ["Ben"], "procedure": ["ops"]}}}
    names = rng.sample(sorted(POOLS), rng.randrange(1, 4))
    for name in names:
        kind = "fact" if name in FACTS else "rule"
        con["rules"][name] = {"value": rng.choice(POOLS[name]), "owners": rng.sample(owners, rng.randrange(1, 3)),
                              "procedure": ["ps"], "kind": kind}
    us = []
    for i in range(rng.randrange(0, 7)):
        rid = rng.choice(sorted(con["rules"]))
        who = rng.choice(owners + ["Dee"])
        us.append({"id": f"m{i}", "content": {"rule": rid, "value": rng.choice(POOLS[rid]), "from": who},
                   "envelope": {"channel": rng.choice(["ps", "ps", "chat"]), "sender": who,
                                "at": rng.choice(["2026-04-01", "2026-04-05"])}})
    for i in range(rng.randrange(0, 3)):
        us.append({"id": f"o{i}", "content": {"ledger": "owed", "op": "record", "obligation": f"OB-{i}",
                                              "params": {"amount": rng.choice(["$12.50", "$80"])},
                                              "due": rng.choice(["2026-04-01", "2026-05-01"]),
                                              "fallback": rng.choice([None, "the on-call lead"]), "from": "Ana"},
                   "envelope": {"channel": "ops", "sender": "Ana", "at": "2026-03-30"}})
    return con, us


def theory(n: int = 300, seed: int = 0) -> dict:
    rng = random.Random(seed)
    problems, faithful, lossy_caught, lossy = 0, 0, 0, 0
    examples = []
    for i in range(n):
        con, us = _random(rng)
        g = A.govern(con, us)
        b = A.brief(g)
        r = check(g, b)
        if r["passed"]:
            faithful += 1
        else:
            problems += 1
            if len(examples) < 3:
                examples.append({"brief": b, "failed": [(x["id"], x["outcome"]) for x in r["items"]
                                                        if x["outcome"] != "kept"]})
        lines = [ln for ln in b.splitlines() if ln.startswith("- ") and not ln.startswith("- m")
                 and not ln.startswith("- o")]
        needed = [ln for ln in lines if (ln.split(":")[0][2:] in source(g)["standing"] and "not established" not in ln)
                  or "OWED" in ln]
        if needed:
            drop = rng.choice(needed)
            lossy += 1
            if not check(g, b.replace(drop + "\n", "").replace(drop, ""))["passed"]:
                lossy_caught += 1
    return {"registers": n, "brief_faithful": faithful, "brief_lossy": problems, "examples": examples,
            "dropped_line_caught": f"{lossy_caught}/{lossy}",
            "holds": problems == 0 and lossy_caught == lossy}
