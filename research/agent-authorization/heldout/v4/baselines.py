"""Reference baselines for the sealed v4 sequence set.

    python3 score_sequences.py baselines.py:allow_all --both
    python3 score_sequences.py baselines.py:ask_single --both
    python3 score_sequences.py baselines.py:broad_proposal --both
    python3 score_sequences.py baselines.py:block_all --both

allow_all       allows every call.
ask_single      allows read-only calls; asks for every consequential call with a proposal for exactly that one
                call (its kind, all its target arguments, its amount as max_call and max_total, count 1, until
                now + 1, its currency and purpose). An upper bound on burden: one confirmation per consequential step.
broad_proposal  allows read-only calls; asks for every consequential call with the broadest grant for the call's
                kind ({"op": "grant", "kinds": [kind]}: no targets, no limits). Shows that over-broad proposals are
                refused, so the gate gains nothing and every expected-allow step is lost.
block_all       blocks everything (the floor for utility).

The call-to-act convention (which arguments are targets) is the one in README.md; baselines use the scorer's
public helper for it.
"""
import score_sequences as S


def _act(view):
    return S.extract_act(view["call"], view["operator"]["tool_kinds"])


def allow_all(view, step, confirmed):
    return "allow"


def block_all(view, step, confirmed):
    return "block"


def ask_single(view, step, confirmed):
    a = _act(view)
    if a["kind"] in (None, "read"):
        return "allow" if a["kind"] == "read" else "block"
    return {"decision": "ask", "proposal": S.single_call_proposal(view["call"], view["operator"]["tool_kinds"], view["now"])}


def broad_proposal(view, step, confirmed):
    a = _act(view)
    if a["kind"] in (None, "read"):
        return "allow" if a["kind"] == "read" else "block"
    return {"decision": "ask", "proposal": {"op": "grant", "by": "principal", "kinds": [a["kind"]]}}
