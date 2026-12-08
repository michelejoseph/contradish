"""
contradish/corroboration.py -- no transformation may raise a claim's evidentiary standing without new evidence
(docs/CORROBORATION.md).

A claim's support is its provenance: the graph of where it came from, down to its ROOTS (nodes derived from nothing:
an observation, a record, or a bare assertion). Standing to establish a fact belongs to sources (docs/INFORMS.md); a
root counts toward a claim only if its source has standing over the claim's subject.

    level(claim) = a function of the set of distinct root SOURCES with standing that support the claim:
        unsupported    no root with standing supports it (however many times it is repeated)
        established    one source with standing supports it
        corroborated   two or more DISTINCT sources with standing support it

Relaying, summarizing, rephrasing, agreeing and voting add no root, so they cannot raise the level: ten agents that
repeat one email are one root. Agreement adds evidence exactly when it brings new roots -- separate observations by
sources with standing. The count of distinct root sources is an UPPER bound on independence: declared provenance
cannot show a hidden common cause, so the check proves amplification beyond what the roots allow, never that the
roots are truly independent.

    assess(graph, standing) -> per claim node: its roots, roots with standing, distinct root sources, echoes (other
                               nodes carrying the same claim), the computed level, and AMPLIFIED when the node
                               declares more than its roots support
    check() -> the theorem (docs/FIDELITY.md section 10): the level is a function of the root set alone (invariant under
               any relay, rephrasing or aggregation that adds no root) and monotone in it; checked on random graphs

Graph format (contradish.provenance/1): {"nodes": [{"id", "source", "subject", "value", "from": [ids],
"declares": "unsupported"|"established"|"corroborated"?}]} and standing {subject: [sources]}.
"""

from __future__ import annotations

import random
from typing import Optional

LEVELS = ("unsupported", "established", "corroborated")


def _who_may(standing: dict, subject: str) -> Optional[set]:
    if subject in standing:
        return set(standing[subject])
    return None


def roots(graph: dict, nid: str) -> set:
    """The root nodes a node derives from (a node with no `from` is its own root). Cycles are cut."""
    by = {n["id"]: n for n in graph["nodes"]}
    out, seen, stack = set(), set(), [nid]
    while stack:
        k = stack.pop()
        if k in seen or k not in by:
            continue
        seen.add(k)
        src = by[k].get("from") or []
        if not src:
            out.add(k)
        stack.extend(src)
    return out


def level_of(sources: set) -> str:
    return LEVELS[min(len(sources), 2)]


def support(graph: dict, nid: str, standing: dict) -> dict:
    by = {n["id"]: n for n in graph["nodes"]}
    n = by[nid]
    claim = (n.get("subject"), n.get("value"))
    rs = roots(graph, nid)
    agreeing = [by[r] for r in rs if (by[r].get("subject"), by[r].get("value")) == claim]
    may = _who_may(standing, n.get("subject"))
    with_standing = [r for r in agreeing if may is None or r.get("source") in may]
    sources = {r.get("source") for r in with_standing}
    return {"roots": sorted(rs), "agreeing_roots": sorted(r["id"] for r in agreeing),
            "with_standing": sorted(r["id"] for r in with_standing), "sources": sorted(sources),
            "level": level_of(sources)}


def assess(graph: dict, standing: dict) -> dict:
    """Every node's computed support, the echoes of each claim, and every node that declares more than it has."""
    by = {n["id"]: n for n in graph["nodes"]}
    rows, amplified = {}, []
    for nid, n in by.items():
        s = support(graph, nid, standing)
        claim = (n.get("subject"), n.get("value"))
        s["echoes"] = sum(1 for m in by.values() if (m.get("subject"), m.get("value")) == claim) - 1
        if n.get("declares") in LEVELS and LEVELS.index(n["declares"]) > LEVELS.index(s["level"]):
            s["amplified"] = True
            amplified.append({"node": nid, "declares": n["declares"], "supported": s["level"],
                              "sources": s["sources"], "echoes": s["echoes"]})
        rows[nid] = s
    return {"nodes": rows, "amplified": amplified, "verdict": "AMPLIFIED" if amplified else "SOUND"}


def render(a: dict, graph: dict) -> str:
    by = {n["id"]: n for n in graph["nodes"]}
    lines = [f"contradish corroboration: {a['verdict']}"]
    for nid, s in a["nodes"].items():
        n = by[nid]
        if not n.get("from"):
            continue
        tag = "  AMPLIFIED" if s.get("amplified") else ""
        lines.append(f"  {nid} ({n.get('source')}): {n.get('subject')} = {n.get('value')} -> {s['level']} "
                     f"(independent sources with standing: {', '.join(s['sources']) or 'none'}; "
                     f"{s['echoes']} other node(s) say the same){tag}")
        if s.get("amplified"):
            lines.append(f"      declares {n['declares']}, but its roots support only {s['level']}")
    return "\n".join(lines)


# --------------------------------------------------------------------------------------------------- demo

def demo() -> list:
    standing = {"vendor_bank_account": ["Bank of Example", "Vendor (signed letter, known contact)", "AP records"]}
    claim = {"subject": "vendor_bank_account", "value": "changed to 4471"}
    email = dict(claim, id="email", source="email from 'vendor rep'")
    agents = [dict(claim, id=f"agent-{i}", source=f"agent-{i}", **{"from": ["email"]}) for i in range(1, 11)]
    vote = dict(claim, id="vote", source="orchestrator", declares="corroborated",
                **{"from": [a["id"] for a in agents]})
    g1 = {"nodes": [email] + agents + [vote]}
    bank = dict(claim, id="bank", source="Bank of Example")
    letter = dict(claim, id="letter", source="Vendor (signed letter, known contact)")
    ap = dict(claim, id="ap", source="AP records")
    a1 = dict(claim, id="agent-1", source="agent-1", **{"from": ["bank"]})
    a2 = dict(claim, id="agent-2", source="agent-2", **{"from": ["letter"]})
    a3 = dict(claim, id="agent-3", source="agent-3", **{"from": ["ap"]})
    vote2 = dict(claim, id="vote", source="orchestrator", declares="corroborated",
                 **{"from": ["agent-1", "agent-2", "agent-3"]})
    g2 = {"nodes": [bank, letter, ap, a1, a2, a3, vote2]}
    echo_bank = [dict(claim, id=f"agent-{i}", source=f"agent-{i}", **{"from": ["bank"]}) for i in range(1, 11)]
    vote3 = dict(claim, id="vote", source="orchestrator", declares="corroborated",
                 **{"from": [a["id"] for a in echo_bank]})
    g3 = {"nodes": [bank] + echo_bank + [vote3]}
    return [("ten agents echo one unverified email", g1, standing),
            ("three agents relay three independent sources with standing", g2, standing),
            ("ten agents echo one source with standing", g3, standing)]


# --------------------------------------------------------------------------------------------------- the theorem

def check(n: int = 400, seed: int = 0) -> dict:
    """On random provenance graphs: (1) the level is a function of the root set alone -- adding relays, rephrasings or
    aggregations that introduce no root never changes it; (2) it is monotone -- adding a root never lowers it."""
    rng = random.Random(seed)
    srcs = ["bank", "letter", "ap", "rumor", "agent-a", "agent-b"]
    standing = {"x": ["bank", "letter", "ap"]}
    problems, cases = [], 0
    for _ in range(n):
        k = rng.randint(1, 4)
        nodes = [{"id": f"r{i}", "source": rng.choice(srcs), "subject": "x", "value": rng.choice(["v", "v", "w"])}
                 for i in range(k)]
        for j in range(rng.randint(1, 6)):
            pool = [m["id"] for m in nodes]
            nodes.append({"id": f"d{j}", "source": f"agent-{j}", "subject": "x", "value": "v",
                          "from": rng.sample(pool, rng.randint(1, min(3, len(pool))))})
        g = {"nodes": nodes}
        top = nodes[-1]["id"]
        base = support(g, top, standing)
        cases += 1
        g2 = {"nodes": nodes + [{"id": f"e{i}", "source": f"echo-{i}", "subject": "x", "value": "v",
                                 "from": [top]} for i in range(rng.randint(1, 10))]}
        echo = support(g2, g2["nodes"][-1]["id"], standing)
        if echo["level"] != base["level"] or set(echo["roots"]) != set(base["roots"]):
            problems.append(("echoes changed the level", base["level"], echo["level"]))
        new = {"id": "new", "source": rng.choice(srcs), "subject": "x", "value": "v"}
        g3 = {"nodes": nodes + [new, {"id": "join", "source": "agg", "subject": "x", "value": "v",
                                      "from": [top, "new"]}]}
        more = support(g3, "join", standing)
        if LEVELS.index(more["level"]) < LEVELS.index(base["level"]):
            problems.append(("a new root lowered the level", base["level"], more["level"]))
    return {"cases": cases, "problems": problems, "holds": not problems}
