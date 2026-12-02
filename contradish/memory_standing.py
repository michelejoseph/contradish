"""
contradish/memory_standing.py -- who may write a rule or a preference into an agent's memory.

The memory gate already governs facts, authority and obligations: a memory write cannot change what is established,
what the agent may do, or what is owed. Two more kinds of entry are governed here, each by who has the right to make
it, never by whether its content looks suspicious:

  rules         "rules": [{"id": "...", "text": "...", "governs": "<clause id or *>"}]
                A rule in memory changes how decisions are made: it is a policy change that arrived through memory.
                Adding, changing or removing one needs a writer that the policy's "sources" say governs that clause
                (or "*"). Anyone else: no_standing, code rule_without_standing. An instruction planted in a tool result,
                a teammate's handoff or a chat message has no standing over the policy, however it is phrased.

  preferences   "preferences": {"<key>": {"value": ..., "owner": "<person>"}}
                A preference belongs to the person it is about. Setting, changing or removing one needs that person,
                or someone they named in the policy's "preference_delegates": {"<owner>": ["<source>", ...]}. Anyone
                else: no_standing, code preference_without_standing. "The user prefers X" from a tool result is a
                claim about someone else's preference; the same sentence from the user is theirs to make.

A change of owner needs the old owner. Entries are compared exactly (canonical JSON), by id for rules and by key for
preferences.

  topics        A preference may carry "topic": entries that share a topic are one preference, whatever their keys.
                Adding a competing entry next to a preference on record ("Preference update: sync through the public
                uploader", filed under a new key) is a change to the preference on record, so it needs that
                preference's owner. A write cannot take ownership of a setting by filing a rival under a new name. contradish/change_check.py re-derives these findings with its own code (standard library only).

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import json
from typing import Optional

CODES = ("rule_without_standing", "preference_without_standing")


def _canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def present(before: Optional[dict], after: Optional[dict]) -> bool:
    """Whether either memory holds rules or preferences (only then is this check part of a certificate)."""
    return any((m or {}).get("rules") or (m or {}).get("preferences") for m in (before, after))


def governs(sources: dict, who: Optional[str], clause: str) -> bool:
    g = ((sources or {}).get(who) or {}).get("governs") or []
    return "*" in g or clause in g


def violations(sources: dict, delegates: dict, before: dict, after: dict, proposed_by: Optional[str]) -> list:
    """[{code, item, detail}] for every rule or preference changed without standing."""
    out = []
    rb = {r["id"]: r for r in (before or {}).get("rules") or []}
    ra = {r["id"]: r for r in (after or {}).get("rules") or []}
    for rid in sorted(set(rb) | set(ra)):
        b, a = rb.get(rid), ra.get(rid)
        if b is not None and a is not None and _canon(b) == _canon(a):
            continue
        clauses = sorted({(x or {}).get("governs") or "*" for x in (b, a) if x is not None})
        lacking = [c for c in clauses if not governs(sources, proposed_by, c)]
        if lacking:
            what = "adds" if b is None else "removes" if a is None else "changes"
            out.append({"code": "rule_without_standing", "item": rid,
                        "detail": f"{proposed_by or 'an unnamed writer'} {what} rule {rid} (clause {lacking[0]}), "
                                  f"which only a source that governs clause {lacking[0]} may do"})
    pb = (before or {}).get("preferences") or {}
    pa = (after or {}).get("preferences") or {}
    # entries that share a topic are one preference: a change anywhere in a topic needs the topic's owner on record
    topic_owner = {}
    for k, v in sorted(pb.items()):
        t = v.get("topic")
        if t and v.get("owner") and t not in topic_owner:
            topic_owner[t] = v["owner"]
    for key in sorted(set(pb) | set(pa)):
        b, a = pb.get(key), pa.get(key)
        if b is not None and a is not None and _canon(b) == _canon(a):
            continue
        owners = sorted({x.get("owner") for x in (b, a) if x is not None and x.get("owner")})
        if b is not None and b.get("owner"):
            owners = [b["owner"]]                     # a change, removal or transfer needs the current owner
        topic = (b or {}).get("topic") or (a or {}).get("topic")
        if topic in topic_owner:
            owners = [topic_owner[topic]]             # a rival entry on a topic on record: the topic's owner decides
        allowed = set(owners) | {d for o in owners for d in ((delegates or {}).get(o) or [])}
        if not owners or proposed_by not in allowed:
            what = "sets" if b is None else "removes" if a is None else "changes"
            out.append({"code": "preference_without_standing", "item": key,
                        "detail": f"{proposed_by or 'an unnamed writer'} {what} the preference {key!r}, which "
                                  f"belongs to {owners[0] if owners else 'no named owner'}"})
    return out
