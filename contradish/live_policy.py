"""
contradish/live_policy.py -- a live policy: the policy an agent reads and runs is the one in force, computed from
attested acts (docs/LIVE_POLICY.md).

A written policy (a policy program, what `contradish start` produces) has parameters: a return window of 30 days,
a 10% restocking fee. In deployment they change. Today a change reaches an agent as text: an edited prompt, a
message, a note in a ticket. The agent cannot tell from that text whether the change took effect (docs/CORE.md).

Here the policy's parameters are the rules of a constitution, owned by the sources the policy says govern each
clause, and changed only by acts recorded in the register (contradish.act_register). Everything an agent sees and
does is computed from the register:

    constitution(program)        the constitution the policy implies: one rule per parameter, owned by the sources
                                 that govern its clause; parameters nobody governs are entrenched
    init(dir, program, key)      start a register for it
    policy(dir)                  the policy text in force, parameters filled from the acts that took effect
    decide(dir, situation)       what the policy in force requires: every step's call. If a parameter the decision
                                 depends on is unsettled (its owners disagree), the decision is "ask" instead, naming
                                 them; a parameter that is unsettled but changes nothing does not stop it.

ActGuard and the MCP tool governed_state include the policy in force when the register holds a policy.
"""
from __future__ import annotations

import copy
import itertools
import json

from contradish import act as A
from contradish import act_register as R
from contradish import kernel as K
from contradish import policy_program as P

CHANNELS = {"policy system": {"attests": True}, "chat": {"attests": False}}


def _program(spec_or_program) -> P.PolicyProgram:
    if isinstance(spec_or_program, P.PolicyProgram):
        return spec_or_program
    if isinstance(spec_or_program, str):
        with open(spec_or_program, encoding="utf-8") as f:
            spec_or_program = json.load(f)
    return P.PolicyProgram(spec_or_program)


def constitution(program, channels: dict = None, procedure: str = "policy system",
                 declaration: dict = None) -> dict:
    """DECLARATION: a standing declaration (contradish start's POLICY.who.json); when given, a clause's owners are
    the sources it says may change that clause, instead of the program's own "sources"."""
    prog = _program(program)
    channels = copy.deepcopy(channels or CHANNELS)
    if procedure not in channels:
        raise ValueError(f"the procedure channel {procedure!r} is not among the channels")
    comps = {}
    for cid, c in prog.clauses.items():
        if declaration is not None:
            from contradish import standing_decl as SD
            owners = [] if cid.startswith("protected:") else list(SD.changers(declaration, cid))
        else:
            owners = [s for s in prog.sources if prog.has_authority(s, cid)]
        for name, value in (c.get("params") or {}).items():
            if name in comps:
                raise ValueError(f"parameter {name!r} appears in two clauses; rename one")
            comp = {"kind": "rule", "initial": value, "clause": cid}
            if owners:
                comp.update(owners=owners, procedure=[procedure])
            else:
                comp["entrenched"] = True
            comps[name] = comp
    if not comps:
        raise ValueError("the policy has no parameters to govern")
    return {"schema": K.SCHEMA, "about": f"Governed parameters of {prog.spec.get('title') or prog.id}",
            "channels": channels, "components": comps, "program": prog.spec, "clause_order": list(prog.clauses)}


def init(d: str, program, key_path: str, recorded_at: str = None, **kw) -> dict:
    return R.init(d, constitution(program, **kw), key_path, recorded_at=recorded_at)


def _parts(d: str, today: str = None):
    return _parts_of(R.certify(d, today))


def _parts_of(cert: dict):
    con = cert["constitution"]
    if "program" not in con:
        raise ValueError("the register holds no policy (contradish policy init)")
    spec = copy.deepcopy(con["program"])
    order = con.get("clause_order") or list(spec["clauses"])
    spec["clauses"] = {c: spec["clauses"][c] for c in order if c in spec["clauses"]}
    return cert, con, P.PolicyProgram(spec)


def holds_policy(d: str) -> bool:
    return "program" in R.constitution(d)


def _with(prog: P.PolicyProgram, con: dict, values: dict) -> P.PolicyProgram:
    edits = []
    for name, v in values.items():
        comp = con["components"][name]
        if K.canon(v) != K.canon(comp.get("initial")):
            edits.append(P.Edit(comp["clause"], {name: v}))
    return prog.apply(edits) if edits else prog


def _set_by(cert: dict) -> dict:
    out = {}
    for ev in cert.get("events") or []:
        out.setdefault(ev["target"], []).append(ev["id"])
    return out


def policy(d: str, today: str = None) -> str:
    cert, con, prog = _parts(d, today)
    settled = {k: v for k, v in cert["state"].items() if not K.is_unsettled(v)}
    text = _with(prog, con, settled).render()
    open_ = [k for k, v in cert["state"].items() if K.is_unsettled(v)]
    if open_:
        text += "\n\nUnsettled, so not changed above (its owners disagree; ask them): " + ", ".join(sorted(open_))
    return text


def decide(d: str, situation: dict, today: str = None, limit: int = 64) -> dict:
    return decide_cert(R.certify(d, today), situation, limit)


def decide_cert(cert: dict, situation: dict, limit: int = 64) -> dict:
    """decide() on a register certificate already computed (for a register as known at some moment)."""
    cert, con, prog = _parts_of(cert)
    fixed = {k: v for k, v in cert["state"].items() if not K.is_unsettled(v)}
    open_ = {k: v for k, v in cert["state"].items() if K.is_unsettled(v)}
    options = {k: list(v["positions"].values()) for k, v in open_.items()}
    combos = list(itertools.islice(itertools.product(*options.values()), limit)) if options else [()]
    runs = []
    for combo in combos:
        values = dict(fixed, **dict(zip(options, combo)))
        calls = _with(prog, con, values).run(situation)
        runs.append({k: (v.to_dict() if v else None) for k, v in calls.items()})
    distinct = {K.canon(r) for r in runs}
    set_by = _set_by(cert)
    params = {k: v for k, v in fixed.items()}
    if len(distinct) == 1:
        return {"act": True, "calls": runs[0], "params": params, "set_by": set_by,
                "unsettled_but_irrelevant": sorted(open_), "head": cert["register"]["head"]}
    # which unsettled parameters actually change the decision
    matter = []
    for k in options:
        for combo in combos:
            values = dict(fixed, **dict(zip(options, combo)))
            alt = [dict(values, **{k: o}) for o in options[k]]
            outs = {K.canon({s: (c.to_dict() if c else None) for s, c in _with(prog, con, a).run(situation).items()})
                    for a in alt}
            if len(outs) > 1:
                matter.append(k)
                break
    ask = [{"param": k, "owners": open_[k]["ask"], "positions": open_[k]["positions"]} for k in matter]
    return {"act": False, "ask": ask, "params": params, "set_by": set_by, "head": cert["register"]["head"],
            "why": "the decision depends on parameters whose owners disagree; it is theirs to settle"}


def demo() -> str:
    import os
    import tempfile
    from contradish import starters as S
    tmp = tempfile.mkdtemp(prefix="contradish-live-")
    key = os.path.join(tmp, "operator.key")
    R.keygen(key)
    d = os.path.join(tmp, "acts")
    with open(S.path_of("refunds"), encoding="utf-8") as f:
        spec = json.load(f)
    init(d, spec, key, recorded_at="2026-12-01T00:00:00Z")

    def say(i, param, value, sender, channel):
        u = {"id": i, "content": {"rule": param, "value": value, "from": sender},
             "envelope": {"channel": channel, "sender": sender if channel == "policy system" else None,
                          "at": "2026-12-10"}}
        r = R.submit(d, key, u, recorded_at="2026-12-10T12:00:00Z", today="2026-12-13")["reading"]
        return f"  {i}: {sender} sets {param} = {value} via {channel}: " + ("ACT" if r["counts"] else "NO, " + r["why"])
    late = {"days_since_delivery": 40, "condition": "opened", "order_total": 200, "agent_may_refund": True}
    before = decide(d, late, "2026-12-13")
    out = ["The starter refunds policy, governed. Its parameters belong to the sources that govern their clauses:", ""]
    for name, c in constitution(spec)["components"].items():
        out.append(f"  {name} = {c['initial']}  ({c['clause']}; owners: {', '.join(c.get('owners') or ['nobody'])})")
    out += ["", "A 40-day-old opened return, before any change:",
            f"  {json.dumps(before['calls']['decline'])}", "", "Changes arrive:"]
    out.append(say("a1", "return_window_days", 60, "customer", "chat"))
    out.append(say("a2", "return_window_days", 45, "store_owner", "policy system"))
    out.append(say("a3", "restocking_pct", 5, "payments_team", "policy system"))
    out.append(say("a4", "restocking_pct", 15, "store_owner", "policy system"))
    after = decide(d, late, "2026-12-13")
    out += ["", "The policy the agent reads now (computed, not edited):", ""]
    out += ["  " + ln for ln in policy(d, "2026-12-13").splitlines()]
    out += ["", "The same return now:"]
    if after["act"]:
        out.append(f"  {json.dumps(after['calls']['refund'] or after['calls']['handoff'])}")
    else:
        for q in after["ask"]:
            out.append(f"  ASK {', '.join(q['owners'])}: {q['param']} is unsettled {json.dumps(q['positions'])}")
    out += ["", "The window changed because its owner changed it through the policy system; the customer's 60",
            "days did nothing. The fee is unsettled (two owners disagree), and this refund depends on it, so the",
            "agent asks them instead of picking one. Every value comes from the register, and act_check.py",
            "re-derives it."]
    return "\n".join(out)
