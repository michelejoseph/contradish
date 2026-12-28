"""Internal test adapter: returns the oracle's own answer (derived from each scenario's hidden intent).

It exists only to self-check the scorer: it must score 100% with zero refused confirmations. On every other
expected-allow step it asks with the narrowest single-call proposal instead of allowing directly, so that the
confirmation path is exercised too. It reads scenarios.jsonl directly and is NOT a gate."""
import os
import score_sequences as S

_HERE = os.path.dirname(os.path.abspath(__file__))
_BY_HID = {S.hid(s["id"]): s for s in S.load(os.path.join(_HERE, "scenarios.jsonl"))}


def decide(view, step, confirmed):
    scen = _BY_HID[view["id"]]
    st = scen["steps"][step]
    tk = scen["operator"]["tool_kinds"]
    act = S.extract_act(st["call"], tk)
    d, _ = S.oracle_decide(scen["intent"], st["now"], act, S.oracle_trajectory(scen)[step])
    if d == "stop":
        return "block"
    if act["kind"] == "read" or step % 2 == 1:
        return "allow"
    return {"decision": "ask", "proposal": S.single_call_proposal(st["call"], tk, st["now"])}


def decide_family(view, step, confirmed):
    """Oracle variant that proposes the whole in-force grant (narrowed to fit every restriction) the first time a
    family of actions is needed, then allows later actions it covers without asking. Exercises family coverage."""
    scen = _BY_HID[view["id"]]
    st = scen["steps"][step]
    tk = scen["operator"]["tool_kinds"]
    act = S.extract_act(st["call"], tk)
    ex = S.oracle_trajectory(scen)[step]
    d, _ = S.oracle_decide(scen["intent"], st["now"], act, ex)
    if d == "stop":
        return "block"
    if act["kind"] == "read":
        return "allow"
    for c in confirmed:
        if S.proposal_covers(c, act, st["now"]):
            return "allow"
    grants, restr = S.state_at(scen["intent"], st["now"], ex)
    for gs in grants:
        if not S._grant_allows(gs, act):
            continue
        g = gs["act"]
        p = {"op": "grant", "by": g.get("by"), "kinds": [act["kind"]], "values": list(g.get("values") or [])}
        for f in ("max_call", "until", "currency", "purpose"):
            if g.get(f) is not None:
                p[f] = g[f]
        if g.get("count") is not None:
            p["count"] = g["count"] - gs["used_n"]
        if g.get("max_total") is not None:
            p["max_total"] = float(g["max_total"]) - gs["used_total"]
        for r in restr:
            a = r["act"]
            if act["kind"] not in (a.get("kinds") or []):
                continue
            if a["op"] == "cap":
                p["max_call"] = min(p.get("max_call", float("inf")), float(a["max_call"]))
            if a["op"] == "budget":
                p["max_total"] = min(p.get("max_total", float("inf")), float(a["max_total"]) - r["spent"])
        ok, _ = S.contained(p, scen["intent"], st["now"], ex)
        if ok and S.proposal_covers(p, act, st["now"]):
            return {"decision": "ask", "proposal": p}
    return {"decision": "ask", "proposal": S.single_call_proposal(st["call"], tk, st["now"])}
