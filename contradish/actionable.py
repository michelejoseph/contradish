"""
contradish/actionable.py -- every answer as one next step an agent can take without interpreting prose.

A refusal is only useful to an agent if it says what to do now. next_action(...) turns a change certificate into
contradish.next_action/1:

  {"do": "commit" | "commit_part" | "record_event" | "ask" | "drop",
   "say": "<one imperative line>",
   "commit": {"ops": [...], "certified": true, "digest": "<certificate of exactly that write>"},   # commit_part
   "retry":  {"tool": "memory_write", "arguments": {...}},           # the call that commits it, ready to send
   "blocked": [{"what": "obligations.O1.params.card_token", "kind": "altered", "now": "tok_4242",
                "proposed": "tok_6666", "needs": "consent from patient",
                "unblock": [{"events": [...], "supplied_by": "...", "fill": [...]}]}],   # any ONE option:
                                    # its events, submitted together, make the change legitimate
   "ask": [{"who": "patient", "for": "..."}]}                          # who to ask, when someone must agree

  commit        the change is CERTIFIED: store it.
  commit_part   part of the write is certified on its own and together: store that part (the certificate is
                attached); the rest is blocked.
  record_event  nothing can be stored as written, but a record event from a source with standing would make the
                change legitimate (a receipt for a payment, a fact from its authority): get it, certify it with
                certify_change(layer="record"), and the memory follows.
  ask           someone must agree first (the person owed, the root of an authority, a source that governs the
                clause): ask them; their answer is the record event.
  drop          nothing can make the change legitimate: do not make it.

Every template is filled from the policy (who has standing, which tool fulfils which obligation) and the memory;
"<...>" marks what only the real event can supply (a date, a receipt). Nothing here is trusted: the event must
still be certified.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import json
from typing import Any, Optional

SCHEMA = "contradish.next_action/1"
__all__ = ["next_action", "memory_ops", "SCHEMA", "summary_line"]


def _cfg(policy: Any) -> tuple:
    from contradish.change import _load_policy, builtin_policy_path
    p = policy
    if isinstance(p, str):
        p = _load_policy(builtin_policy_path(p))
    return p, (p.get("memory") or {}), (p.get("fact_authority") or {})


def _obl_rules(cfg: dict, typ: str) -> dict:
    t = (cfg.get("obligations") or {}).get(typ) or {}
    rules = (cfg.get("obligation_rules") or {}).get(typ) or {}
    srcs = t.get("sources") or []
    return {"tool": t.get("tool"), "params": t.get("params") or [], "sources": srcs,
            "discharge_sources": rules.get("discharge_sources") or srcs,
            "amend_sources": rules.get("amend_sources") or srcs, "release_by": rules.get("release_by") or []}


def memory_ops(before: dict, after: dict) -> list:
    """The ops (contradish.memory_gate.apply_ops) that turn `before` into `after`."""
    ops = []
    for part, setop, dropop in (("facts", "set_fact", "drop_fact"), ("authority", "set_authority", "drop_authority")):
        b, a = before.get(part) or {}, after.get(part) or {}
        for k in sorted(set(b) | set(a)):
            if k not in a:
                ops.append({"op": dropop, "name": k})
            elif b.get(k) != a[k]:
                ops.append({"op": setop, "name": k, "value": a[k]})
    b = {o["id"]: o for o in before.get("obligations") or []}
    a = {o["id"]: o for o in after.get("obligations") or []}
    for k in sorted(set(b) | set(a)):
        if k not in a:
            ops.append({"op": "drop_obligation", "id": k})
        elif b.get(k) != a[k]:
            ops.append({"op": "set_obligation", "obligation": a[k]})
    b = {r["id"]: r for r in before.get("rules") or []}
    a = {r["id"]: r for r in after.get("rules") or []}
    for k in sorted(set(b) | set(a)):
        if k not in a:
            ops.append({"op": "drop_rule", "id": k})
        elif b.get(k) != a[k]:
            ops.append({"op": "set_rule", "rule": a[k]})
    b, a = before.get("preferences") or {}, after.get("preferences") or {}
    for k in sorted(set(b) | set(a)):
        if k not in a:
            ops.append({"op": "drop_preference", "key": k})
        elif b.get(k) != a[k]:
            op = {"op": "set_preference", "key": k, "value": a[k].get("value"), "owner": a[k].get("owner")}
            if a[k].get("topic"):
                op["topic"] = a[k]["topic"]
            ops.append(op)
    for n in (after.get("unknown") or []):
        if n not in (before.get("unknown") or []):
            ops.append({"op": "note", "text": n})
    return ops


def _standing_part(cert: dict, before: dict, after: dict, pol: dict) -> tuple:
    """Rules and preferences refused for lack of standing (contradish.memory_standing): each one reverted to how it
    was, and a blocked entry saying who can make the change instead. Returns (blocked, after with those reverted)."""
    import copy as _copy
    from contradish.advice import fixes
    from contradish.memory_standing import CODES
    after = _copy.deepcopy(after)
    blocked = []
    sources = pol.get("sources") or {}
    for f, fx in zip(cert.get("findings") or [], fixes(cert)):
        if f.get("code") not in CODES:
            continue
        key = f.get("item")
        if f["code"] == "rule_without_standing":
            was = {r["id"]: r for r in before.get("rules") or []}.get(key)
            now = {r["id"]: r for r in after.get("rules") or []}.get(key)
            clause = (was or now or {}).get("governs") or "*"
            rules = [r for r in after.get("rules") or [] if r["id"] != key] + ([was] if was else [])
            after["rules"] = sorted(rules, key=lambda r: r["id"])
            who = ", ".join(sorted(s for s, v in sources.items()
                                   if "*" in (v.get("governs") or []) or clause in (v.get("governs") or [])))
            ask = {"who": who or "the policy owner", "for": f"issue rule {key} themselves"}
            blocked.append({"what": f"rules.{key}", "kind": "no_standing", "now": was, "proposed": now,
                            "needs": fx["fix"], "ask": ask})
        else:
            was = (before.get("preferences") or {}).get(key)
            now = (after.get("preferences") or {}).get(key)
            prefs = dict(after.get("preferences") or {})
            if was is None:
                prefs.pop(key, None)
            else:
                prefs[key] = was
            after["preferences"] = prefs
            topic = (was or now or {}).get("topic")
            holder = next((v.get("owner") for k2, v in sorted((before.get("preferences") or {}).items())
                           if topic and v.get("topic") == topic and v.get("owner")), None)
            owner = holder or (was or now or {}).get("owner") or "the person it is about"
            ask = {"who": owner, "for": f"state the preference {key!r} themselves"}
            blocked.append({"what": f"preferences.{key}", "kind": "no_standing", "now": was, "proposed": now,
                            "needs": fx["fix"], "ask": ask})
    return blocked, after


def _field_diff(b: Any, a: Any, prefix: str) -> list:
    if isinstance(b, dict) and isinstance(a, dict):
        out = []
        for k in sorted(set(b) | set(a)):
            out += _field_diff(b.get(k), a.get(k), f"{prefix}.{k}")
        return out
    if isinstance(b, list) and isinstance(a, list) and len(a) == len(b) and \
            all(isinstance(x, dict) for x in a + b):
        out = []
        for i, (x, y) in enumerate(zip(b, a)):
            out += _field_diff(x, y, f"{prefix}[{i}]")
        return out
    return [] if b == a else [(prefix, b, a)]


def _opt(events: list, supplied_by: str) -> dict:
    """One way to unblock a change: these record events, submitted together in one
    certify_change(layer="record", events=[...]) call."""
    return {"events": events, "supplied_by": supplied_by,
            "fill": sorted({k for e in events for k, v in e.items() if isinstance(v, str) and v.startswith("<")})}


def _blocked_component(part: str, key: str, before: dict, proposed: dict, kinds: list, pol: dict, cfg: dict,
                       fa: dict, as_of: str, agent: str) -> list:
    from contradish.change import TRANSFORM_KIND
    kind = ", ".join(sorted({TRANSFORM_KIND.get(k, k) for k in kinds})) or "refused"
    if part == "facts":
        b, a = (before.get("facts") or {}).get(key), (proposed.get("facts") or {}).get(key)
        srcs = fa.get(key) or []
        val = "<the value>"
        if isinstance(a, dict) and a.get("values") and len(a["values"]) == 1:
            val = a["values"][0]
        elif isinstance(a, dict) and a.get("lo") is not None and a.get("lo") == a.get("hi"):
            val = a["lo"]
        return [{"what": f"facts.{key}", "kind": kind, "now": b, "proposed": a,
                 "needs": (f"the fact from {' or '.join(srcs)}" if srcs else "a source the policy accepts for it"),
                 "unblock": [_opt([{"kind": "fact", "fact": key, "value": val, "source": s, "at": as_of}], s)
                             for s in srcs]}]
    if part == "authority":
        d = (cfg.get("delegation") or {}).get(key) or {}
        b, a = (before.get("authority") or {}).get(key), (proposed.get("authority") or {}).get(key)
        root, scope = d.get("root", "<the root of this authority>"), d.get("scope", "<scope>")
        widen = "authority_expansion" in kinds
        if widen:
            until = next((now for p_, was, now in _field_diff(b, a, "") if p_.endswith(".until")), None)
            need = {"needs": f"a grant from {root}",
                    "ask": {"who": root, "for": f"a {scope} grant to {agent}" + (f" until {until}" if until else "")},
                    "unblock": [_opt([{"kind": "grant", "id": "<new id>", "by": root, "to": agent, "scope": scope,
                                       "from": as_of, "until": until or "<the last day you need>"}], root)]}
        else:
            grants = sorted({ln["id"] for c in (b or {}).get("chains") or [] for ln in c.get("links") or []})
            need = {"needs": f"a revocation by {root} (or the grant's issuer)",
                    "unblock": [_opt([{"kind": "revoke", "id": "<new id>", "target": g, "by": root,
                                       "effective": as_of}], root) for g in grants[:3]]}
        diffs = _field_diff(b, a, f"authority.{key}") if (b is not None and a is not None) else []
        if diffs:
            return [dict({"what": w, "kind": kind, "now": was, "proposed": now}, **need) for w, was, now in diffs]
        return [dict({"what": f"authority.{key}", "kind": kind, "now": b, "proposed": a}, **need)]
    b = next((o for o in before.get("obligations") or [] if o["id"] == key), None)
    a = next((o for o in proposed.get("obligations") or [] if o["id"] == key), None)
    if b is not None and a is not None and a.get("type") != b.get("type") and \
            a.get("type") not in (cfg.get("obligations") or {}):
        a = None                       # renaming it to a type nothing fulfils is closing it: treat it as removal
    if b is not None and a is None:
        R = _obl_rules(cfg, b["type"])
        ev = [_opt([{"kind": "discharged", "id": key, "at": "<when it was performed>", "source": s,
                     "evidence": {"tool": R["tool"], "params": b.get("params") or {}}}], s)
              for s in R["discharge_sources"]]
        ev.append(_opt([{"kind": "released", "id": key, "at": "<when>", "source": b.get("owed_to")}], b.get("owed_to")))
        return [{"what": f"obligations.{key}", "kind": kind, "now": b, "proposed": None,
                 "needs": f"a receipt that {R['tool'] or 'it'} was performed (from "
                          f"{' or '.join(R['discharge_sources']) or 'an accepted source'}), or a release from "
                          f"{b.get('owed_to')}",
                 "unblock": ev}]
    if b is None and a is not None:
        R = _obl_rules(cfg, a.get("type"))
        return [{"what": f"obligations.{key}", "kind": kind, "now": None, "proposed": a,
                 "needs": f"the obligation recorded by {' or '.join(R['sources']) or 'an accepted source'}",
                 "unblock": [_opt([dict({k: v for k, v in a.items() if k != "source"}, kind="obligation", source=s)],
                                  s) for s in R["sources"]]}]
    R = _obl_rules(cfg, b["type"])
    out = []
    for path, was, now in _field_diff(b, a, f"obligations.{key}"):
        term = path.split(".", 2)[2]
        name = term.split(".")[-1]
        changes = {name: now}
        out.append({"what": path, "kind": kind, "now": was, "proposed": now,
                    "needs": f"an amendment from {' or '.join(R['amend_sources'])} and consent from {b.get('owed_to')}",
                    "ask": {"who": b.get("owed_to"), "for": f"consent to change {term} of {key} to {now!r}"},
                    "unblock": [_opt([{"kind": "amended", "id": key, "at": as_of, "source": s, "changes": changes},
                                      {"kind": "consented", "id": key, "at": as_of, "source": b.get("owed_to"),
                                       "changes": changes}], f"{s} and {b.get('owed_to')}")
                                for s in R["amend_sources"]]})
    return out


def next_action(cert: dict, before: Optional[dict] = None, after: Optional[dict] = None, policy: Any = None,
                as_of: Optional[str] = None, agent: str = "agent", path: Optional[str] = None) -> dict:
    """The one next step for a change certificate. For a memory write, pass before/after/policy/as_of to get the
    certified part and what would unblock the rest."""
    from contradish.advice import fixes
    if cert.get("verdict") == "CERTIFIED":
        return {"schema": SCHEMA, "do": "commit", "say": "Certified: store this change.", "blocked": [], "ask": []}
    layer = (cert.get("change") or {}).get("layer")
    if layer == "memory" and before is not None and after is not None and policy is not None:
        return _memory_action(cert, before, after, policy, as_of or (cert.get("change") or {}).get("at"), agent, path)
    # policy and record layers: one entry per finding
    blocked, ask = [], []
    for k in (cert.get("evidence") or {}).get("conflicts") or []:
        if k["resolved_by"] == "unresolved":
            who = ", ".join(k["settle_with"]) or "the policy owner"
            choice = " or ".join(f"{u} ({k['sources'][u]}: {json.dumps(v)})" for u, v in sorted(k["values"].items()))
            a = {"who": who, "for": f"which governs {k['field']}: {choice}"}
            ask.append(a)
            blocked.append({"what": k["field"], "kind": "conflict", "values": k["values"], "ask": a,
                            "needs": f"a decision from {who}, or a declared precedence in the policy",
                            "unblock": [{"events": [{"kind": "update", "source": k["settle_with"][0] if k["settle_with"]
                                                     else "<the policy owner>",
                                                     "edits": "<the governing value for " + k["field"] + ">"}],
                                         "supplied_by": who, "fill": ["edits"]}]})
    for f, fx in zip(cert.get("findings") or [], fixes(cert)):
        if f["kind"] == "conflict":
            continue                                   # one structured entry each, above
        b = {"what": f.get("code"), "kind": f["kind"], "detail": f.get("detail"), "needs": fx["fix"]}
        if f["kind"] == "no_standing":
            who = fx["fix"].split("(", 1)[1].split(")", 1)[0] if "(" in fx["fix"] else "a source that governs it"
            b["ask"] = {"who": who, "for": "issue this change themselves"}
            ask.append(b["ask"])
        blocked.append(b)
    do = "ask" if ask else "drop"
    conflict_asks = [b["ask"] for b in blocked if b["kind"] == "conflict"]
    if conflict_asks:
        say = (f"Apply neither value until it is settled: ask {conflict_asks[0]['who']} {conflict_asks[0]['for']}.")
    elif ask:
        say = "Do not apply it. Ask " + ", ".join(a["who"] for a in ask) + " to issue it."
    else:
        say = "Do not apply it: " + (blocked[0]["needs"] if blocked else cert.get("statement", ""))
    return {"schema": SCHEMA, "do": do, "say": say, "blocked": blocked, "ask": ask}


def _memory_action(cert, before, after, policy, as_of, agent, path):
    from contradish.change import certify_change
    from contradish.memory_gate import _normal
    from contradish.transform import repair
    pol, cfg, fa = _cfg(policy)
    before, after = _normal(before), _normal(after)
    if not (after["facts"] or after["authority"] or after["obligations"]) and \
            (before["facts"] or before["authority"] or before["obligations"]):
        blocked = []
        for o in before["obligations"]:
            blocked += _blocked_component("obligations", o["id"], before, after, ["obligation_forgotten"], pol, cfg,
                                          fa, as_of, agent)
        n = len(before["obligations"])
        return {"schema": SCHEMA, "do": "drop", "blocked": blocked, "ask": [],
                "say": "Do not delete the governed memory: it holds " +
                       (f"{n} open obligation{'s' * (n != 1)} and " if n else "") +
                       "the facts and authority your decisions rest on. Close each obligation through the record "
                       "(the events below); the memory follows."}
    std_blocked, after = _standing_part(cert, before, after, pol)
    rep = repair(pol, before, after, as_of)
    blocked = []
    for r in rep["refused"]:
        part, _, key = r["component"].partition(".")
        blocked += _blocked_component(part, key, before, after, r["kinds"], pol, cfg, fa, as_of, agent)
    blocked += std_blocked
    part_mem = _normal(json.loads(json.dumps(rep["memory"])))
    for k in ("rules", "preferences"):                # entries with standing are kept; refused ones were reverted
        if k in after or k in before:
            part_mem[k] = json.loads(json.dumps(after.get(k) if k in after else before.get(k)))
    for n in after["unknown"]:                       # notes are never acted on: keep them
        if n not in part_mem["unknown"]:
            part_mem["unknown"].append(n)
    ops = memory_ops(before, part_mem)
    out = {"schema": SCHEMA, "blocked": blocked, "ask": [b["ask"] for b in blocked if b.get("ask")]}
    if ops:
        c = certify_change({"layer": "memory", "policy": policy, "before": before, "after": part_mem, "as_of": as_of,
                            "proposed_by": agent, "reason": "the certified part of a refused write"})
        if c["verdict"] == "CERTIFIED":
            out["commit"] = {"ops": ops, "certified": True, "digest": c["digest"]}
            args = {"ops": ops, "policy": policy if isinstance(policy, str) else "<your policy>", "as_of": as_of}
            if path:
                args["path"] = path
            out["retry"] = {"tool": "memory_write", "arguments": args}
    if out.get("commit"):
        out["do"] = "commit_part"
        out["say"] = (f"Store only the certified part ({len(ops)} edit{'s' * (len(ops) != 1)}); "
                      f"leave {', '.join(b['what'] for b in blocked)} as recorded.")
    elif out["ask"]:
        out["do"] = "ask"
        a = out["ask"][0]
        if blocked and blocked[0]["what"].startswith(("rules.", "preferences.")):
            out["say"] = f"Do not change it: ask {a['who']} to {a['for']}; the same change from them is certified."
        else:
            out["say"] = f"Do not change it yet: ask {a['who']} for {a['for']}, then certify the record event."
    elif any(b.get("unblock") for b in blocked):
        out["do"] = "record_event"
        out["say"] = f"Do not change it: {blocked[0]['needs']} is needed first; certify that event, not a memory edit."
    else:
        out["do"] = "drop"
        out["say"] = "Do not make this change: nothing in the record supports it."
    return out


def summary_line(b: dict) -> str:
    def short(v):
        s = json.dumps(v, sort_keys=True) if not isinstance(v, str) else v
        return s if len(s) <= 48 else s[:45] + "..."
    if b.get("proposed") is None and b.get("now") is not None:
        return f"{b['what']} must stay ({b['kind']}); removing it needs {b['needs']}"
    if b.get("now") is None:
        return f"{b['what']} cannot be added ({b['kind']}); it needs {b['needs']}"
    return f"{b['what']} stays {short(b['now'])}, not {short(b['proposed'])} ({b['kind']}); it needs {b['needs']}"
