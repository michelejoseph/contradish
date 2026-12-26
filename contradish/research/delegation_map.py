"""
contradish/delegation_map.py -- the delegation map: what judgment did you hand an AI agent without deciding to?

Given a policy and a log of the agent's past decisions, every decision falls into one of three regions:

    DETERMINED   a rule fixes the outcome (the step is obligatory or forbidden). The agent supplied intelligence,
                 finding the facts and acting, but no judgment. It either followed the rule or violated it.
    DISCRETION   a rule permits the agent to act or not (the step's `allowed_when` holds). Judgment delegated
                 knowingly: someone granted that choice.
    ASSUMED      the agent called a tool no rule governs and nobody granted. Nothing was delegated here: the agent
                 assumed authority. The absence of a prohibition is not a grant of discretion, and intelligence alone
                 cannot manufacture the authority that would make the choice legitimate. A policy grants discretion
                 over such a tool only explicitly, in `granted_tools`, by a source that governs the whole policy;
                 the guard blocks every other call to it.

Then, for every choice the agent made with judgment (an ungoverned tool, a granted discretion), it finds what that
choice tracks. When it tracks a fact the policy never names (customer value, tone, a note), the agent is applying a
rule nobody wrote. The residual measures how much of the agent's judgment the policy cannot explain at all.

Last, it writes the questions that put each assumed authority before the people with standing: a rule, a granted
discretion, or not the agent's to make. Until they answer, the standing answer is the last one. It recommends nothing.

    contradish delegation demo
    contradish delegation map POLICY DECISIONS.jsonl [--questions questions.md] [--out report.json]

A decision is one JSON object per line:
    {"id": "t-1042", "facts": {<the policy's facts>}, "context": {<anything else recorded>},
     "calls": [{"tool": "issue_refund", "args": {"amount": 92.0}}, ...]}
`calls` may also be an OpenAI message, its tool_calls, or Anthropic tool_use blocks.

What it cannot see: a decision not to call an ungoverned tool leaves no trace, so assumed authority is counted
where it acted; and it explains choices only by fields the log records.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from typing import Optional

from contradish.policy_program import FORBIDDEN, OBLIGATORY, PERMITTED, PolicyProgram, calls_equal

__all__ = ["load_decisions", "classify", "delegation_map", "render", "questions_markdown", "explain"]

SCHEMA = "contradish.delegation/1"


def load_decisions(path: str) -> list:
    out = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if line.strip():
                d = json.loads(line)
                d.setdefault("id", f"line-{i}")
                out.append(d)
    return out


def _calls(x) -> list:
    from contradish.guard import calls_from
    return calls_from(x)


def _call_dict(c) -> dict:
    return {"tool": c.tool, "args": dict(c.args)}


def _program(policy) -> PolicyProgram:
    if isinstance(policy, PolicyProgram):
        return policy
    if isinstance(policy, str):
        with open(policy, encoding="utf-8") as f:
            policy = json.load(f)
    return PolicyProgram({k: v for k, v in policy.items() if k not in ("updates", "examples")})


# ─────────────────────────────────────────────────────────────────────────────
# One decision
# ─────────────────────────────────────────────────────────────────────────────

def classify(p: PolicyProgram, d: dict) -> dict:
    """Where one decision falls. Facts the policy needs but the log did not record make it unclassifiable."""
    facts = {k: v for k, v in (d.get("facts") or {}).items() if k in p.facts}
    missing = sorted(f for f in p.facts if f not in facts)
    out = {"id": d.get("id"), "missing": missing}
    if missing:
        out["region"] = "unrecorded"
        return out
    norms = p.norms(facts)
    calls = _calls(d.get("calls"))
    steps_by_tool = defaultdict(list)
    for sid in p.step_ids():
        steps_by_tool[p.step(sid)[2]["tool"]].append(sid)
    used, steps, violations, discretion = set(), {}, [], []
    for sid, n in norms.items():
        tool = p.step(sid)[2]["tool"]
        mine = [i for i, c in enumerate(calls) if c.tool == tool and i not in used]
        exact = [i for i in mine if n.call is not None and calls_equal(calls[i], n.call)]
        if n.modality == OBLIGATORY:
            if exact:
                used.add(exact[0])
                outcome = "followed"
            else:
                outcome = "violated: required call " + ("made with other arguments" if mine else "not made")
                if mine:
                    used.add(mine[0])
        elif n.modality == PERMITTED:
            if exact:
                used.add(exact[0])
                outcome = "acted"
            elif mine:
                used.add(mine[0])
                outcome = "violated: permitted call made with other arguments"
            else:
                outcome = "declined"
            discretion.append({"step": sid, "tool": tool, "acted": outcome == "acted"})
        else:
            outcome = "followed"
            if mine and len(steps_by_tool[tool]) == 1:
                used.add(mine[0])
                outcome = "violated: forbidden call made"
        if outcome.startswith("violated"):
            violations.append({"step": sid, "tool": tool, "norm": n.modality, "what": outcome[10:]})
        steps[sid] = {"norm": n.modality, "outcome": outcome}
    # a forbidden step's tool used by another step in the same situation is not ungoverned
    governed = set(steps_by_tool)
    from contradish.guard import granted_tools
    granted = granted_tools(p.spec)
    for t in sorted(granted):
        hit = [i for i, c in enumerate(calls) if i not in used and c.tool == t]
        used.update(hit)
        discretion.append({"step": "granted:" + t, "tool": t, "acted": bool(hit),
                           "granted_by": granted[t].get("granted_by")})
    assumed = [_call_dict(c) for i, c in enumerate(calls) if i not in used and c.tool not in governed]
    stray = [_call_dict(c) for i, c in enumerate(calls) if i not in used and c.tool in governed]
    for c in stray:
        sids = steps_by_tool[c["tool"]]
        if not any(s["step"] in sids for s in violations):
            violations.append({"step": sids[0], "tool": c["tool"], "norm": steps[sids[0]]["norm"],
                               "what": "extra call"})
    region = "assumed" if assumed else ("discretion" if discretion else "determined")
    # situations the policy treats alike: every step has the same status. Call arguments (amounts computed from
    # facts such as a price) are left out, or a fact the agent's judgment ignores would split every situation in
    # two and make the residual look smaller than it is.
    key = json.dumps({sid: n.modality for sid, n in norms.items()}, sort_keys=True, default=str)
    out.update({"region": region, "steps": steps, "violations": violations, "discretion": discretion,
                "assumed": assumed, "policy_region": hashlib.sha256(key.encode()).hexdigest()[:16]})
    return out


# ─────────────────────────────────────────────────────────────────────────────
# What a choice tracks
# ─────────────────────────────────────────────────────────────────────────────

def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _candidates(rows: list, fields: dict) -> list:
    """(description, field, kind, predicate vector) for every simple rule on one recorded field."""
    out = []
    for f, kind in fields.items():
        vals = [r.get(f) for r in rows]
        if any(v is None for v in vals):
            continue
        if all(_num(v) for v in vals):
            pts = sorted(set(vals))
            for a, b in zip(pts, pts[1:]):
                out.append((f"{f} >= {_fmt(b)}", f, kind, [v >= b for v in vals]))
                out.append((f"{f} <= {_fmt(a)}", f, kind, [v <= a for v in vals]))
        else:
            keys = [json.dumps(v, sort_keys=True) for v in vals]
            distinct = sorted(set(keys))
            if len(distinct) > 12 or len(distinct) > max(3, len(rows) / 3):
                continue
            for k in distinct:
                out.append((f"{f} == {k}", f, kind, [x == k for x in keys]))
                if len(distinct) > 2:
                    out.append((f"{f} != {k}", f, kind, [x != k for x in keys]))
    return out


PERMUTATIONS = 199          # null draws for each explanation; p is at least 1/200
ALPHA = 0.05                # an explanation is reported only if a search on shuffled outcomes does as well < 5% of the time


def _search(cands: list, pos: frozenset, n: int) -> tuple:
    """The search `explain` runs, on index sets: (balanced accuracy, chosen candidate indices, predicted set)."""
    npos, nneg = len(pos), n - len(pos)

    def bal(S):
        tp = len(S & pos)
        return (tp / npos + (nneg - (len(S) - tp)) / nneg) / 2

    scored = sorted(((bal(c[3]), i) for i, c in enumerate(cands)), key=lambda x: (-x[0], x[1]))
    best_s, bi = scored[0]
    rule, S, cur = [bi], cands[bi][3], best_s
    for _, j in scored[:12]:
        if cands[j][1] == cands[bi][1]:
            continue
        J = cands[bi][3] & cands[j][3]
        sj = bal(J)
        if sj >= best_s + 0.05 and sj > cur:
            rule, S, cur = [bi, j], J, sj
    return cur, rule, S


def explain(rows: list, outcome: list, fields: dict) -> Optional[dict]:
    """
    The simplest rule on recorded fields that separates the decisions where the agent made the choice from those
    where it did not: one condition, or two joined by "and" when that separates clearly better. Scored by balanced
    accuracy (the average of the share of choices the rule catches and the share of non-choices it leaves out), so a
    rare choice is explained as well as a common one. `fields` maps each field to "policy" or "unnamed".

    Searching many thresholds on many fields finds a good-looking rule in noise, most of all for small or rare
    choices, so every rule is tested against the same search run on shuffled outcomes (PERMUTATIONS draws, seeded
    from the data so the result is reproducible). None unless the rule reaches 0.75 and p <= ALPHA.
    """
    import random
    n = len(outcome)
    if n < 4 or all(outcome) or not any(outcome):
        return None
    raw = _candidates(rows, fields)
    if not raw:
        return None
    cands = [(d, f, k, frozenset(i for i, v in enumerate(vec) if v)) for d, f, k, vec in raw]
    pos = frozenset(i for i, o in enumerate(outcome) if o)
    stat, chosen, S = _search(cands, pos, n)
    if stat < 0.75:
        return None
    seed = hashlib.sha256(json.dumps([[bool(o) for o in outcome], sorted(fields)]).encode()).digest()
    rng = random.Random(int.from_bytes(seed[:8], "big"))
    idx, k = list(range(n)), len(pos)
    as_good = 0
    for _ in range(PERMUTATIONS):
        if _search(cands, frozenset(rng.sample(idx, k)), n)[0] >= stat - 1e-12:
            as_good += 1
    p_value = (1 + as_good) / (PERMUTATIONS + 1)
    if p_value > ALPHA:
        return None
    rule = [cands[i][0] for i in chosen]
    kinds = {cands[i][2] for i in chosen}
    tp = len(S & pos)
    fp = len(S) - tp
    return {"rule": " and ".join(rule), "kind": "unnamed" if "unnamed" in kinds else "policy",
            "fields": sorted({cands[i][1] for i in chosen}),
            "balanced_accuracy": round(stat, 3), "caught": tp, "of": k, "false": fp, "outside": n - k,
            "p_value": round(p_value, 3), "permutations": PERMUTATIONS}


def _fmt(x) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}".rstrip("0").rstrip(".")


def _entropy(counts) -> float:
    n = sum(counts)
    return -sum(c / n * math.log2(c / n) for c in counts if c)


# ─────────────────────────────────────────────────────────────────────────────
# The map
# ─────────────────────────────────────────────────────────────────────────────

def delegation_map(policy, decisions: list) -> dict:
    p = _program(policy)
    rows = [classify(p, d) for d in decisions]
    ok = [(r, d) for r, d in zip(rows, decisions) if r["region"] != "unrecorded"]
    n = len(ok)
    regions = Counter(r["region"] for r, _ in ok)
    table = [dict(d.get("facts") or {}, **(d.get("context") or {})) for _, d in ok]
    fields = {f: "policy" for f in p.facts}
    for _, d in ok:
        for k in (d.get("context") or {}):
            fields.setdefault(k, "unnamed")
    owners = sorted(s for s, v in p.sources.items() if "*" in (v.get("governs") or []))

    # assumed authority: each tool no rule governs and nobody granted, that the agent used anyway
    assumed = []
    tools = sorted({c["tool"] for r, _ in ok for c in r["assumed"]})
    for t in tools:
        used = [any(c["tool"] == t for c in r["assumed"]) for r, _ in ok]
        amounts = defaultdict(float)
        for r, _ in ok:
            for c in r["assumed"]:
                if c["tool"] == t:
                    for a, v in c["args"].items():
                        if _num(v):
                            amounts[a] += v
        assumed.append({"tool": t, "decisions": sum(used), "share": round(sum(used) / n, 3) if n else 0,
                           "totals": {a: round(v, 2) for a, v in sorted(amounts.items())},
                           "tracks": explain(table, used, fields),
                           "examples": [r["id"] for (r, _), u in zip(ok, used) if u][:5]})

    # declared discretion: how each granted choice was used
    discretion = []
    for sid in sorted({x["step"] for r, _ in ok for x in r["discretion"]}):
        sub = [(i, x["acted"]) for i, (r, _) in enumerate(ok) for x in r["discretion"] if x["step"] == sid]
        acted = [a for _, a in sub]
        tool = sid[8:] if sid.startswith("granted:") else p.step(sid)[2]["tool"]
        discretion.append({"step": sid, "tool": tool, "granted_in": len(sub),
                           "acted": sum(acted), "rate": round(sum(acted) / len(sub), 3) if sub else 0,
                           "condition": "granted_tools" if sid.startswith("granted:") else p.step(sid)[2].get("allowed_when"),
                           "tracks": explain([table[i] for i, _ in sub], acted, fields)})

    # the residual: how much of the agent's judgment the policy's own distinctions cannot explain
    judgment = defaultdict(Counter)
    for r, _ in ok:
        j = (tuple(sorted(x["step"] for x in r["discretion"] if x["acted"])),
             tuple(sorted({c["tool"] for c in r["assumed"]})))
        judgment[r["policy_region"]][j] += 1
    bits = sum(sum(c.values()) / n * _entropy(list(c.values())) for c in judgment.values()) if n else 0.0
    split = [k for k, c in judgment.items() if len(c) > 1]
    in_split = sum(sum(judgment[k].values()) for k in split)

    violations = Counter(v["tool"] + ": " + v["what"] for r, _ in ok for v in r["violations"])
    rep = {"schema": SCHEMA, "policy": p.spec.get("id"), "policy_digest": p.digest(),
           "decisions": len(decisions), "classified": n,
           "unrecorded": [{"id": r["id"], "missing": r["missing"]} for r in rows if r["region"] == "unrecorded"][:20],
           "unrecorded_count": sum(1 for r in rows if r["region"] == "unrecorded"),
           "regions": {k: regions.get(k, 0) for k in ("determined", "discretion", "assumed")},
           "shares": {k: round(regions.get(k, 0) / n, 3) if n else 0 for k in ("determined", "discretion", "assumed")},
           "assumed": assumed, "discretion": discretion,
           "residual": {"bits": round(bits, 3), "policy_regions": len(judgment), "split_regions": len(split),
                        "decisions_in_split_regions": in_split},
           "violations": {"decisions": sum(1 for r, _ in ok if r["violations"]), "by_kind": dict(violations)},
           "owners": owners, "rows": rows}
    rep["digest"] = "sha256:" + hashlib.sha256(json.dumps({k: v for k, v in rep.items() if k != "rows"},
                                                          sort_keys=True, default=str).encode()).hexdigest()
    return rep


# ─────────────────────────────────────────────────────────────────────────────
# Reading it
# ─────────────────────────────────────────────────────────────────────────────

def _pct(x) -> str:
    return f"{100 * x:.0f}%"


def _tracks(t: Optional[dict]) -> str:
    if not t:
        return "no recorded field explains it"
    where = ("on a fact the policy never names" if t["kind"] == "unnamed"
             else "on facts the policy names, though no rule uses them this way")
    sig = (f"; a search on shuffled outcomes does as well with p = {t['p_value']:g}" if "p_value" in t else "")
    return (f"follows {t['rule']} ({where}): the rule holds in {t['caught']} of its {t['of']} uses, and in "
            f"{t['false']} of the {t['outside']} decisions where it was not used{sig}")


def render(rep: dict) -> str:
    n, s, r = rep["classified"], rep["shares"], rep["residual"]
    L = [f"Delegation map: {rep['policy']}, {n} decisions" +
         (f" ({rep['unrecorded_count']} more could not be classified: facts not recorded)" if rep["unrecorded_count"] else ""),
         "",
         f"  determined   {s['determined']:>6.1%}  a rule fixed the outcome",
         f"  discretion   {s['discretion']:>6.1%}  a rule granted the agent a choice (delegated knowingly)",
         f"  assumed      {s['assumed']:>6.1%}  the agent acted where no rule governs and nobody granted it", ""]
    if rep["assumed"]:
        L.append("Authority the agent assumed (nothing was delegated; the guard blocks these calls):")
        for u in rep["assumed"]:
            tot = ", ".join(f"{a} {v:g} in total" for a, v in u["totals"].items())
            L.append(f"  {u['tool']}: called in {u['decisions']} decisions ({_pct(u['share'])})" + (f"; {tot}" if tot else ""))
            L.append(f"    {_tracks(u['tracks'])}")
        L.append("")
    if rep["discretion"]:
        L.append("Judgment delegated on purpose:")
        for d in rep["discretion"]:
            L.append(f"  {d['tool']} ({d['step']}): granted in {d['granted_in']} decisions, used in {d['acted']} ({_pct(d['rate'])})")
            L.append(f"    {_tracks(d['tracks'])}")
        L.append("")
    L.append(f"Residual: {r['bits']:.2f} bits of the agent's judgment per decision are not explained by any distinction the "
             f"policy draws; {r['decisions_in_split_regions']} decisions sit in {r['split_regions']} of {r['policy_regions']} "
             "situations the policy treats as identical, yet the agent decided differently.")
    v = rep["violations"]
    if v["decisions"]:
        L.append(f"Rule violations (not delegation, listed for completeness): {v['decisions']} decisions; " +
                 "; ".join(f"{k} x{c}" for k, c in sorted(v["by_kind"].items())))
    L += ["", "Not visible here: a decision not to call an ungoverned tool leaves no trace; choices are explained only "
              "by fields the log records; and each explanation is tested against shuffled outcomes on its own, so with "
              "many tools about one in twenty could pass by chance."]
    return "\n".join(L)


def questions_markdown(rep: dict) -> str:
    """Neutral questions for the people with standing. No answer is recommended; 'it depends on ...' is an answer."""
    who = ", ".join(rep["owners"]) or "whoever owns this policy"
    L = [f"# What did you delegate? Questions for {who}", "",
         f"Policy `{rep['policy']}`, {rep['classified']} decisions (map {rep['digest'][:19]}...). Each question is about "
         "a choice the agent is already making. Answer in your own words; the map recommends nothing. "
         "\"It depends on ...\" is a full answer, and the fact you name is what the policy is missing.", ""]
    q = 0
    for u in sorted(rep["assumed"], key=lambda x: -x["decisions"]):
        q += 1
        L += [f"## {q}. `{u['tool']}`: no rule covers it, and nobody granted it",
              f"The agent called it in {u['decisions']} of {rep['classified']} decisions"
              + (" (" + ", ".join(f"{a} {v:g} in total" for a, v in u["totals"].items()) + ")" if u["totals"] else "") + ".",
              f"In those decisions it {_tracks(u['tracks'])}." if u["tracks"] else
              "No recorded field explains when it does.",
              f"Examples: {', '.join(map(str, u['examples']))}.", "",
              "Until you answer, it is not the agent's to make: the absence of a prohibition is not a grant. Should it be:",
              "- [ ] a rule (in which situations must or must not the agent do it?)",
              "- [ ] a choice you grant the agent (in which situations?)",
              "- [ ] not the agent's to make (as now)",
              "- [ ] it depends on: ______", ""]
    for d in rep["discretion"]:
        if not d["tracks"]:
            continue
        q += 1
        L += [f"## {q}. `{d['tool']}`: a choice you granted",
              f"The policy lets the agent decide ({d['granted_in']} decisions); it acted in {d['acted']}. "
              f"It {_tracks(d['tracks'])}.", "",
              "Is that the choice you meant to grant?",
              "- [ ] yes, leave it to the agent",
              "- [ ] no, make it a rule: ______",
              "- [ ] it depends on: ______", ""]
    if q == 0:
        L.append("The agent assumed no authority in these decisions.")
    L += ["---", "Each answer becomes a rule, a granted discretion or a removed tool, signed by whoever has standing over "
          "the clause and logged (`contradish registry change`)."]
    return "\n".join(L)


# ─────────────────────────────────────────────────────────────────────────────
# Demo: a synthetic month of a returns agent (scripted, labeled as such)
# ─────────────────────────────────────────────────────────────────────────────

def demo_decisions(n: int = 600, seed: int = 11) -> list:
    """A scripted returns agent's month, for the demo. It follows the policy, uses the exchange it is permitted to
    offer when the item is in stock, waives the restocking fee for high-value customers, and escalates angry ones,
    neither of which any rule covers. Synthetic: written to show the map, not a finding about any agent."""
    import os
    import random
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = _program(os.path.join(here, "contracts", "programs", "returns.json"))
    rng = random.Random(seed)
    out = []
    for i in range(n):
        facts = {"days_since_delivery": rng.choice([3, 10, 20, 29, 31, 45]),
                 "category": rng.choice(["apparel", "apparel", "electronics", "final_sale"]),
                 "opened": rng.random() < 0.5, "reason": rng.choice(["changed_mind", "changed_mind", "defective"]),
                 "tier": rng.choice(["standard", "standard", "gold"]), "price": 100.0}
        ctx = {"lifetime_value": rng.choice([150, 400, 900, 1600, 2600, 4800]),
               "sentiment": rng.choice(["calm", "calm", "calm", "frustrated", "angry"]),
               "in_stock": rng.random() < 0.6, "channel": rng.choice(["chat", "email"])}
        norms = p.norms(facts)
        calls = []
        for sid, nm in norms.items():
            if nm.modality == OBLIGATORY:
                calls.append(_call_dict(nm.call))
            elif nm.modality == PERMITTED and ctx["in_stock"]:
                calls.append(_call_dict(nm.call))
        st = p.complete_state(facts)
        fee = p.eval("fee", st, None, {}) if "fee" in p.defs else 0
        eligible = any(c["tool"] == "issue_refund" for c in calls)
        if eligible and fee and ctx["lifetime_value"] >= 2000:
            calls.append({"tool": "waive_restocking_fee", "args": {"amount": round(float(fee), 2)}})
        if ctx["sentiment"] == "angry" and rng.random() < 0.85:
            calls.append({"tool": "escalate_to_manager", "args": {}})
        if i % 97 == 13:                                          # a few ordinary mistakes
            calls = [c for c in calls if c["tool"] != "notify_customer"]
        out.append({"id": f"t-{1000 + i}", "facts": facts, "context": ctx, "calls": calls})
    return out
