"""
Ask only what matters (contradish.ask/1, docs/ASK.md).

An agent runs on governed state (contradish.state/1, kernel.py). Some of what it reads is open:
  owners disagree        owners of equal standing hold different positions on a rule
  not yet decided        nobody with standing has set a rule that has no default
  not yet established    nobody with standing has established a fact
  records disagree       records of the same moment give different values for a fact

Each open question has the people with standing to settle it, and the answers they could give (their positions, or
the values the law declares possible). For each pending action, the decision is computed under every combination of
answers to the open questions it reads. A question is NECESSARY for an action when some two combinations that differ
only in that question give different decisions.

  Theorem (necessary questions). The necessary questions of an action are sufficient: once they are answered, every
  answer to the rest gives the same decision. And every set of questions that is sufficient contains them. So they
  are the unique smallest set of questions to ask, and an action with none is one no answer could change.

So the agent ACTS, with a certificate that no answer anyone with standing could give would change what it did, or it
ASKS: only the necessary questions, each only of the people with standing to answer it. Questions are asked once,
whatever number of actions wait on them (the ledger), and an answer is an event like any other: it changes the state
only if it comes from someone with standing, and every waiting action is decided again.

Decisions are written as decision tables (data, so that an independent checker can re-run them: ask_check.py), or as
any Python function (guard()), which is evaluated the same way but cannot be independently certified.
"""
from __future__ import annotations

import itertools
import json
from typing import Callable, Optional

from contradish import kernel as K

SCHEMA = "contradish.ask/1"
CERT = "contradish.ask_cert/1"
OPS = ("=", "!=", "<", "<=", ">", ">=", "in", "not_in")
MAX_COMBINATIONS = 100_000


# ─────────────────────────────────────────────────────────────────────────────
# Decision tables
# ─────────────────────────────────────────────────────────────────────────────

def _holds(spec, v, inputs: Optional[dict] = None) -> bool:
    """A condition on one input. A literal means equality; {"op": x} compares; x may be {"ref": name}, another
    input's value (a limit the owners set, say)."""
    if not isinstance(spec, dict):
        return v == spec
    for op, x in spec.items():
        if isinstance(x, dict) and set(x) == {"ref"}:
            x = (inputs or {}).get(x["ref"])
            if x is None:
                return False
        if op not in OPS:
            raise ValueError(f"unknown condition {op!r}; use one of {', '.join(OPS)}")
        if op == "=" and not v == x:
            return False
        if op == "!=" and not v != x:
            return False
        if op in ("in", "not_in") and ((v in x) != (op == "in")):
            return False
        if op in ("<", "<=", ">", ">="):
            if any(y is None or isinstance(y, bool) or not isinstance(y, (int, float)) for y in (v, x)):
                return False
            if not {"<": v < x, "<=": v <= x, ">": v > x, ">=": v >= x}[op]:
                return False
    return True


def run_table(table: dict, inputs: dict, trace: Optional[list] = None):
    """The first rule whose every condition holds gives the decision; otherwise the default. TRACE, if given,
    collects every input the evaluation looked at, in order (conditions are checked left to right and stop at the
    first that fails)."""
    for r in table.get("rules", []):
        ok = True
        for k, spec in r.get("when", {}).items():
            if trace is not None:
                trace.append(k)
                trace.extend(x["ref"] for x in (spec.values() if isinstance(spec, dict) else [])
                             if isinstance(x, dict) and set(x) == {"ref"})
            if not _holds(spec, inputs.get(k), inputs):
                ok = False
                break
        if ok:
            return r["then"]
    return table.get("default")


def table_reads(table: dict) -> list:
    out = set()
    for r in table.get("rules", []):
        for k, spec in r.get("when", {}).items():
            out.add(k)
            if isinstance(spec, dict):
                out |= {x["ref"] for x in spec.values() if isinstance(x, dict) and set(x) == {"ref"}}
    return sorted(out)


def validate_tables(tables: dict) -> list:
    errs = []
    for name, t in tables.items():
        if not isinstance(t, dict) or "default" not in t:
            errs.append(f"table {name}: needs a \"default\"")
            continue
        for i, r in enumerate(t.get("rules", [])):
            if "then" not in r:
                errs.append(f"table {name} rule {i}: needs \"then\"")
            for k, spec in (r.get("when") or {}).items():
                if isinstance(spec, dict) and any(op not in OPS for op in spec):
                    errs.append(f"table {name} rule {i}: {k} uses an unknown condition")
    return errs


# ─────────────────────────────────────────────────────────────────────────────
# Open questions
# ─────────────────────────────────────────────────────────────────────────────

def open_questions(law: dict, st: dict) -> dict:
    """{component: question} for every rule or fact whose value is open. answers is None when the law declares no
    possible values for a fact nobody has established: then no action that reads it can be shown invariant."""
    out = {}
    for n, c in law["components"].items():
        v = st["values"].get(n)
        if c["kind"] not in ("rule", "fact"):
            continue
        if K.is_unsettled(v):
            ans = sorted({K.canon(x): x for x in v["positions"].values()}.values(), key=K.canon)
            out[n] = {"id": n, "kind": "owners disagree" if c["kind"] == "rule" else "records disagree",
                      "ask": v["ask"], "answers": ans, "positions": v["positions"], "why": v["why"]}
        elif v is None and (c["kind"] == "fact" or ("initial" not in c)):
            vals = c.get("values")
            out[n] = {"id": n, "kind": "not yet established" if c["kind"] == "fact" else "not yet decided",
                      "ask": sorted(c["owners"]), "answers": list(vals) if vals is not None else None,
                      "why": ("nobody with standing has " + ("established it" if c["kind"] == "fact" else "set it"))
                             + ("" if vals is not None else "; the law lists no possible values")}
    return out


def _settled(law: dict, st: dict, opens: dict) -> dict:
    return {n: v for n, v in st["values"].items() if n not in opens and law["components"][n]["kind"] in
            ("rule", "fact")}


# ─────────────────────────────────────────────────────────────────────────────
# One action: act, or the necessary questions
# ─────────────────────────────────────────────────────────────────────────────

def analyze(decide: Callable[[dict], object], base: dict, qs: list) -> dict:
    """DECIDE maps inputs to a decision; BASE holds every settled input; QS are the open questions the decision reads.
    Returns the verdict, the necessary questions, and what each answer to each necessary question would do."""
    blind = [q["id"] for q in qs if q["answers"] is None]
    if blind:
        return {"verdict": "ASK", "necessary": blind, "blind": blind,
                "why": "it reads " + ", ".join(blind) + ", which nobody with standing has established, and the "
                       "law lists no possible values, so no answer can be ruled out"}
    names = [q["id"] for q in qs]
    doms = [q["answers"] for q in qs]
    size = 1
    for d in doms:
        size *= max(1, len(d))
    if size > MAX_COMBINATIONS:
        return {"verdict": "ASK", "necessary": names, "why": f"{size:,} combinations of answers: too many to check, "
                                                              "so every open question it reads is asked"}
    table = {}
    for combo in itertools.product(*[range(len(d)) for d in doms]):
        x = dict(base)
        x.update({n: doms[i][j] for i, (n, j) in enumerate(zip(names, combo))})
        table[combo] = decide(x)
    outs = {K.canon(v): v for v in table.values()}
    if len(outs) <= 1:
        return {"verdict": "ACT", "decision": next(iter(outs.values())) if outs else decide(dict(base)),
                "despite": names, "combinations": len(table),
                "why": ("no answer to " + ", ".join(names) + " changes it") if names else "nothing it reads is open"}
    nec = []
    for i, n in enumerate(names):
        if any(K.canon(table[c]) != K.canon(table[c[:i] + (j,) + c[i + 1:]])
               for c in table for j in range(len(doms[i])) if j != c[i]):
            nec.append(n)
    preview = {}
    for i, n in enumerate(names):
        if n not in nec:
            continue
        preview[n] = []
        for j, a in enumerate(doms[i]):
            got = {K.canon(v): v for c, v in table.items() if c[i] == j}
            preview[n].append({"answer": a, "decision": next(iter(got.values())) if len(got) == 1 else None,
                               "still_open": [m for m in nec if m != n] if len(got) > 1 else []})
    return {"verdict": "ASK", "necessary": nec, "not_needed": [n for n in names if n not in nec],
            "alternatives": sorted(outs), "combinations": len(table), "preview": preview,
            "why": "the decision turns on " + " and ".join(nec)}


# ─────────────────────────────────────────────────────────────────────────────
# Many actions: the ledger
# ─────────────────────────────────────────────────────────────────────────────

def governed_inputs(law: dict, situation: Optional[dict]) -> tuple:
    """Split an action's situation into the facts of the case and values for governed rules or facts. A value for
    a rule or fact can come only from the governed state, set by those with standing; one supplied with the action
    (from a note, another agent, a tool) is set aside and reported, so it cannot change the decision."""
    keep, laundered = {}, []
    for k, v in sorted((situation or {}).items()):
        c = law["components"].get(k)
        if c and c["kind"] in ("rule", "fact"):
            laundered.append({"input": k, "claimed": v, "set_by": sorted(c["owners"])})
        else:
            keep[k] = v
    return keep, laundered


def evaluate(law: dict, events: list, tables: dict, actions: list) -> dict:
    """Every pending action, decided or waiting, and the ledger of questions: each asked once, of whom, with every
    action it holds up and what each answer would do to each."""
    st = K.state(law, events)
    opens = open_questions(law, st)
    base = _settled(law, st, opens)
    results, ledger = [], {}
    for a in actions:
        t = tables[a["table"]]
        reads = a.get("reads") or table_reads(t)
        qs = [opens[r] for r in reads if r in opens]
        sit, laundered = governed_inputs(law, a.get("situation"))
        inp = dict(base)
        inp.update(sit)
        r = analyze(lambda x, t=t: run_table(t, x), inp, qs)
        r["action"] = a["id"]
        if laundered:
            r["laundered"] = laundered
        results.append(r)
        if r["verdict"] == "ASK":
            for n in r["necessary"]:
                ent = ledger.setdefault(n, dict(opens[n], waiting=[], effects={}))
                ent["waiting"].append(a["id"])
                for p in (r.get("preview") or {}).get(n, []):
                    ent["effects"].setdefault(K.canon(p["answer"]), {"answer": p["answer"], "decides": {}})
                    ent["effects"][K.canon(p["answer"])]["decides"][a["id"]] = (
                        p["decision"] if p["decision"] is not None else {"still_open": p["still_open"]})
    for ent in ledger.values():
        ent["effects"] = [ent["effects"][k] for k in sorted(ent["effects"])]
    acted = [r for r in results if r["verdict"] == "ACT"]
    return {"schema": SCHEMA, "state": {"unsettled": st["unsettled"], "ignored": st["ignored"]},
            "open": sorted(opens), "results": results,
            "ledger": [ledger[n] for n in sorted(ledger)],
            "summary": {"actions": len(results), "acted": len(acted), "waiting": len(results) - len(acted),
                        "questions": len(ledger), "acted_through_open_questions":
                            sum(1 for r in acted if r.get("despite")),
                        "laundered": sum(len(r.get("laundered") or []) for r in results)}}


def answer(question: dict, value, by: str, at: str, eid: Optional[str] = None) -> dict:
    """The event by which someone answers a question. It counts only if BY has standing (the kernel decides)."""
    op = "observe" if question["kind"] in ("not yet established", "records disagree") else "set"
    return {"id": eid or f"answer:{question['id']}:{by}:{at}", "by": by, "op": op, "target": question["id"],
            "value": value, "at": at}


def certify(law: dict, events: list, tables: dict, actions: list) -> dict:
    body = {"schema": CERT, "law": law, "events": events, "tables": tables, "actions": actions,
            "result": evaluate(law, events, tables, actions)}
    body["digest"] = K.digest(body)
    return body


def guard(law: dict, events: list, decide: Callable[[dict], object], reads: list,
          situation: Optional[dict] = None) -> dict:
    """The same analysis for a decision written as any Python function (not independently certifiable)."""
    st = K.state(law, events)
    opens = open_questions(law, st)
    inp = _settled(law, st, opens)
    sit, laundered = governed_inputs(law, situation)
    inp.update(sit)
    r = analyze(decide, inp, [opens[r] for r in reads if r in opens])
    if laundered:
        r["laundered"] = laundered
    return r


def render(ev: dict, limit: int = 8) -> str:
    s = ev["summary"]
    L = [f"{s['actions']} actions: {s['acted']} decided ({s['acted_through_open_questions']} of them while a question "
         f"they read is still open, because no answer changes them), {s['waiting']} waiting on "
         f"{s['questions']} question{'s' if s['questions'] != 1 else ''}", ""]
    for q in ev["ledger"]:
        L.append(f"  ask {', '.join(q['ask'])}: {q['id']} ({q['kind']})   holds up {len(q['waiting'])} action"
                 f"{'s' if len(q['waiting']) != 1 else ''}")
        for e in q["effects"]:
            dec = {}
            for a, d in e["decides"].items():
                dec.setdefault(json.dumps(d, sort_keys=True) if isinstance(d, dict) else str(d), []).append(a)
            parts = [f"{len(v)} {k if not k.startswith('{') else 'still open'}" for k, v in sorted(dec.items())]
            L.append(f"      if {json.dumps(e['answer'])}: " + "; ".join(parts))
    if not ev["ledger"]:
        L.append("  nothing to ask")
    return "\n".join(L)
