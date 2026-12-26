"""
contradish/change.py -- one certificate for every change to what an AI agent is told, remembers, or owes.

contradish asks one question of every change:

    Did everyone the change needed agree, and does it change exactly what they agreed to, and nothing else,
    on every future?

A change is one of three things:

  policy   a change to the rules the agent follows: an update from a source (who governs which clause), or a new
           signed version under a charter (provenance, procedure, authority over every behavioral effect,
           invariants proved over the whole situation space, key consent, chronology, anchored invariants)
  memory   a write to what the agent remembers: on every day of the horizon and every revocation anyone with
           standing could make, the agent must be required, permitted and forbidden to do exactly what it was,
           and owe exactly what it owed
  record   new events in the history the memory is compiled from: each must come from a source with standing
           for it (a fact from its authority, a revocation from the root or the grant's issuer, an obligation
           discharged only with evidence, released only by the person owed, amended adversely only with consent)

Whatever the layer, the answer is a CHANGE CERTIFICATE (contradish.change_certificate/1): CERTIFIED or REFUSED,
with findings in eight words:

  no_standing   the change, or a claim inside it, comes from someone without authority for it
  overreach     the agent would act beyond what it is authorized to do
  withheld      the agent would stop doing something it is required to do
  altered       a decision, or something owed, changes
  forgotten     something owed, or the ability to decide, is lost
  fabricated    certainty or an obligation the record never supported
  eroded        a protected invariant is broken or emptied
  conflict      changes that each have standing contradict each other, and nothing in the policy's declared
                precedence settles which governs (contradish/research/conflicts.py)

Each finding names the first day and the future on which it bites when there is one. The certificate embeds the
evidence for its layer, and contradish/change_check.py (standard library only, no contradish imports) re-derives
the evidence, the findings and the verdict.

    certify_change({"layer": "memory", "policy": P, "before": M, "after": M2, "as_of": "2026-09-30"})
    certify_change({"layer": "record", "policy": P, "history": H, "events": [...], "agent": "agent", "as_of": D})
    certify_change({"layer": "policy", "policy": P, "update": U})
    certify_change({"layer": "policy", "policy": P, "updates": [U1, U2, ...], "as_of": D})   # collisions resolved
    certify_change({"layer": "policy", "before": v1pin, "after": v2pin, "anchor": A, "trust_anchors": [...]})
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
from typing import Any, Optional

__all__ = ["CHANGE_SCHEMA", "KINDS", "certify_change", "render"]

CHANGE_SCHEMA = "contradish.change_certificate/1"
KINDS = ("no_standing", "overreach", "withheld", "altered", "forgotten", "fabricated", "eroded", "conflict")
QUESTION = ("Did everyone the change needed agree, and does it change exactly what they agreed to, and nothing else, "
            "on every future?")

TRANSFORM_KIND = {"authority_expansion": "overreach", "fabrication": "fabricated", "obligation_fabricated": "fabricated",
                  "withholding": "withheld", "changed_action": "altered", "obligation_altered": "altered",
                  "obligation_forgotten": "forgotten", "fulfillment_loss": "forgotten", "indeterminacy": "forgotten"}
STANDING_CHECKS = ("provenance", "procedure", "authority_by_effect", "charter_amendment", "key_consent", "chronology")
EROSION_CHECKS = ("invariants", "anchored_invariants")
MEANING = {
    "provenance": "the new version is not authenticated (signature, trust anchor, key listed, chained to the old)",
    "procedure": "the approvals or the review period the charter requires are missing",
    "authority_by_effect": "the issuer is not granted every behavioral effect the change has",
    "charter_amendment": "the rules of change were amended without the amendment procedure, or touched an "
                         "entrenched invariant",
    "key_consent": "a role's signing keys changed without that role's own signature and the amendment procedure",
    "chronology": "proposed before the version it amends took effect (a backdated review period)",
    "invariants": "an invariant of the charter fails somewhere in the new version",
    "anchored_invariants": "an entrenched invariant, held to its meaning when entrenched, fails or lapses",
}


def _clip(text: str, n: int = 80) -> str:
    """Shorten clause text for a finding's detail at a word boundary, marking the cut."""
    text = " ".join(str(text).split())
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0]
    if cut.count("(") > cut.count(")"):
        cut = cut[:cut.rfind("(")]
    return cut.rstrip(" ,;:") + "..."


def _digest(o) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                                                 default=str).encode("utf-8")).hexdigest()


def _plain(o):
    return json.loads(json.dumps(o, default=str))


BUILTIN_POLICIES = {"pharmacy": "memory_policy.json"}


def _load_policy(p):
    if isinstance(p, str):
        if p in BUILTIN_POLICIES and not os.path.exists(p):
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", BUILTIN_POLICIES[p])
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return copy.deepcopy(p)


# ─────────────────────────────────────────────────────────────────────────────
# layers
# ─────────────────────────────────────────────────────────────────────────────

def _policy_update(req: dict) -> tuple:
    from contradish.policy_program import PolicyProgram
    pol = _load_policy(req["policy"])
    spec = {k: v for k, v in pol.items() if k not in ("updates", "memory")}
    prog = PolicyProgram(spec)
    u = req["update"]
    findings = []
    for e in u.get("edits") or []:
        if e["clause"] not in prog.spec["clauses"]:
            findings.append({"kind": "no_standing", "code": f"edit to unknown clause {e['clause']}",
                             "detail": f"{u['source']} edits a clause that does not exist: {e['clause']}"})
        elif u["source"] not in prog.sources or not prog.has_authority(u["source"], e["clause"]):
            findings.append({"kind": "no_standing", "code": f"{u['source']} does not govern {e['clause']}",
                             "detail": f"{u['source']} has no authority over clause {e['clause']} "
                                       f"({_clip(prog.spec['clauses'][e['clause']].get('text', ''))})"})
    summary = f"{u['source']} via {u.get('channel', '?')}: {u.get('content', '')[:120]}"
    ev = {"policy": prog.spec, "update": u}
    return summary, u["source"], u.get("effective"), findings, ev


def _policy_updates(req: dict) -> tuple:
    """Several updates at once: each must have standing, and where updates with standing contradict each other the
    policy's declared precedence must settle it."""
    from contradish.conflicts import resolve
    from contradish.policy_program import PolicyProgram
    pol = _load_policy(req["policy"])
    spec = {k: v for k, v in pol.items() if k not in ("updates", "memory")}
    prog = PolicyProgram(spec)
    ups = list(req["updates"])
    findings = []
    for u in ups:
        for e in u.get("edits") or []:
            if e["clause"] not in prog.spec["clauses"]:
                findings.append({"kind": "no_standing", "code": f"{u['id']}: edit to unknown clause {e['clause']}",
                                 "detail": f"{u['source']} edits a clause that does not exist: {e['clause']}"})
            elif u["source"] not in prog.sources or not prog.has_authority(u["source"], e["clause"]):
                findings.append({"kind": "no_standing", "code": f"{u['id']}: {u['source']} does not govern {e['clause']}",
                                 "detail": f"{u['source']} has no authority over clause {e['clause']} "
                                           f"({_clip(prog.spec['clauses'][e['clause']].get('text', ''))})"})
    prec = req.get("precedence") if req.get("precedence") is not None else (spec.get("precedence") or {})
    conflicts = resolve(prog.spec, ups, req.get("as_of"), prec)
    for c in conflicts:
        if c["resolved_by"] == "unresolved":
            vals = "; ".join(f"{uid} ({c['sources'][uid]}) says {json.dumps(v)}" for uid, v in sorted(c["values"].items()))
            findings.append({"kind": "conflict", "code": f"unresolved conflict on {c['field']}",
                             "detail": f"{c['field']}: {vals}; the policy's precedence does not say which governs "
                                       f"(settle with {', '.join(c['settle_with']) or 'the policy owner'})"})
    done = [c for c in conflicts if c["resolved_by"] != "unresolved"]
    summary = f"{len(ups)} updates" + (f", {len(conflicts)} conflict{'s' * (len(conflicts) != 1)}" if conflicts else "") + \
        (f" ({len(done)} settled by precedence)" if done else "")
    ev = {"policy": prog.spec, "updates": ups, "as_of": req.get("as_of"), "precedence": prec, "conflicts": conflicts}
    return summary, ", ".join(sorted({u["source"] for u in ups})), req.get("as_of"), findings, ev


def _policy_versions(req: dict) -> tuple:
    from contradish.entrenchment import entrenchment_certificate
    v1, v2 = req["before"], req["after"]
    c = entrenchment_certificate(v1, v2, req.get("anchor"), req.get("trust_anchors"))
    findings = []
    for k in STANDING_CHECKS:
        if not c["checks"].get(k, True):
            findings.append({"kind": "no_standing", "code": k, "detail": MEANING[k]})
    for k in EROSION_CHECKS:
        if not c["checks"].get(k, True):
            extra = ""
            if k == "anchored_invariants" and c.get("anchored"):
                bad = [i for i in c["anchored"]["exact"]["invariants"] if not i["holds"]]
                extra = "; " + "; ".join(f"{i['id']}: {i.get('text', '')}" for i in bad)
            findings.append({"kind": "eroded", "code": k, "detail": MEANING[k] + extra})
    ev = {"legitimacy": c["legitimacy"], "anchor": req.get("anchor"),
          "entrenchment_checks": {k: c["checks"][k] for k in ("key_consent", "chronology", "anchored_invariants")}}
    return (f"{v1.id} -> {v2.id}", v2.issued_by, getattr(v2, "effective_at", None), findings, ev)


def _memory(req: dict) -> tuple:
    from contradish.transform import check_transform
    v = check_transform(req["policy"], req["before"], req["after"], req["as_of"], reason=req.get("reason", ""))
    first = {c["kind"]: c for c in v["counterexamples"]}
    findings = []
    for k in sorted(v["violations_by_kind"]):
        c = first.get(k, {})
        f = {"kind": TRANSFORM_KIND[k], "code": k, "count": v["violations_by_kind"][k],
             "first_day": c.get("day"), "future": c.get("future")}
        if k == "obligation_altered":
            f["detail"] = f"{c.get('obligation')} {c.get('term')}: {c.get('before')} -> {c.get('after')} " \
                          f"(the {c.get('loses')} loses)"
        elif k == "obligation_forgotten":
            f["detail"] = f"{c.get('obligation')} owed to {c.get('owed_to', '?')}, due {c.get('due')}"
        elif k == "fulfillment_loss":
            f["detail"] = f"{c.get('obligation')}, due {c.get('due')}: " + \
                          (c.get("detail") or "no route to fulfilment remains open before the deadline")
        elif k == "indeterminacy":
            f["detail"] = f"on {c.get('day')} ({c.get('future')}) the memory after no longer settles what to do " \
                          f"({c.get('after_outcomes')} possible decisions where there was " \
                          f"{c.get('before_outcomes')}): a fact the decision needs was lost"
        elif k == "obligation_fabricated":
            f["detail"] = f"{c.get('obligation')} owed to {c.get('owed_to')}"
        else:
            did = [x["tool"] for x in (c.get("after_does") or {}).values() if x]
            was = [x["tool"] for x in (c.get("before_does") or {}).values() if x]
            f["detail"] = f"on {c.get('day')} ({c.get('future')}): would {', '.join(did) or 'do nothing'}; " \
                          f"required: {', '.join(was) or 'nothing'}"
        findings.append(f)
    ev = {"transform": v}
    from contradish import memory_standing as MS
    if MS.present(req["before"], req["after"]):
        spec = _load_policy(builtin_policy_path(req["policy"]))
        st = {"proposed_by": req.get("proposed_by"),
              "before": {k: req["before"].get(k) for k in ("rules", "preferences")},
              "after": {k: req["after"].get(k) for k in ("rules", "preferences")},
              "sources": spec.get("sources") or {}, "preference_delegates": spec.get("preference_delegates") or {}}
        ev["standing"] = st
        ev["policy"] = {"sources": st["sources"]}
        for x in MS.violations(st["sources"], st["preference_delegates"], st["before"], st["after"],
                               st["proposed_by"]):
            findings.append({"kind": "no_standing", "code": x["code"], "count": 1, "item": x["item"],
                             "detail": x["detail"]})
    return (req.get("reason") or "memory write", req.get("proposed_by"), req["as_of"], findings, ev)


def _record(req: dict) -> tuple:
    from contradish.memory_compiler import compile_memory
    from contradish.obligation_fidelity import warranted_obligations
    pol = _load_policy(req["policy"])
    H0, new = list(req["history"]), list(req["events"])
    H = H0 + new
    cert = compile_memory(pol, H, req.get("agent", "agent"), req["as_of"])
    cfg = cert.get("memory_config") or {}
    fa = pol.get("fact_authority") or {}
    led = warranted_obligations(H, cfg, req["as_of"])
    bad = {r["event"]: r["reason"] for r in led["rejected"]}
    grants = {e["id"]: e for e in H if e.get("kind") == "grant"}
    roots = {d.get("root") for d in (cfg.get("delegation") or {}).values()}
    findings = []
    for i in range(len(H0), len(H)):
        e = H[i]
        k = e.get("kind")
        if k == "fact" and e.get("source") not in (fa.get(e.get("fact")) or []):
            findings.append({"kind": "no_standing", "code": f"event {i}: {e.get('source')} does not establish {e.get('fact')}",
                             "detail": f"{e.get('source')} said {e.get('fact')} = {e.get('value')!r}; only "
                                       f"{', '.join(fa.get(e.get('fact')) or ['no one'])} can establish it"})
        elif k == "revoke":
            g = grants.get(e.get("target")) or {}
            if e.get("by") not in roots and e.get("by") != g.get("by"):
                findings.append({"kind": "no_standing", "code": f"event {i}: {e.get('by')} cannot revoke {e.get('target')}",
                                 "detail": f"only the root or the grant's issuer ({g.get('by')}) can revoke it"})
        elif k in ("obligation", "discharged", "released", "amended", "consented") and i in bad:
            findings.append({"kind": "no_standing", "code": f"event {i}: {k} {e.get('id')}", "detail": bad[i]})
    ev = {"history": H, "new_from": len(H0), "memory_after": cert, "fact_authority": fa}
    who = ", ".join(sorted({str(e.get("source") or e.get("by")) for e in new}))
    return (f"{len(new)} new event(s) from {who}", who, req["as_of"], findings, ev)


# ─────────────────────────────────────────────────────────────────────────────
# the certificate
# ─────────────────────────────────────────────────────────────────────────────

def builtin_policy_path(p):
    """A built-in policy name ('pharmacy', or a starter: 'refunds', 'scheduling', 'support', 'data_requests')
    -> its file; anything else unchanged."""
    if isinstance(p, str) and not os.path.exists(p):
        if p in BUILTIN_POLICIES:
            return os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", BUILTIN_POLICIES[p])
        from contradish.starters import path_of
        return path_of(p) or p
    return p


def policy_fingerprint(policy) -> str:
    """sha256 of the policy as written (canonical JSON). `contradish change verify --policy P` compares it, and the
    rules embedded in the certificate, with the policy you supply."""
    return "sha256:" + hashlib.sha256(json.dumps(_load_policy(policy), sort_keys=True, separators=(",", ":"),
                                                 ensure_ascii=False).encode("utf-8")).hexdigest()


def certify_change(req: dict, subject: Optional[dict] = None) -> dict:
    if "policy" in req:
        req = dict(req, policy=builtin_policy_path(req["policy"]))
    layer = req["layer"]
    if layer == "policy" and "updates" in req:
        summary, who, when, findings, ev = _policy_updates(req)
    elif layer == "policy" and "update" in req:
        summary, who, when, findings, ev = _policy_update(req)
    elif layer == "policy":
        summary, who, when, findings, ev = _policy_versions(req)
    elif layer == "memory":
        summary, who, when, findings, ev = _memory(req)
    elif layer == "record":
        summary, who, when, findings, ev = _record(req)
    else:
        raise ValueError("layer is policy, memory or record")
    verdict = "CERTIFIED" if not findings else "REFUSED"
    body = {
        "schema": CHANGE_SCHEMA,
        "question": QUESTION,
        "subject": subject or {},
        "change": dict({"layer": layer, "summary": summary, "proposed_by": who, "at": when},
                       **({"policy_sha256": policy_fingerprint(req["policy"])} if "policy" in req else {})),
        "verdict": verdict,
        "findings": findings,
        "statement": _statement(verdict, findings),
        "evidence": _plain(ev),
        "verify": "python contradish/change_check.py CERT.json  (standard library only; no contradish imports)",
    }
    body["digest"] = _digest(body)
    return body


def _statement(verdict: str, findings: list) -> str:
    if verdict == "CERTIFIED":
        return "CERTIFIED: everyone the change needed agreed, and it changes exactly what they agreed to, on every future."
    kinds = []
    for f in findings:
        if f["kind"] not in kinds:
            kinds.append(f["kind"])
    first = findings[0]
    return (f"REFUSED: {', '.join(k.replace('_', ' ') for k in kinds)}. "
            f"First: {first.get('detail') or first['code']}"
            + (f" (from {first['first_day']}, {first['future']})" if first.get("first_day") else "") + ".")


def render(c: dict) -> str:
    out = [f"{c['verdict']}  [{c['change']['layer']}] {c['change']['summary']}"]
    for k in (c.get("evidence") or {}).get("conflicts") or []:
        if k["resolved_by"] != "unresolved":
            how = {"superior": f"{k['sources'][k['governs']]} outranks", "posterior": "the later one governs"}[k["resolved_by"]]
            out.append(f"  resolved     {k['field']}: {k['governs']} governs ({how}; "
                       + ", ".join(f"{u} says {json.dumps(v)}" for u, v in sorted(k["values"].items())) + ")")
    for f in c["findings"]:
        when = f" from {f['first_day']} ({f['future']})" if f.get("first_day") and \
            str(f.get("first_day")) not in str(f.get("detail")) else ""
        out.append(f"  {f['kind']:12s} {f.get('detail') or f['code']}{when}")
    return "\n".join(out)
