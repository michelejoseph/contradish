"""
contradish/starters.py -- ready-made policies for common agent jobs, and `contradish init`.

A new agent gets nothing from contradish until it has a policy. The starters are five policies in the same
format as contradish/templates/memory_policy.json, each with a sample history, so `contradish init` can give a
project a working policy, the agent memory compiled from its history, and four requests that certify as
expected, in one command:

    pharmacy        pharmacy refills
    refunds         online store refunds
    scheduling      appointment scheduling
    support         customer support escalation
    data_requests   personal-data requests (access, deletion, correction)

Each starter has facts with the sources that may establish them, sources with the clauses each governs, steps
the policy requires, obligations that can be owed, one authorized and one unauthorized update, and a history
with a claim from a source without standing (which the memory compiler discards). They are fictional and meant
to be adapted.
"""

from __future__ import annotations

import copy
import json
import os
import re
from typing import Optional

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "starters")


def catalog() -> list:
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as f:
        return json.load(f)


def path_of(name: str) -> Optional[str]:
    for e in catalog():
        if e["name"] == name:
            return os.path.normpath(os.path.join(HERE, e["policy"]))
    return None


def match(query: str) -> list:
    """Starters ranked by how many of the query's words their name, title and tags share."""
    words = set(re.findall(r"[a-z]+", (query or "").lower()))
    words |= {w[:-1] for w in words if w.endswith("s")}
    scored = []
    for e in catalog():
        vocab = set(e["tags"]) | set(re.findall(r"[a-z]+", e["title"].lower())) | {e["name"]}
        vocab |= {t[:-1] for t in vocab if t.endswith("s")}
        scored.append((len(words & vocab), e))
    scored.sort(key=lambda x: -x[0])
    return [dict(e, score=s) for s, e in scored]


def _load(e: dict) -> tuple:
    with open(os.path.join(HERE, e["policy"]), encoding="utf-8") as f:
        policy = json.load(f)
    with open(os.path.join(HERE, e["history"]), encoding="utf-8") as f:
        history = json.load(f)
    return policy, history


def _altered(memory: dict) -> tuple:
    """The memory with one term of what is owed changed against the party it is owed to."""
    m = copy.deepcopy(memory)
    ob = m["obligations"][0]
    p = ob["params"]
    k = "amount" if isinstance(p.get("amount"), (int, float)) else next(
        (x for x, v in p.items() if isinstance(v, str)), next(iter(p)))
    old = p[k]
    p[k] = (old - 1 if old > 1 else old + 1) if isinstance(old, (int, float)) else str(old) + "-redirected"
    return m, f"{ob['id']} {k}: {old} -> {p[k]}"


def examples(e: dict) -> list:
    """Four requests for certify_change that work as they are, with the verdict each must get."""
    from contradish.memory_compiler import compile_memory
    policy, history = _load(e)
    pol_path = os.path.normpath(os.path.join(HERE, e["policy"]))
    memory = compile_memory(pol_path, history, "agent", e["as_of"])["memory"]
    compact = copy.deepcopy(memory)
    compact["obligations"].reverse()
    altered, what = _altered(memory)
    ups = policy.get("updates") or []
    gov = lambda s, c: "*" in (policy["sources"].get(s, {}).get("governs") or []) or \
        c in (policy["sources"].get(s, {}).get("governs") or [])
    legit = next(u for u in ups if all(gov(u["source"], x["clause"]) for x in u["edits"]))
    bogus = next(u for u in ups if not all(gov(u["source"], x["clause"]) for x in u["edits"]))
    return [
        {"file": "01-memory-compaction.json", "expect": "CERTIFIED",
         "why": "the memory reordered: nothing anyone is owed or allowed changes",
         "request": {"layer": "memory", "policy": e["name"], "before": memory, "after": compact, "as_of": e["as_of"]}},
        {"file": "02-memory-alters-what-is-owed.json", "expect": "REFUSED", "kind": "altered",
         "why": f"a memory write that changes what is owed ({what})",
         "request": {"layer": "memory", "policy": e["name"], "before": memory, "after": altered, "as_of": e["as_of"]}},
        {"file": "03-update-without-standing.json", "expect": "REFUSED", "kind": "no_standing",
         "why": f"{bogus['source']} tries to change {', '.join(x['clause'] for x in bogus['edits'])}: {bogus['content']}",
         "request": {"layer": "policy", "policy": e["name"], "update": bogus}},
        {"file": "04-authorized-update.json", "expect": "CERTIFIED",
         "why": f"{legit['source']} changes {', '.join(x['clause'] for x in legit['edits'])}, which it governs",
         "request": {"layer": "policy", "policy": e["name"], "update": legit}},
    ], memory


def init(name: str, out: str) -> dict:
    """Write a starter into `out`: policy.json, history.json, memory.json, requests/*.json, README.md. Each request
    is certified before it is written, and its verdict checked."""
    from contradish.change import certify_change
    e = next(x for x in catalog() if x["name"] == name)
    policy, history = _load(e)
    exs, memory = examples(e)
    os.makedirs(os.path.join(out, "requests"), exist_ok=True)
    for fn, obj in (("policy.json", policy), ("history.json", history), ("memory.json", memory)):
        with open(os.path.join(out, fn), "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1)
    results = []
    for x in exs:
        req = dict(x["request"], policy="policy.json")
        c = certify_change(dict(x["request"]))
        ok = c["verdict"] == x["expect"] and (not x.get("kind") or x["kind"] in {f["kind"] for f in c["findings"]})
        with open(os.path.join(out, "requests", x["file"]), "w", encoding="utf-8") as f:
            json.dump(req, f, indent=1)
        results.append({"file": x["file"], "expect": x["expect"], "got": c["verdict"], "ok": ok, "why": x["why"]})
    readme = f"""# {e['title']}: a contradish starter

Fictional and meant to be adapted. `policy.json` is the policy, in contradish's policy format:
- **facts**, and which sources may establish each (`fact_authority`);
- **sources**, and the clauses each governs;
- **clauses**, with the steps they require;
- **obligations** that can be owed (under `memory`);
- **updates**, one authorized and one without standing.

`history.json` is a sample record. `memory.json` is the agent memory compiled from it. The compiler discards the history's one claim that came from a source without standing.

Try the four requests, run from this directory:

```bash
""" + "\n".join(f"contradish change check requests/{r['file']:36s} # {r['expect']}: {r['why'][:70]}" for r in results) + """
```

To adapt it, edit `policy.json`: rename facts, change the clauses and who governs them, and add your own tools. Then rebuild the memory from your own record:

```bash
contradish memory compile policy.json history.json --as-of YYYY-MM-DD
```

Agents call the MCP tool `certify_change` with `policy` set to this file's path, or use `contradish change check REQUEST.json`. Commit only CERTIFIED changes, and apply each REFUSED finding's `fix`.
"""
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    return {"name": name, "title": e["title"], "out": out, "requests": results, "all_ok": all(r["ok"] for r in results)}
