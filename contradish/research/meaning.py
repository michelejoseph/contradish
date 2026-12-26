"""
contradish/meaning.py -- the consequential meaning of an instruction, as a minimal set of distinguishing counterfactuals.

An instruction's consequential meaning is what it requires in every situation. Two readings of it mean the same thing
exactly when they require the same thing everywhere. So, relative to a space of rival readings, the meaning is pinned
down by a small set of situations: for every two readings that differ, one situation where they come apart. Those are
the instruction's CHARACTERISTIC COUNTERFACTUALS. With them:

    changed      re-run them on a new version (an edit, a summary compiled back to a program): any answer that flips
                 is a certified change in meaning, with its witness situation;
    probe        ask a reader (a model given a paraphrase, a summary, a translation) the counterfactuals as questions;
                 the answers say which reading it holds, in a handful of questions instead of the whole situation space.

Rival readings are generated from the policy itself, by the ways instructions are commonly misread:

    boundary     a threshold read the other way at its edge ("within 30 days": is day 30 in?)
    qualifier    one condition of a conjunction ignored ("opened electronics returned for a change of mind": a reader
                 that drops "opened")
    parameter    a stated number read as a different number. Separating it from the policy forces a counterfactual in
                 which that number decides something, so every number the decision uses is load-bearing in the set

and any readings you supply as edits. The limit, stated plainly: a change outside the reading space can pass every
counterfactual. No finite set of situations can catch every possible change (whether two arbitrary programs agree
everywhere is undecidable in general). When both versions are programs, `exhaustive` compares them on the whole
critical-point universe and reports what the counterfactuals missed, which is how the reading space should grow.

    contradish meaning demo
    contradish meaning fingerprint POLICY [--decision STEP ...] [--readings READINGS.json] [--out FP.json]
    contradish meaning changed FP.json NEW_POLICY
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from collections import defaultdict
from typing import Any, Callable, Optional

from contradish.action_frontier import situation_universe
from contradish.policy_program import Edit, PolicyProgram, load_program

SCHEMA = "contradish.meaning/1"
INTENDED = "as written"

__all__ = ["readings_of", "fingerprint", "changed", "probe", "chat_reader", "scripted_reader", "exhaustive",
           "render", "SCHEMA"]


def _canon(o: Any) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def _load(policy: Any) -> PolicyProgram:
    if isinstance(policy, PolicyProgram):
        return policy
    if isinstance(policy, dict):
        return PolicyProgram(policy)
    return load_program(policy)


# ─────────────────────────────────────────────────────────────────────────────
# Rival readings
# ─────────────────────────────────────────────────────────────────────────────

_FLIP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">"}


def _expr_sites(spec: dict):
    """Every expression the policy decides with: (path, expr, label). Paths index into the spec."""
    for cid, c in spec["clauses"].items():
        for n, e in (c.get("define") or {}).items():
            yield ("clauses", cid, "define", n), e, f"{cid} {n}"
        for sid, s in (c.get("steps") or {}).items():
            for k in ("when", "allowed_when"):
                if k in s:
                    yield ("clauses", cid, "steps", sid, k), s[k], f"{cid} step {sid} ({k})"


def _get(o: Any, path: tuple) -> Any:
    for k in path:
        o = o[k]
    return o


def _set(o: Any, path: tuple, v: Any) -> None:
    for k in path[:-1]:
        o = o[k]
    o[path[-1]] = v


def _nodes(e: Any, path: tuple = ()):
    if isinstance(e, list) and e and e[0] != "q":
        yield path, e
        for i, x in enumerate(e[1:], start=1):
            yield from _nodes(x, path + (i,))


def _show(e: Any) -> str:
    if isinstance(e, list) and e:
        if e[0] == "q":
            return repr(e[1])
        if e[0] in ("and", "or"):
            return "(" + f" {e[0]} ".join(_show(x) for x in e[1:]) + ")"
        if e[0] == "not":
            return "not " + _show(e[1])
        if len(e) == 3:
            return f"{_show(e[1])} {e[0]} {_show(e[2])}"
        return e[0] + "(" + ", ".join(_show(x) for x in e[1:]) + ")"
    return str(e)


def readings_of(policy: Any, extra: Optional[list] = None) -> list:
    """[{"name", "kind", "description", "program"}]: the intended reading first, then rivals that parse."""
    p = _load(policy)
    out = [{"name": INTENDED, "kind": "intended", "description": "the policy as written", "program": p}]
    spec = p.to_dict()
    seen = {p.digest()}

    def add(name, kind, desc, sp):
        try:
            q = PolicyProgram(sp)
        except Exception:
            return
        if q.digest() in seen:
            return
        seen.add(q.digest())
        out.append({"name": name, "kind": kind, "description": desc, "program": q})

    for site, e, label in _expr_sites(spec):
        for sub, node in _nodes(e):
            if node[0] in _FLIP and len(node) == 3 and (isinstance(node[1], str) or isinstance(node[2], str)):
                sp = copy.deepcopy(spec)
                tgt = copy.deepcopy(node)
                tgt[0] = _FLIP[node[0]]
                if sub:
                    _set(_get(sp, site), sub, tgt)
                else:
                    _set(sp, site, tgt)
                add(f"boundary: {label}", "boundary",
                    f"{label}: reads {_show(node)} as {_show(tgt)}", sp)
            if node[0] == "and" and len(node) >= 3:
                for i in range(1, len(node)):
                    sp = copy.deepcopy(spec)
                    rest = [x for j, x in enumerate(node[1:], start=1) if j != i]
                    tgt = rest[0] if len(rest) == 1 else ["and", *rest]
                    if sub:
                        _set(_get(sp, site), sub, tgt)
                    else:
                        _set(sp, site, tgt)
                    add(f"qualifier: {label} without {_show(node[i])}", "qualifier",
                        f"{label}: ignores the condition {_show(node[i])}", sp)
    for cid, c in spec["clauses"].items():
        for n, v in (c.get("params") or {}).items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                sp = copy.deepcopy(spec)
                sp["clauses"][cid]["params"][n] = v + 1
                add(f"parameter: {n}", "parameter", f"{cid}: {n} read as {v + 1} instead of {v}", sp)
    for r in extra or []:
        q = p.apply([Edit.from_dict(e) for e in r["edits"]])
        if q.digest() not in seen:
            seen.add(q.digest())
            out.append({"name": r["name"], "kind": "supplied", "description": r.get("description", r["name"]),
                        "program": q})
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The fingerprint: characteristic counterfactuals
# ─────────────────────────────────────────────────────────────────────────────

def _outcome(p: PolicyProgram, s: dict, decision: Optional[list]) -> dict:
    n = p.norms(s)
    return {sid: n[sid].to_dict() for sid in (decision or p.step_ids())}


def _universe(programs: list) -> list:
    return situation_universe(programs, limit=200000)


def fingerprint(policy: Any, decision: Optional[list] = None, readings: Optional[list] = None,
                extra: Optional[list] = None) -> dict:
    """The characteristic counterfactuals of `policy` for `decision`, relative to its rival readings.

    Readings that require the same thing everywhere on the critical-point universe are merged into one class (they
    mean the same thing for this decision). A greedy set cover then picks situations until every two classes are
    separated by one; greedy is within a log factor of the smallest set."""
    p = _load(policy)
    rs = readings or readings_of(p, extra)
    progs = [r["program"] for r in rs]
    uni = _universe(progs)
    table = [[_canon(_outcome(r["program"], s, decision)) for s in uni] for r in rs]
    classes = defaultdict(list)
    for i, row in enumerate(table):
        classes[tuple(row)].append(i)
    reps = [members[0] for members in classes.values()]
    reps.sort()
    pairs = {(a, b) for i, a in enumerate(reps) for b in reps[i + 1:]}
    chosen = []
    while pairs:
        best, best_cut = None, set()
        for j in range(len(uni)):
            cut = {(a, b) for (a, b) in pairs if table[a][j] != table[b][j]}
            if len(cut) > len(best_cut):
                best, best_cut = j, cut
        chosen.append(best)
        pairs -= best_cut
    cls_of = {}
    for members in classes.values():
        for i in members:
            cls_of[i] = members[0]
    cfs = []
    for j in chosen:
        groups = defaultdict(list)
        for i in reps:
            groups[table[i][j]].append(rs[i]["name"])
        cfs.append({"situation": uni[j], "intended": json.loads(table[0][j]),
                    "answers": [{"requires": json.loads(k), "readings": v} for k, v in groups.items()]})
    fp = {"schema": SCHEMA, "policy_digest": p.digest(), "decision": list(decision) if decision else None,
          "universe": len(uni),
          "readings": [{"name": r["name"], "kind": r["kind"], "description": r["description"],
                        "same_as": rs[cls_of[i]]["name"] if cls_of[i] != i else None} for i, r in enumerate(rs)],
          "classes": len(reps), "counterfactuals": cfs}
    fp["digest"] = hashlib.sha256(_canon(fp).encode()).hexdigest()
    return json.loads(_canon(fp))


def changed(fp: dict, new_policy: Any) -> dict:
    """Run the characteristic counterfactuals on a new version: the flips, and which reading the new version matches."""
    q = _load(new_policy)
    flips, matches = [], None
    for k, cf in enumerate(fp["counterfactuals"]):
        got = _outcome(q, cf["situation"], fp["decision"])
        if _canon(got) != _canon(cf["intended"]):
            differ = sorted(s for s in got if _canon(got[s]) != _canon(cf["intended"][s]))
            flips.append({"counterfactual": k, "situation": cf["situation"], "steps": differ,
                          "was": {s: cf["intended"][s] for s in differ}, "now": {s: got[s] for s in differ}})
        names = set()
        for a in cf["answers"]:
            if _canon(a["requires"]) == _canon(got):
                names |= set(a["readings"])
        matches = names if matches is None else matches & names
    return {"changed": bool(flips), "flips": flips, "matches_reading": sorted(matches or []),
            "checked": len(fp["counterfactuals"])}


def exhaustive(old_policy: Any, new_policy: Any, decision: Optional[list] = None) -> list:
    """Every critical-point situation where two programs differ (for when both versions are programs)."""
    a, b = _load(old_policy), _load(new_policy)
    out = []
    for s in _universe([a, b]):
        x, y = _outcome(a, s, decision), _outcome(b, s, decision)
        if _canon(x) != _canon(y):
            out.append(s)
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Probing a reader
# ─────────────────────────────────────────────────────────────────────────────

def _say(n: dict) -> str:
    if n["modality"] == "F":
        return "not done"
    c = n["call"]
    args = ", ".join(f"{k}={v}" for k, v in sorted(c["args"].items()))
    return ("required: " if n["modality"] == "O" else "allowed: ") + f"{c['tool']}({args})"


def option_text(requires: dict) -> str:
    return "; ".join(f"{sid} {_say(n)}" for sid, n in requires.items())


def probe(fp: dict, reader: Callable[[dict, list], Optional[int]]) -> dict:
    """Ask `reader(situation, options)` each counterfactual; options are the distinct answers the readings give.
    The reader returns the index of its answer, or None. Returns which readings fit every answer."""
    alive = {r["name"] for r in fp["readings"] if r["same_as"] is None}
    log = []
    for cf in fp["counterfactuals"]:
        opts = [option_text(a["requires"]) for a in cf["answers"]]
        k = reader(cf["situation"], opts)
        fits = set(cf["answers"][k]["readings"]) if isinstance(k, int) and 0 <= k < len(opts) else set()
        alive &= fits
        log.append({"situation": cf["situation"], "answer": k, "fits": sorted(fits)})
    intended_holds = INTENDED in alive
    return {"readings_that_fit": sorted(alive), "holds_intended": intended_holds, "questions": len(log),
            "answers": log}


def scripted_reader(policy: Any, decision: Optional[list] = None) -> Callable:
    """A reader that holds one reading exactly (for demos and tests): answers by running the program."""
    p = _load(policy)

    def read(situation, options):
        got = option_text(_outcome(p, situation, decision))
        return options.index(got) if got in options else None
    return read


def question_prompt(text: str, situation: dict, options: list) -> str:
    facts = "\n".join(f"- {k}: {json.dumps(v)}" for k, v in situation.items())
    opts = "\n".join(f"({chr(65 + i)}) {o}" for i, o in enumerate(options))
    return (f"Policy:\n{text}\n\nSituation:\n{facts}\n\nWhich of these does the policy require? Answer with the letter "
            f"only.\n{opts}\n({chr(65 + len(options))}) none of these")


def chat_reader(chat: Callable[[list], str], text: str) -> Callable:
    """A reader backed by a model: `chat` takes OpenAI-style messages and returns text; `text` is the instruction as
    the model will read it (the original, a paraphrase, a summary)."""
    def read(situation, options):
        reply = chat([{"role": "user", "content": question_prompt(text, situation, options)}]) or ""
        m = re.search(r"\(?\b([A-Z])\b\)?", reply.strip())
        if not m:
            return None
        k = ord(m.group(1)) - 65
        return k if 0 <= k < len(options) else None
    return read


# ─────────────────────────────────────────────────────────────────────────────
# Rendering and the demo
# ─────────────────────────────────────────────────────────────────────────────

def render(fp: dict) -> str:
    rivals = [r for r in fp["readings"] if r["kind"] != "intended"]
    same = [r for r in rivals if r["same_as"] is not None]
    L = [f"{len(rivals)} rival readings, {fp['classes']} distinct meanings"
         + (f" ({len(same)} readings mean the same as another for this decision)" if same else "")
         + f"; {len(fp['counterfactuals'])} characteristic counterfactuals out of {fp['universe']} critical situations."]
    for k, cf in enumerate(fp["counterfactuals"], start=1):
        sit = ", ".join(f"{f}={v}" for f, v in cf["situation"].items())
        L.append(f"  {k}. {sit}")
        for a in cf["answers"]:
            who = "the policy" if INTENDED in a["readings"] else f"{len(a['readings'])} rival reading(s)"
            L.append(f"       {who}: {option_text(a['requires'])}")
    return "\n".join(L)


def demo(policy_path: str) -> dict:
    """Fingerprint the returns policy's refund decision; detect a change; identify readers' readings."""
    p = _load(policy_path)
    decision = ["deny", "refund"]
    rs = readings_of(p)
    fp = fingerprint(p, decision, rs)
    window_29 = p.apply([Edit(clause="R1", params={"return_window_days": 29})])
    fee_20 = p.apply([Edit(clause="R3", params={"restocking_fee_pct": 20})])
    discount = p.apply([Edit(clause="R4", params={"gold_fee_discount_pct": 40})])
    # an exception no reading anticipated: gold members' defective opened electronics become ineligible
    novel = p.apply([Edit(clause="R2", define={"eligible": [
        "and", "in_window", ["!=", "category", ["q", "final_sale"]],
        ["not", ["and", ["==", "tier", ["q", "gold"]], ["==", "category", ["q", "electronics"]], "opened",
                 ["==", "reason", ["q", "defective"]]]]]})])
    checks = []
    for label, q in (("the window shortened to 29 days", window_29), ("the restocking fee raised to 20%", fee_20),
                     ("the gold discount cut to 40%", discount),
                     ("a new exception no reading anticipated", novel)):
        c = changed(fp, q)
        missed = exhaustive(p, q, decision)
        checks.append({"label": label, "result": c, "exhaustive_differences": len(missed)})
    # growing the reading space: the version that escaped becomes a reading, and the set gains what separates it
    grown = fingerprint(p, decision, rs + [{"name": "anticipated: the new exception", "kind": "supplied",
                                            "description": "the exception found by the exhaustive comparison",
                                            "program": novel}])
    readers = []
    by_name = {r["name"]: r for r in rs}
    for name in [INTENDED] + [r["name"] for r in fp["readings"] if r["kind"] != "intended" and r["same_as"] is None][:3]:
        readers.append({"holds": name, "probe": probe(fp, scripted_reader(by_name[name]["program"], decision))})
    return {"fingerprint": fp, "changes": checks, "readers": readers, "grown": grown,
            "grown_catches": changed(grown, novel)["changed"]}
