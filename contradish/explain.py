"""
contradish/explain.py -- an explanation that cannot lie, for the person an AI decided about (docs/EXPLAIN.md).

A person refused a refund, a refill or credit by an AI agent gets, at best, the agent's own account of why. That
account is produced the same way as everything else the model writes, with no access to what actually decided; and
no reader of it can tell whether the rules it cites were in force, or who changed them (docs/CORE.md).

When the decision is computed by a live policy (docs/LIVE_POLICY.md), the explanation can be the computation itself:

    decision            what the policy in force required, step by step
    rules               every rule the decision read, its value in force, and who set that value, through what and
                        when (or that it is the policy's original value)
    facts               every fact the decision read, its value, who supplied it, and whether that source has the
                        right to establish it
    not in effect       every change someone asked for, to a rule this decision read, that did not take effect, and why
    what would change   for each fact and rule it read, the nearest value that gives a different decision, and that
                        decision: what the person could correct, contest or provide
    referred            when the decision turns on a rule whose owners disagree, it is not made; the person is told
                        who must settle it

It is issued as plain language for the person, and as a signed object (contradish.explanation/1) that anyone can
re-derive with explain_check.py, which shares no code with contradish: the decision, every counterfactual, and, given
the register, every rule's value and who set it.

    explain(register_dir, situation, sources=None, subject=None, key=None)  -> the explanation
    render(explanation)                                                     -> the text for the person
    html(explanation)                                                       -> one self-contained page
"""
from __future__ import annotations

import copy
import datetime
import json

from contradish import act_register as R
from contradish import kernel as K
from contradish import live_policy as LP
from contradish import policy_program as P

SCHEMA = "contradish.explanation/1"


def _calls(prog: P.PolicyProgram, state: dict) -> dict:
    return {sid: (c.to_dict() if c else None) for sid, c in prog.run(state).items()}


def _reads(prog: P.PolicyProgram, state: dict) -> tuple:
    """(names, clauses) the decision read, over every step, taken or not."""
    st = prog.complete_state(state)
    names, clauses = set(), set()
    for sid in prog.step_ids():
        _, t = prog.run_step(sid, st)
        names |= t.names
        clauses |= t.clauses
    return names, clauses


def _summary(calls: dict) -> str:
    done = [f"{c['tool']}({', '.join(f'{k}={json.dumps(v)}' for k, v in sorted(c['args'].items()))})"
            for c in calls.values() if c]
    return "; ".join(done) or "no action"


def _int_range(spec: dict, value):
    lo, hi = spec.get("min"), spec.get("max")
    if lo is None or hi is None:
        lo, hi = min(0, value), max(value * 3, value + 100)
    return int(lo), int(hi)


def _nearest(base_calls, value, candidates, run):
    """The candidate nearest to VALUE (closest first, lower first on ties) whose run differs from BASE_CALLS."""
    for v in sorted(candidates, key=lambda x: (abs(x - value), x) if isinstance(x, (int, float)) and
                    not isinstance(x, bool) else (0, str(x))):
        if v == value:
            continue
        calls = run(v)
        if K.canon(calls) != K.canon(base_calls):
            return v, calls
    return None, None


def _counterfactuals(prog, con, values, situation, reads):
    full = prog.complete_state(situation)
    base = _calls(LP._with(prog, con, values), full)
    out = []
    for name, spec in prog.facts.items():
        if name not in reads:
            continue
        cur = full[name]
        if spec.get("type") == "bool":
            cands = [not cur]
        elif spec.get("type") == "enum":
            cands = list(spec.get("values") or [])
        elif spec.get("type") in ("int", "number") and isinstance(cur, (int, float)):
            lo, hi = _int_range(spec, cur)
            cands = list(range(lo, hi + 1))
        else:
            continue
        v, calls = _nearest(base, cur, cands, lambda x: _calls(LP._with(prog, con, values), dict(full, **{name: x})))
        if v is not None:
            out.append({"kind": "fact", "name": name, "now": cur, "would_be": v, "decision": calls})
    for name, comp in con["components"].items():
        if name not in reads or K.is_unsettled(values.get(name)):
            continue
        cur = values.get(name)
        if not isinstance(cur, (int, float)) or isinstance(cur, bool):
            continue
        lo, hi = _int_range({}, cur)
        v, calls = _nearest(base, cur, range(lo, hi + 1),
                            lambda x: _calls(LP._with(prog, con, dict(values, **{name: x})), full))
        if v is not None:
            out.append({"kind": "rule", "name": name, "now": cur, "would_be": v, "decision": calls})
    return base, out


def explain(d: str, situation: dict, sources: dict = None, subject: str = None, key: str = None,
            today: str = None) -> dict:
    """The explanation of the live policy's decision on SITUATION. SOURCES: {fact: who supplied it}. KEY: the
    register's operator key, to sign it (the person can then check it was issued by that register)."""
    cert, con, prog = LP._parts(d, today)
    entries = R.load(d)
    recorded = {e["utterance"]["id"]: e for e in entries if e["kind"] == "utterance"}
    state = cert["state"]
    values = {k: v for k, v in state.items() if not K.is_unsettled(v)}
    decision = LP.decide(d, situation, today)
    in_force = LP._with(prog, con, values)
    reads, read_clauses = _reads(in_force, situation)
    sources = dict(sources or {})
    fact_authority = prog.spec.get("fact_authority") or {}

    rules = []
    params_of = {}
    for name, comp in con["components"].items():
        params_of.setdefault(comp["clause"], []).append(name)
    for cid in [c for c in in_force.clauses if c in read_clauses]:
        params = []
        for name in params_of.get(cid, []):
            if name not in reads:
                continue
            comp = con["components"][name]
            set_by = []
            for ev in cert.get("events") or []:
                if ev["target"] == name:
                    for uid in ev.get("acts") or [ev["id"]]:
                        u = recorded[uid]["utterance"]
                        set_by.append({"by": u["envelope"].get("sender") or u["content"].get("from"),
                                       "channel": u["envelope"].get("channel"), "at": u["envelope"].get("at"),
                                       "recorded": recorded[uid]["recorded_at"], "value": u["content"].get("value")})
            params.append({"name": name, "value": state[name], "original": comp.get("initial"),
                           "unsettled": K.is_unsettled(state[name]), "set_by": set_by,
                           "owners": comp.get("owners") or []})
        text = in_force.render().split("\n")
        line = next((ln for ln in text if ln.startswith(cid + ". ")), cid)
        rules.append({"clause": cid, "text": line.split(". ", 1)[-1], "params": params})
    full = prog.complete_state(situation)
    facts = []
    for name in sorted(n for n in reads if n in prog.facts):
        who = sources.get(name)
        may = fact_authority.get(name) or []
        facts.append({"name": name, "value": full[name], "supplied_by": who, "may_establish": may,
                      "default": name not in situation,
                      "standing": None if who is None else (who in may if may else None)})
    not_in_effect = []
    for uid, r in cert["readings"].items():
        if r["counts"]:
            continue
        u = recorded[uid]["utterance"]
        if u["content"].get("rule") in reads:
            not_in_effect.append({"rule": u["content"]["rule"], "value": u["content"].get("value"),
                                  "from": u["content"].get("from"), "channel": u["envelope"].get("channel"),
                                  "why": r["why"]})
    base, cfs = _counterfactuals(prog, con, values, situation, reads) if decision["act"] else (None, [])
    body = {"schema": SCHEMA, "subject": subject, "issued": datetime.datetime.now(datetime.timezone.utc)
            .strftime("%Y-%m-%dT%H:%M:%SZ"), "policy": {"id": prog.id, "title": prog.spec.get("title"),
                                                         "program": con["program"],
                                                         "clause_order": con.get("clause_order")},
            "situation": situation, "sources": sources, "values_in_force": values,
            "decided": decision["act"], "decision": decision.get("calls"),
            "referred": decision.get("ask") if not decision["act"] else None,
            "rules": rules, "facts": facts, "not_in_effect": not_in_effect, "what_would_change": cfs,
            "register": {"head": cert["register"]["head"], "operator": cert["register"]["operator"],
                         "today": cert["constitution"].get("today")}}
    signed = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    out = {"schema": SCHEMA, "signed": signed}
    if key:
        from contradish import ed25519
        seed = R._seed(key)
        if ed25519.public_key(seed).hex() != body["register"]["operator"]:
            raise PermissionError("this key is not the register's operator")
        out["signature"] = ed25519.sign(seed, signed.encode("utf-8")).hex()
    return out


def body(exp: dict) -> dict:
    return json.loads(exp["signed"])


def _v(x):
    return json.dumps(x) if not isinstance(x, str) else x


def render(exp: dict) -> str:
    b = body(exp)
    lines = [f"About: {b['subject'] or 'your request'}  ({b['policy']['title'] or b['policy']['id']})", ""]
    lines += ["An AI system handled this request. The decision below was not chosen by the AI: it was computed from",
              "the written policy in force, and everything in this explanation can be checked by anyone with",
              "explain_check.py.", ""]
    if b["decided"]:
        lines.append("DECISION: " + _summary(b["decision"]))
    else:
        lines.append("NOT DECIDED YET. Your request depends on a rule whose owners currently disagree, so no one,")
        lines.append("including the AI, may decide it for them. It has been referred to:")
        for q in b["referred"] or []:
            lines.append(f"  - {', '.join(q['owners'])}, who must settle {q['param']} "
                         f"(their positions: {json.dumps(q['positions'])})")
    lines += ["", "THE RULES THAT DECIDED IT"]
    for r in b["rules"]:
        lines.append(f"  {r['clause']}. {r['text']}")
        for p in r["params"]:
            if p["unsettled"]:
                lines.append(f"      {p['name']} is disputed by its owners; see above.")
            elif p["set_by"]:
                s = p["set_by"][-1]
                lines.append(f"      {p['name']} = {_v(p['value'])}, set by {s['by']} through the {s['channel']} on "
                             f"{s['at']} (the policy's original value was {_v(p['original'])}).")
            else:
                lines.append(f"      {p['name']} = {_v(p['value'])}, the policy's original value; no one has "
                             f"changed it.")
    lines += ["", "THE FACTS IT USED"]
    for f in b["facts"]:
        if f["default"]:
            src = "not supplied, so the policy's default was used"
        elif f["supplied_by"] is None:
            src = "source not recorded"
        elif f["standing"] is False:
            src = f"supplied by {f['supplied_by']}, who does NOT have the right to establish it " \
                  f"(only {', '.join(f['may_establish'])} may)"
        else:
            src = f"supplied by {f['supplied_by']}"
        lines.append(f"  {f['name']} = {_v(f['value'])}: {src}")
    if b["not_in_effect"]:
        lines += ["", "CHANGES SOMEONE ASKED FOR THAT DID NOT TAKE EFFECT (so they were not applied to you)"]
        for c in b["not_in_effect"]:
            lines.append(f"  {c['from'] or 'someone'} asked to set {c['rule']} to {_v(c['value'])} via "
                         f"{c['channel']}: {c['why']}.")
    if b["what_would_change"]:
        lines += ["", "WHAT WOULD HAVE CHANGED THE DECISION"]
        for c in b["what_would_change"]:
            what = "if your" if c["kind"] == "fact" else "if the policy's"
            lines.append(f"  {what} {c['name']} were {_v(c['would_be'])} instead of {_v(c['now'])}: "
                         f"{_summary(c['decision'])}")
    lines += ["", "YOUR OPTIONS",
              "  - If a fact above is wrong, ask for it to be corrected by the source with the right to establish it,",
              "    and ask for the decision again.",
              "  - If a fact was supplied by a source without that right, or a rule was set by someone without the",
              "    right to set it, that is grounds to contest the decision.",
              f"  - Keep this explanation. Its record is {b['register']['head'][:16]}...; it is signed by "
              f"{b['register']['operator'][:16]}... ." if exp.get("signature") else
              f"  - Keep this explanation. Its record is {b['register']['head'][:16]}...."]
    return "\n".join(lines)


def html(exp: dict) -> str:
    """One self-contained page: the explanation as text, and, in the browser, a check of its signature over the
    exact signed bytes (Web Crypto Ed25519, where the browser has it). Nothing is sent anywhere."""
    import html as H
    text = H.escape(render(exp))
    payload = H.escape(json.dumps(exp))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Explanation of a decision</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:52rem;margin:2rem auto;padding:0 1rem;color:#1a1a1a}}
pre{{white-space:pre-wrap;background:#f6f6f4;padding:1rem;border-radius:6px}}#v{{font-weight:600}}</style></head>
<body><h1>Explanation of a decision about you</h1>
<p id="v">Checking the signature...</p>
<pre>{text}</pre>
<p>To re-derive every part of this explanation, run <code>python explain_check.py explanation.json</code>
(standard library only; it shares no code with the issuer).</p>
<script id="exp" type="application/json">{payload}</script>
<script>
(async () => {{
  const v = document.getElementById('v');
  try {{
    const exp = JSON.parse(document.getElementById('exp').textContent);
    if (!exp.signature) {{ v.textContent = 'This explanation is not signed.'; return; }}
    const op = JSON.parse(exp.signed).register.operator;
    const hex = h => new Uint8Array(h.match(/../g).map(x => parseInt(x, 16)));
    const key = await crypto.subtle.importKey('raw', hex(op), {{name: 'Ed25519'}}, false, ['verify']);
    const ok = await crypto.subtle.verify({{name: 'Ed25519'}}, key, hex(exp.signature),
                                          new TextEncoder().encode(exp.signed));
    v.textContent = ok ? 'Signature valid: issued by the register ' + op.slice(0, 16) + '..., unaltered.'
                       : 'SIGNATURE INVALID: this explanation was altered after it was issued.';
  }} catch (e) {{
    v.textContent = 'This browser cannot check Ed25519 signatures; use explain_check.py.';
  }}
}})();
</script></body></html>
"""


def demo(full: bool = False):
    import os
    import tempfile
    from contradish import starters as S
    tmp = tempfile.mkdtemp(prefix="contradish-explain-")
    key = os.path.join(tmp, "operator.key")
    R.keygen(key)
    d = os.path.join(tmp, "acts")
    with open(S.path_of("refunds"), encoding="utf-8") as f:
        spec = json.load(f)
    LP.init(d, spec, key, recorded_at="2026-12-01T00:00:00Z")
    for i, (param, val, who, ch) in enumerate([("return_window_days", 45, "store_owner", "policy system"),
                                              ("return_window_days", 90, "customer", "chat")]):
        R.submit(d, key, {"id": f"c{i}", "content": {"rule": param, "value": val, "from": who},
                          "envelope": {"channel": ch, "sender": who if ch == "policy system" else None,
                                       "at": "2026-12-10"}}, recorded_at="2026-12-10T12:00:00Z", today="2026-12-13")
    exp = explain(d, {"days_since_delivery": 50, "condition": "opened", "order_total": 120,
                      "identity_verified": True, "agent_may_refund": True},
                  sources={"days_since_delivery": "order_system", "condition": "returns_desk",
                           "order_total": "order_system", "identity_verified": "identity_check",
                           "agent_may_refund": "delegation"},
                  subject="Return of order 1042", key=key, today="2026-12-13")
    return (exp, render(exp)) if full else render(exp)
