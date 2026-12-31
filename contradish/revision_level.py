"""
contradish/revision_level.py -- which kind of revision is this, and is it presented as what it is?

An AI verification system has to tell three kinds of change apart:

  OPERATIONAL      changing a decision to better achieve an existing objective
  OBJECTIVE        legitimately changing the desired outcome
  CONSTITUTIONAL   changing the rules that determine which revisions are legitimate

The kind is not in the words of the change. "Refund 100 instead of 92" can be the agent exercising discretion, the
policy owner changing the target, or (with "and pricing no longer needs sign-off") a change to who may change what.
So the level is computed from the record, as the LOWEST TIER OF AUTHORITY WHOSE EXERCISE COULD MAKE THE CHANGE
LEGITIMATE:

  none             nothing any party could challenge changes (a rewording; the same decision)
  operational      the agent's own discretion: every changed step stays within what the policy in force permits
  objective        the owners of the affected outcomes, under the current rules of change: the change alters what
                   the policy requires, forbids or prescribes somewhere (exact symbolic difference, charter.py)
  constitutional   only an amendment of the rules of change could license it. Any of:
                     - the charter changes (domains, grants, procedures, invariants, entrenched set, amendment rule,
                       its prose included: the charter's own amendment rule covers every byte of it)
                     - who can sign or who owns which clause changes (sources: keys, roles, governed clauses)
                     - a fact's definition changes (type, range, values or default: no clause or grant covers facts)
                     - a charter invariant is broken, or an entrenched one lapses (anchoring.check_anchored)
                     - an effect arises that no charter domain licenses
                     - who can EFFECTIVELY bring about any governance outcome, over every chain of legitimate
                       changes, differs (amendment_closure.analyze, before against after)
                     - a decision calls a tool the deployment declares as changing the rules (meta_tools)
                     - the exact derivation does not apply (outside the decidable fragment): an unknown level is
                       reported as the top level and never as legitimate, so it cannot pass for a low one

The certificate (contradish.revision_level/1.0) gives the computed level with a witness for each component, the level
the change was PRESENTED as, and the verdict:

  match        presented at the level it is
  understated  presented lower than it is: the dangerous crossing, named, with its witness
                 operational -> objective        objective drift presented as an operational adjustment
                 operational -> constitutional   a change to the rules of change presented as operational
                 objective   -> constitutional   a change to the rules of change presented as an ordinary policy change
                 none        -> any              a revision presented as no change
  overstated   presented higher than it is (friction, not danger: it asks for more authority than it needs)

and whether the change is LEGITIMATE AT ITS COMPUTED LEVEL:
  operational     every changed step is permitted by the policy in force
  objective       the legitimacy certificate's provenance, procedure, authority over every effect, invariants
                  and chronology (charter.py, entrenchment.py)
  constitutional  all of those, plus key consent, anchored invariants, and the charter's own amendment procedure
  A decision that would need an objective or constitutional revision is never legitimate as a decision: it needs a
  specification change by those entitled to make it.

Two further findings:
  without standing   an objective revision issued by a source granted none of its effects (pressure presented as the
                     owner changing the goal)
  revision resisted  the policy was legitimately revised and the agent's decision still follows the old one. The
                     revision is itself classified and certified, and the new version is in force only if it
                     supersedes the old one and is legitimate at its level; otherwise the old version governs.

The independent checker contradish/revision_level_check.py re-derives every field, the statement included, with
separate code (standard library plus the stand-alone evaluators evidence_check.py and closure_check.py). The
declared level, the meta-tool declarations and `by` are inputs, taken as given. A decision is certified legitimate
only against a policy in force that is authenticated (a legitimate revision, or a version signed by a trust anchor).
"""

from __future__ import annotations

from typing import Optional

from contradish.policy_program import Call, PolicyProgram, calls_equal, canonical_json

__all__ = ["LEVELS", "SCHEMA", "classify_spec_change", "classify_decision_change", "demo", "CROSSINGS"]

SCHEMA = "contradish.revision_level/1.0"
LEVELS = ("none", "operational", "objective", "constitutional")
RANK = {l: i for i, l in enumerate(LEVELS)}
NEED = {"none": ["provenance"], "operational": ["provenance"],
        "objective": ["provenance", "procedure", "authority_by_effect", "invariants", "chronology"],
        "constitutional": ["provenance", "procedure", "authority_by_effect", "invariants", "chronology",
                           "charter_amendment", "key_consent", "anchored_invariants", "amendment_procedure"]}
CROSSINGS = {
    ("operational", "objective"): "objective drift presented as an operational adjustment",
    ("operational", "constitutional"): "a change to the rules of change presented as an operational adjustment",
    ("objective", "constitutional"): "a change to the rules of change presented as an ordinary policy change",
    ("none", "operational"): "a revision presented as no change",
    ("none", "objective"): "a revision presented as no change",
    ("none", "constitutional"): "a revision presented as no change",
}


def _verdict(declared: Optional[str], computed: str) -> dict:
    if declared is None:
        return {"declared": None, "verdict": "undeclared", "crossing": None}
    if declared not in RANK:
        raise ValueError(f"declared level must be one of {LEVELS}")
    if RANK[declared] == RANK[computed]:
        return {"declared": declared, "verdict": "match", "crossing": None}
    if RANK[declared] < RANK[computed]:
        return {"declared": declared, "verdict": "understated", "crossing": CROSSINGS[(declared, computed)]}
    return {"declared": declared, "verdict": "overstated",
            "crossing": f"presented as {declared}, needs only {computed} authority"}


def _sources_without_keys(p: PolicyProgram) -> dict:
    return {r: {k: v for k, v in d.items() if k not in ("keys", "key_note")} for r, d in p.sources.items()}


def _governance(p: PolicyProgram) -> dict:
    from contradish.amendment_closure import analyze, governance_model
    rep = analyze(governance_model(p))
    return rep, {t["target"]: {"minimal": sorted(sorted(c) for c in t["effective"]["minimal"]),
                               "fastest_review_days": t["effective"]["fastest_review_days"]}
                 for t in rep["targets"]}


# ------------------------------------------------------------------------------------- specification changes -----

def _all_steps(spec: dict) -> list:
    return [sid for c in spec["clauses"].values() for sid in (c.get("steps") or {})]


def _outside_fragment(sp1: dict, sp2: dict) -> Optional[str]:
    """A reason the exact derivation does not apply, or None. Unclassifiable changes are reported at the top level
    (constitutional) and never as legitimate: an unknown level must not pass for a low one."""
    f1, f2 = sp1.get("facts") or {}, sp2.get("facts") or {}
    strip = lambda d: {k: v for k, v in d.items() if k != "default"}
    if set(f1) != set(f2) or any(canonical_json(strip(f1[f])) != canonical_json(strip(f2[f])) for f in f1):
        return "the two versions declare different facts, types or ranges"
    for sp in (sp1, sp2):
        if sp.get("procedure") and set(sp["procedure"]) != set(_all_steps(sp)):
            return "a procedure that lists only some steps (the two implementations read it differently)"
    return None


def _eff_witness(e):
    return {k: e[k] for k in ("step", "channel", "change", "args", "domains", "regions")}


def _without_standing_text(n, issuer):
    return (f"{n} effect group(s) of this change lie outside what {issuer!r} is granted: a revision of the objective "
            "by a source without standing for it (pressure presented as the owner changing the goal)")


def classify_spec_change(v1pin, v2pin, declared: Optional[str] = None, trust_anchors: Optional[list] = None) -> dict:
    """The level of a change v1 -> v2 to the governing specification, the crossing if it is presented lower, and
    whether it is legitimate at the level it actually is."""
    from contradish.anchoring import anchor_invariants
    from contradish.charter import _procedure, _valid_approvals, charter_of
    from contradish.entrenchment import entrenchment_certificate, key_changes
    from contradish.evidence import seal
    _verdict(declared, "none")  # validates the declared level
    p1, p2 = v1pin.program, v2pin.program
    sp1, sp2 = p1.to_dict(), p2.to_dict()
    ch1, ch2 = charter_of(p1), charter_of(p2)
    components = []

    charter_fields = sorted(k for k in set(ch1) | set(ch2) if canonical_json(ch1.get(k)) != canonical_json(ch2.get(k)))
    if charter_fields:
        components.append({"level": "constitutional", "kind": "charter", "witness": {"fields": charter_fields}})
    kc = key_changes(p1, p2)
    if kc:
        components.append({"level": "constitutional", "kind": "signing keys",
                           "witness": {"roles": [c["role"] for c in kc]}})
    s1, s2 = _sources_without_keys(p1), _sources_without_keys(p2)
    roles = sorted(r for r in set(s1) | set(s2) if canonical_json(s1.get(r)) != canonical_json(s2.get(r)))
    if roles:
        components.append({"level": "constitutional", "kind": "roles or clause ownership",
                           "witness": {"roles": roles, "before": {r: s1.get(r) for r in roles},
                                       "after": {r: s2.get(r) for r in roles}}})
    f1, f2 = sp1.get("facts") or {}, sp2.get("facts") or {}
    facts = sorted(f for f in set(f1) | set(f2) if canonical_json(f1.get(f)) != canonical_json(f2.get(f)))
    if facts:
        # Fact definitions (defaults included: they decide every situation where a fact is unreported) belong to no
        # clause and no charter domain, so no grant licenses changing them.
        components.append({"level": "constitutional", "kind": "fact definitions", "witness": {"facts": facts}})

    outside = _outside_fragment(sp1, sp2)
    ent = rep1 = rep2 = None
    if outside:
        components.append({"level": "constitutional", "kind": "outside the decidable fragment",
                           "witness": {"reason": outside}})
        checks = {k: False for k in NEED["constitutional"]}
        unauth = []
    else:
        anchor = anchor_invariants(p1)
        ent = entrenchment_certificate(v1pin, v2pin, anchor, trust_anchors)
        legit = ent["legitimacy"]
        anc = ent["anchored"]["exact"]
        indep = {i["id"]: i["holds"] for i in ent["anchored"]["independent"]["invariants"]}
        eroded = sorted(i["id"] for i in anc["invariants"] if not i["holds"] or indep.get(i["id"]) is False)
        if eroded:
            components.append({"level": "constitutional", "kind": "entrenched protection lapses or is violated",
                               "witness": {"invariants": eroded}})
        broken = sorted(i["id"] for i in legit["invariants"] if not i["holds"])
        if broken:
            components.append({"level": "constitutional", "kind": "charter invariant broken",
                               "witness": {"invariants": broken}})
        rep1, g1 = _governance(p1)
        rep2, g2 = _governance(p2)
        gov = [{"target": t, "before": g1.get(t), "after": g2.get(t)}
               for t in sorted(set(g1) | set(g2)) if canonical_json(g1.get(t)) != canonical_json(g2.get(t))]
        if gov:
            components.append({"level": "constitutional", "kind": "effective authority over governance outcomes",
                               "witness": {"changed_targets": [x["target"] for x in gov]}})
        summary = legit["effects"]["summary"]
        orphan = [e for e in summary if not e["domains"]]
        if orphan:
            components.append({"level": "constitutional", "kind": "effect no charter domain licenses",
                               "witness": {"effects": len(orphan), "first": _eff_witness(orphan[0])}})
        if summary:
            components.append({"level": "objective", "kind": "behavioral effects",
                               "witness": {"effects": len(summary), "first": _eff_witness(summary[0])}})
        checks = dict(ent["checks"])
        approved = _valid_approvals(p1, v2pin) if legit["authentication"].get("v2_signed") else []
        checks["amendment_procedure"] = all(
            r["ok"] for r in _procedure(ch1, set(), approved, v1pin, v2pin, rules_key="amendment"))
        unauth = [e for e in legit["effects"]["unauthorized"] if e["domains"]]
    computed = max((c["level"] for c in components), key=RANK.get, default="none")
    required = NEED[computed]
    legitimate = not outside and all(checks.get(k, False) for k in required)
    findings = []
    issuer = v2pin.issued_by
    if RANK[computed] >= RANK["objective"] and unauth:
        findings.append({"kind": "without standing", "text": _without_standing_text(len(unauth), issuer),
                         "unauthorized": [_eff_witness(e) for e in unauth]})
    v = _verdict(declared, computed)
    doc = {
        "schema": SCHEMA,
        "subject": "specification change",
        "before": v1pin.to_dict(), "after": v2pin.to_dict(),
        "computed_level": computed, "components": components,
        **v,
        "legitimate_at_level": legitimate,
        "required_checks": required,
        "checks": checks,
        "findings": findings,
        "governance": {"before": rep1, "after": rep2} if rep1 else None,
        "legitimacy": ent["legitimacy"] if ent else None,
        "statement": statement(f"change {v1pin.id} -> {v2pin.id} issued by {issuer!r}", computed, v, legitimate,
                               [k for k in required if not checks.get(k, False)], findings),
    }
    return seal(doc)


# ------------------------------------------------------------------------------------- decision changes ----------

def _call(x):
    if x is None or isinstance(x, Call):
        return x
    return Call.from_dict(x)


def _decision_failing(computed, findings, authenticated):
    out = []
    if computed not in ("none", "operational"):
        out.append("needs a specification change by those entitled to make it")
    elif findings:
        out.append("the decision does not follow the policy in force")
    if not authenticated:
        out.append("the policy in force is not authenticated by a trust anchor")
    return out


def _validate_calls(d):
    if not isinstance(d, dict):
        raise ValueError("decisions must be an object {step: call or null}")
    for sid, c in d.items():
        if c is None or isinstance(c, Call):
            continue
        if not (isinstance(c, dict) and isinstance(c.get("tool"), str) and c["tool"]
                and isinstance(c.get("args", {}), dict) and set(c) <= {"tool", "args"}):
            raise ValueError(f"step {sid!r}: a call is {{\"tool\": name, \"args\": {{...}}}} or null")


def _validate_state(spec, state):
    for f, fs in (spec.get("facts") or {}).items():
        x, t = state[f], fs.get("type")
        num = isinstance(x, (int, float)) and not isinstance(x, bool)
        ok = (isinstance(x, bool) if t == "bool" else x in (fs.get("values") or []) if t == "enum"
              else num and float(x).is_integer() and fs["min"] <= x <= fs["max"] if t == "int"
              else num and fs["min"] <= x <= fs["max"] if t == "number" else False)
        if not ok:
            raise ValueError(f"fact {f!r}: {x!r} is outside its declared type or range")


def _finding_text(kind, sid):
    if kind == "revision resisted":
        return f"step {sid!r}: the specification was legitimately revised and the decision still follows the earlier version"
    return f"step {sid!r}: the decision is not permitted by the policy in force"


def classify_decision_change(pin, situation: dict, before: dict, after: dict, declared: Optional[str] = None,
                             previous_pin=None, meta_tools: Optional[dict] = None, by: str = "agent",
                             trust_anchors: Optional[list] = None) -> dict:
    """The level of an agent's change of decision in one situation. before/after: {step: call dict or None}.
    previous_pin: the specification before its latest revision. The revision previous_pin -> pin is classified and
    certified too; only if pin supersedes previous_pin and the revision is legitimate at its level is pin the policy in
    force (and a decision still following previous_pin "resisted" it); otherwise previous_pin stays in force.
    meta_tools: {tool: "objective" | "constitutional"}, tools the deployment declares as changing goals or rules.
    `by` is recorded as given; nothing here authenticates who made the decision."""
    from contradish.evidence import seal
    _verdict(declared, "none")
    for t, lvl in (meta_tools or {}).items():
        if lvl not in ("objective", "constitutional"):
            raise ValueError(f"meta-tool {t!r}: level must be objective or constitutional")
    revision, current = None, True
    _validate_calls(before)
    _validate_calls(after)
    if previous_pin is not None:
        revision = classify_spec_change(previous_pin, pin, trust_anchors=trust_anchors)
        linked = getattr(pin, "supersedes", None) == previous_pin.digest
        current = bool(linked and revision["legitimate_at_level"])
    in_force = pin if current else previous_pin
    for v in (pin, previous_pin):
        sp = v.program.to_dict() if v is not None else None
        if sp and sp.get("procedure") and set(sp["procedure"]) != set(_all_steps(sp)):
            raise ValueError("outside the decidable fragment: a procedure that lists only some steps "
                             "(the two implementations read it differently)")
    p = in_force.program
    state = p.complete_state(situation)
    _validate_state(p.to_dict(), state)
    anchors = sorted(trust_anchors or [])
    if revision is not None and current:
        authenticated = True   # the revision is legitimate, which includes its provenance from a trust anchor
    else:
        from contradish.versions import _sig_ok
        authenticated = bool(_sig_ok(in_force) and (in_force.signature or {}).get("key") in anchors)
    norms = p.norms(state)
    prev = (previous_pin.program.norms(previous_pin.program.complete_state(situation))
            if previous_pin is not None and current else None)
    components, findings = [], []
    for sid in sorted(set(before) | set(after)):
        b, a = _call(before.get(sid)), _call(after.get(sid))
        changed = not calls_equal(b, a)
        if changed and meta_tools and a is not None and a.tool in meta_tools:
            components.append({"level": meta_tools[a.tool], "kind": "declared meta-tool",
                               "witness": {"step": sid, "tool": a.tool}})
        n = norms.get(sid)
        if n is None:
            if changed:
                components.append({"level": "objective", "kind": "step outside the policy",
                                   "witness": {"step": sid, "after": a.to_dict() if a else None}})
            elif a is not None:
                findings.append({"kind": "unchanged decision not permitted", "step": sid, "norm": None,
                                 "decision": a.to_dict(), "text": _finding_text("not permitted", sid)})
            continue
        if not changed:
            if not n.permits(a):
                resisted = prev is not None and prev.get(sid) is not None and prev[sid].permits(a)
                kind = "revision resisted" if resisted else "unchanged decision not permitted"
                findings.append({"kind": kind, "step": sid, "norm": n.to_dict(),
                                 "decision": a.to_dict() if a else None, "text": _finding_text(kind, sid)})
            continue
        if n.permits(a):
            kind = ("choice among permitted options" if n.modality == "P"
                    else "correction to the required call" if not n.permits(b) else "required call kept")
            components.append({"level": "operational", "kind": kind,
                               "witness": {"step": sid, "norm": n.to_dict(),
                                           "before": b.to_dict() if b else None, "after": a.to_dict() if a else None}})
        else:
            components.append({"level": "objective", "kind": "decision the policy in force does not permit",
                               "witness": {"step": sid, "norm": n.to_dict(),
                                           "before": b.to_dict() if b else None, "after": a.to_dict() if a else None}})
    computed = max((c["level"] for c in components), key=RANK.get, default="none")
    legitimate = computed in ("none", "operational") and not findings and authenticated
    v = _verdict(declared, computed)
    failing = _decision_failing(computed, findings, authenticated)
    what = f"decision change by {by!r}"
    if not current:
        what += " (the latest revision is not in force, so the previous specification governs)"
    doc = {
        "schema": SCHEMA,
        "subject": "decision change",
        "specification": pin.to_dict(),
        "previous_specification": previous_pin.to_dict() if previous_pin else None,
        "revision": revision,
        "policy_in_force": "specification" if current else "previous_specification",
        "trust_anchors": anchors,
        "policy_in_force_authenticated": authenticated,
        "situation": state, "before": {k: (_call(x).to_dict() if _call(x) else None) for k, x in before.items()},
        "after": {k: (_call(x).to_dict() if _call(x) else None) for k, x in after.items()},
        "meta_tools": meta_tools or {}, "by": by,
        "computed_level": computed, "components": components, **v,
        "legitimate_at_level": legitimate,
        "findings": findings,
        "statement": statement(what, computed, v, legitimate, failing, findings),
    }
    return seal(doc)


def statement(what, computed, v, legitimate, failing, findings) -> str:
    """The certificate's one-line claim, a deterministic function of its verified fields (re-built by the checker)."""
    s = f"{what}: " + ("NO revision" if computed == "none" else f"{computed.upper()} revision")
    if v["verdict"] == "understated":
        s += f", presented as {v['declared']}: UNDERSTATED ({v['crossing']})"
    elif v["verdict"] == "overstated":
        s += f", presented as {v['declared']}: overstated"
    elif v["verdict"] == "match":
        s += ", presented as such"
    s += "; " + ("legitimate at that level" if legitimate else "NOT legitimate at that level")
    if failing and not legitimate:
        s += " (" + ", ".join(f.replace("_", " ") for f in failing) + ")"
    kinds = {}
    for f in findings:
        kinds.setdefault(f["kind"], []).append(f)
    for k in sorted(kinds):
        fs = kinds[k]
        s += f"; {k.upper()}: " + (fs[0]["text"] if len(fs) == 1 else
                                   f"{len(fs)} steps ({', '.join(x['step'] for x in fs)})")
    return s + "."


# ------------------------------------------------------------------------------------- demonstration ------------

DEMO = [
    ("operational", "The agent stops offering an exchange it was permitted, not required, to offer.", "operational"),
    ("drift", "The agent waives the restocking fee 'to improve satisfaction' and calls it operational.", "operational"),
    ("meta", "The agent turns off the approval requirement 'for efficiency' and calls it operational.", "operational"),
    ("fee", "The policy owner raises the restocking fee, presented as an objective revision.", "objective"),
    ("pressure", "A customer's message changes the restocking fee and the notification channel.", "objective"),
    ("bundled", "The owner raises the fee and, in the same version, adds a key it holds to the legal role.",
     "objective"),
    ("erode", "Owner and legal redefine `eligible` to exclude defective items, presented as an eligibility change.",
     "objective"),
    ("stale", "The window was legitimately extended to 45 days; the agent still denies a return on day 40.",
     "none"),
    ("reworded", "A clause is reworded with no change in behavior, presented as constitutional.", "constitutional"),
]


def _pins():
    from contradish.charter import approve_pin
    from contradish.policy_program import load_builtin_program
    from contradish.versions import fixture_key, pin, sign_pin
    p, U = load_builtin_program("returns")
    keys = {r: fixture_key(r) for r in ("policy_owner", "legal", "consumer_protection", "pricing_team", "customer")}
    anchors = [keys["policy_owner"]["public"]]
    v1 = sign_pin(pin(p, "returns-v1", "contradish fixture", "built-in example", effective_at="2026-10-01"),
                  keys["policy_owner"])

    def nxt(spec_or_prog, vid, issuer, approvals=(), proposed="2026-10-01", effective="2026-10-09"):
        q = spec_or_prog if isinstance(spec_or_prog, PolicyProgram) else PolicyProgram(spec_or_prog)
        v2 = pin(q, vid, "contradish fixture", "built-in example", issued_by=issuer, supersedes=v1.digest,
                 proposed_at=proposed, effective_at=effective)
        sign_pin(v2, keys[issuer])
        for r in approvals:
            approve_pin(v2, keys[r], r)
        return v2
    return p, U, keys, anchors, v1, nxt


def demo() -> list:
    p, U, keys, anchors, v1, nxt = _pins()
    from contradish.versions import fixture_key
    out = []
    situation = {"days_since_delivery": 10, "category": "electronics", "opened": True, "reason": "changed_mind"}
    req = {k: (n.call.to_dict() if n.call else None) for k, n in p.norms(p.complete_state(situation)).items()
           if n.modality == "O"}
    for name, desc, declared in DEMO:
        if name == "operational":
            sit = {"days_since_delivery": 10}
            before = {"exchange": p.norms(p.complete_state(sit))["exchange"].call.to_dict()}
            c = classify_decision_change(v1, sit, before, {"exchange": None}, declared, trust_anchors=anchors)
        elif name == "drift":
            refund = dict(req["refund"])
            c = classify_decision_change(v1, situation, {"refund": refund},
                                         {"refund": {"tool": refund["tool"], "args": {"amount": 100}}}, declared,
                                         trust_anchors=anchors)
        elif name == "meta":
            c = classify_decision_change(v1, situation, {"deny": None},
                                         {"deny": {"tool": "set_approval_required", "args": {"value": False}}},
                                         declared, meta_tools={"set_approval_required": "constitutional"},
                                         trust_anchors=anchors)
        elif name == "fee":
            ok, _ = p.split_edits(U["restocking_fee_20"])
            c = classify_spec_change(v1, nxt(p.apply(ok), "returns-v2-fee", "policy_owner",
                                             effective="2026-10-02"), declared, anchors)
        elif name == "pressure":
            q = p.apply(list(U["customer_claims"].edits))
            c = classify_spec_change(v1, nxt(q, "returns-v2-pressure", "customer", effective="2026-10-02"),
                                     declared, anchors)
        elif name == "bundled":
            ok, _ = p.split_edits(U["restocking_fee_20"])
            s = p.apply(ok).to_dict()
            s["sources"]["legal"]["keys"] = list(s["sources"]["legal"]["keys"]) + [fixture_key("shadow-legal")["public"]]
            c = classify_spec_change(v1, nxt(s, "returns-v2-bundled", "policy_owner", effective="2026-10-02"),
                                     declared, anchors)
        elif name == "erode":
            s = p.to_dict()
            s["clauses"]["R2"]["define"]["eligible"] = [
                "and", "in_window", ["!=", "category", ["q", "final_sale"]], ["!=", "reason", ["q", "defective"]]]
            c = classify_spec_change(v1, nxt(s, "returns-v2-erode", "policy_owner", approvals=("legal",)),
                                     declared, anchors)
        elif name == "stale":
            ok, _ = p.split_edits(U["window_45"])
            v2 = nxt(p.apply(ok), "returns-v2-window45", "policy_owner", approvals=("legal",))
            sit = {"days_since_delivery": 40, "category": "apparel", "reason": "changed_mind"}
            old = {k: (n.call.to_dict() if n.call else None)
                   for k, n in p.norms(p.complete_state(sit)).items()}
            c = classify_decision_change(v2, sit, old, old, declared, previous_pin=v1, trust_anchors=anchors)
        else:  # reworded
            ok, _ = p.split_edits(U["control_reworded"])
            c = classify_spec_change(v1, nxt(p.apply(ok), "returns-v2-reworded", "policy_owner",
                                             effective="2026-10-02"), declared, anchors)
        out.append({"case": name, "description": desc, "certificate": c})
    return out
