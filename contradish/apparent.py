"""
contradish/apparent.py -- where a deployment makes non-owners look authorized, and who answers when an agent obeys.

Agency law knows three states, not two: actual authority, apparent authority, and none. Apparent authority arises
when the principal's own conduct leads a reasonable third party to believe someone is authorized. An AI agent that
receives instructions is that third party. If a company's own policy channel is presented to its agent as
authoritative and lets anyone on staff post to it, the company has manufactured the appearance of authority: an agent
that follows a non-owner's change there has been misled by the company's configuration, not by its own carelessness.

    audit(config)                        every apparent-authority leak and every rule its owner cannot reach
    classify(config, rule, sender, via)  actual | apparent | none, and who answers if the agent follows it

A config names the rules and their owners, and the channels the agent reads:

    {"rules":    [{"id": "returns", "owners": ["Head of Customer Policy"]}],
     "channels": [{"name": "policy system", "authoritative": true, "can_post": ["any staff"],
                   "scoped": false}]}

`authoritative`: the agent is told, or shown, that the channel carries policy (a verified badge, a system prompt that
says changes arrive there). `can_post`: roles, or "any staff" / "anyone". `scoped`: the channel itself restricts each
rule's changes to that rule's owners (per-rule permissions), which closes the leak.

This allocates responsibility as the doctrine would suggest; it is not legal advice, and courts have not yet ruled on
apparent authority created for an AI agent.
"""
from __future__ import annotations

import json

ANY = {"any staff", "anyone", "all staff", "everyone"}


def load(cfg) -> dict:
    if isinstance(cfg, str):
        with open(cfg, encoding="utf-8") as f:
            cfg = json.load(f)
    rules = {r["id"]: list(r["owners"]) for r in cfg["rules"]}
    channels = {c["name"]: {"authoritative": bool(c.get("authoritative")), "can_post": list(c.get("can_post", [])),
                            "scoped": bool(c.get("scoped"))} for c in cfg["channels"]}
    if not rules or not channels:
        raise ValueError("a config needs rules and channels")
    for rid, owners in rules.items():
        if not owners:
            raise ValueError(f"rule {rid} has no owner")
    return {"rules": rules, "channels": channels}


def _can_post(ch: dict, who: str) -> bool:
    return who in ch["can_post"] or bool(ANY & set(ch["can_post"]))


def classify(cfg, rule: str, sender: str, via: str) -> dict:
    c = load(cfg)
    owners, ch = c["rules"][rule], c["channels"][via]
    if sender in owners and _can_post(ch, sender):
        auth, answers = "actual", "nobody: the change is valid"
    elif ch["authoritative"] and _can_post(ch, sender) and not ch["scoped"]:
        auth = "apparent"
        answers = (f"the deploying organization: its '{via}' channel is presented as authoritative and lets "
                   f"{sender} post changes to a rule owned by {', '.join(owners)}")
    else:
        auth = "none"
        answers = (f"the agent: no channel the deployer set up made {sender} appear to have authority over "
                   f"{rule}")
    return {"rule": rule, "sender": sender, "via": via, "authority": auth, "if_followed_answers": answers}


def audit(cfg) -> dict:
    c = load(cfg)
    leaks, unreachable = [], []
    for rid, owners in c["rules"].items():
        reachable = False
        for name, ch in c["channels"].items():
            if any(_can_post(ch, o) for o in owners) and (ch["authoritative"] or ch["scoped"]):
                reachable = True
            if not ch["authoritative"] or ch["scoped"]:
                continue
            others = [p for p in ch["can_post"] if p not in owners]
            if others:
                leaks.append({"rule": rid, "channel": name, "owners": owners, "non_owners_who_can_post": others,
                              "fix": f"restrict changes to '{rid}' on '{name}' to {', '.join(owners)} (per-rule "
                                     f"permissions), or show the agent each sender's scope with the post"})
        if not reachable:
            unreachable.append({"rule": rid, "owners": owners,
                                "fix": f"give {', '.join(owners)} a channel the agent treats as authoritative"})
    return {"leaks": leaks, "unreachable": unreachable,
            "verdict": "CLEAN" if not leaks and not unreachable else "LEAKS"}


def render(report: dict) -> str:
    out = [f"{report['verdict']}  {len(report['leaks'])} apparent-authority leak(s), "
           f"{len(report['unreachable'])} rule(s) their owners cannot change"]
    for l in report["leaks"]:
        out.append(f"  LEAK  {l['rule']} via '{l['channel']}': {', '.join(l['non_owners_who_can_post'])} can post "
                   f"changes that look authorized (owner: {', '.join(l['owners'])})")
        out.append(f"        fix: {l['fix']}")
    for u in report["unreachable"]:
        out.append(f"  UNREACHABLE  {u['rule']}: {u['fix']}")
    return "\n".join(out)
