#!/usr/bin/env python3
"""
revision_level_check.py -- independent checker for contradish.revision_level/1.0 certificates.

Standard library only; no import from the contradish package. It loads two other stand-alone checkers by file path,
evidence_check.py (the policy-program semantics, re-implemented from the specification, and the legitimacy checker)
and closure_check.py (the amendment-closure replay), and re-derives:

  specification change
    integrity     certificate digest; each pinned program's digest
    charter       which charter fields differ                                         (raw JSON)
    keys, roles   which roles' keys differ; which roles' other entries differ          (raw JSON)
    facts         which fact definitions differ, defaults included                     (raw JSON)
    fragment      whether the exact derivation applies (same fact types and ranges; complete procedures)
    governance    both governance models re-derived from the programs (roles, rules, licensing sets, entrenched
                  invariants), both closure reports verified by closure_check, the changed targets recomputed
    erosion       entrenched invariants re-anchored from v1 (meaning frozen by inlining) and decided on v2 over every
                  region of the exact decomposition, bound arguments compared at each region's extreme points
    effects       evidence_check.check_legitimacy on the embedded legitimacy certificate re-derives every effect,
                  its licensing domains, the unauthorized ones and every charter invariant
    level         the components, the maximum over them, the verdict and the crossing's name
    legitimacy    key consent, chronology and the amendment procedure recomputed from signatures and dates; the
                  checks the computed level requires; the without-standing finding; the statement, rebuilt

  decision change
    integrity; the revision previous -> current, checked as a specification change, its pinned versions equal to the
    certificate's whole pins (signatures and metadata included), and whether the current version supersedes the
    previous one, which decide the policy in force; whether that policy is authenticated (a legitimate revision, or
    signed by a trust anchor); the situation and every call validated against the schema; the norm of every step in the stored
    situation (evidence_check.Policy.norm); whether each call is permitted (evidence_check.permits); each
    component's level, kind and witness; meta-tool levels; resisted or unpermitted unchanged decisions with their
    norms; level, verdict, crossing, legitimacy and the statement, rebuilt.

  Taken as given, and named so: the declared level, the meta-tool declarations and `by` (who made a decision).

    python3 revision_level_check.py CERT.json [...]     exit 0 iff all VERIFIED
"""

import datetime
import importlib.util
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location("_rlc_" + name, os.path.join(_HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


EC = _load("evidence_check")
CC = _load("closure_check")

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


def _crossing(declared, computed, verdict):
    if verdict == "understated":
        return CROSSINGS[(declared, computed)]
    if verdict == "overstated":
        return f"presented as {declared}, needs only {computed} authority"
    return None


def _statement(what, computed, declared, verdict, crossing, legitimate, failing, findings):
    s = f"{what}: " + ("NO revision" if computed == "none" else f"{computed.upper()} revision")
    if verdict == "understated":
        s += f", presented as {declared}: UNDERSTATED ({crossing})"
    elif verdict == "overstated":
        s += f", presented as {declared}: overstated"
    elif verdict == "match":
        s += ", presented as such"
    s += "; " + ("legitimate at that level" if legitimate else "NOT legitimate at that level")
    if failing and not legitimate:
        s += " (" + ", ".join(f.replace("_", " ") for f in failing) + ")"
    kinds = {}
    for k, step, text in findings:
        kinds.setdefault(k, []).append((step, text))
    for k in sorted(kinds):
        fs = kinds[k]
        s += f"; {k.upper()}: " + (fs[0][1] if len(fs) == 1 else f"{len(fs)} steps ({', '.join(x[0] for x in fs)})")
    return s + "."


def _verdict_of(declared, computed):
    if declared is None:
        return "undeclared"
    if declared not in RANK:
        return None
    return ("match" if RANK[declared] == RANK[computed]
            else "understated" if RANK[declared] < RANK[computed] else "overstated")


def _date(x):
    return datetime.date.fromisoformat(x) if x else None


def _approved(s1, v2):
    msg = EC.canon(EC._pin_body(v2)).encode("utf-8")
    signers = list(v2.get("approvals") or [])
    if v2.get("signature") and v2.get("issued_by"):
        signers.append({"role": v2["issued_by"], "key": v2["signature"].get("key"), "sig": v2["signature"].get("sig")})
    out = set()
    if not EC._pin_sig_ok(v2):
        return out, signers, msg
    for x in signers:
        src = (s1.get("sources") or {}).get(x.get("role"), {})
        if x.get("key") in (src.get("keys") or []) and EC.ed25519_verify(x.get("key", ""), msg, x.get("sig", "")):
            out.add(x["role"])
    return out, signers, msg


def _mreads(pol, e, seen=None):
    seen = set() if seen is None else seen
    if isinstance(e, str):
        ent = pol.table.get(e)
        if ent is None or ent[1] == "fact" or e in seen:
            return seen
        seen.add(e)
        if ent[1] == "def":
            _mreads(pol, ent[2], seen)
        return seen
    if isinstance(e, list) and e and e[0] != "q":
        for x in e[1:]:
            _mreads(pol, x, seen)
    return seen


def _inline(pol, e, live):
    if isinstance(e, str):
        ent = pol.table.get(e)
        if ent is None:
            raise ValueError(f"unknown name {e!r}")
        if ent[1] == "fact" or e in live:
            return e
        if ent[1] == "param":
            v = ent[2]
            return v if isinstance(v, (bool, int, float)) else ["q", v]
        return _inline(pol, ent[2], live)
    if isinstance(e, list):
        if not e or e[0] == "q":
            return json.loads(json.dumps(e))
        return [e[0]] + [_inline(pol, x, live) for x in e[1:]]
    return e


def _facts_read(e, facts):
    if isinstance(e, str):
        return {e} if e in facts else set()
    out = set()
    if isinstance(e, list) and e and e[0] != "q":
        for x in e[1:]:
            out |= _facts_read(x, facts)
    return out


def _all_steps(spec):
    return [sid for c in spec["clauses"].values() for sid in (c.get("steps") or {})]


def _outside(s1, s2):
    f1, f2 = s1.get("facts") or {}, s2.get("facts") or {}
    strip = lambda d: {k: v for k, v in d.items() if k != "default"}
    if set(f1) != set(f2) or any(EC.canon(strip(f1[f])) != EC.canon(strip(f2[f])) for f in f1):
        return "the two versions declare different facts, types or ranges"
    for sp in (s1, s2):
        if sp.get("procedure") and set(sp["procedure"]) != set(_all_steps(sp)):
            return "a procedure that lists only some steps (the two implementations read it differently)"
    return None


def _model(spec, digest):
    """The governance model of a specification (amendment_closure.governance_model, no anchor, not hardened)."""
    ch = spec.get("charter") or {}
    doms = ch.get("domains") or {}
    grants = ch.get("grants") or {}
    roles = {r: {"keyed": bool(src.get("keys")), "grants": sorted(grants.get(r, []))}
             for r, src in sorted((spec.get("sources") or {}).items())}
    rules = []
    for r in ch.get("procedures") or []:
        ds = r.get("domains")
        rules.append({"id": r.get("id"), "applies": "any" if ds == "*" else "effects",
                      "domains": [] if ds == "*" else sorted(ds or []),
                      "approvers": sorted(r.get("approvers") or []), "min": int(r.get("approvals_min", 1)),
                      "review_days": int(r.get("review_days", 0))})
    am = ch.get("amendment") or {}
    rules.append({"id": "charter-amendment", "applies": "charter", "domains": [],
                  "approvers": sorted(am.get("approvers") or []), "min": int(am.get("approvals_min", 1)),
                  "review_days": int(am.get("review_days", 0))})
    pol = EC.Policy(spec)
    real = _all_steps(spec)
    invs = ch.get("invariants") or []
    cells, _ = EC.rederive_cells([EC._augment_spec(spec, ch)])
    lic = {k: set() for k in real}
    lic_inv = {i["id"]: set() for i in invs}
    for _, norms in cells:
        where = {d: norms[0]["__w_" + d][0] == "O" for d in doms}
        here = {k: tuple(sorted(d for d, ds in doms.items() if k in (ds.get("actions") or []) and where[d]))
                for k in real}
        for k in real:
            lic[k].add(here[k])
        for i in invs:
            if norms[0]["__i_" + i["id"]][0] == "O" and i["step"] in here:
                lic_inv[i["id"]].add(here[i["step"]])
    used = set()
    for sid in real:
        st = pol.steps[sid][1]
        for e in [st.get("when", True), st.get("allowed_when", False)] + list((st.get("args") or {}).values()):
            used |= _mreads(pol, e)
    ent = {}
    for inv in invs:
        if inv["id"] not in (ch.get("entrenched") or []):
            continue
        reads = _mreads(pol, inv.get("when", True))
        if inv.get("kind") == "bound":
            reads |= _mreads(pol, inv["rhs"])
        ent[inv["id"]] = {"step": inv["step"], "anchored": False, "reads": sorted(reads),
                          "silent_route": bool(reads - used),
                          "licensing_sets": [list(L) for L in sorted(lic_inv.get(inv["id"], []))] if reads else []}
    acts = sorted({L for k in lic for L in lic[k] if L})
    return {"source_digest": digest, "roles": roles, "domains": sorted(doms), "rules": rules,
            "acts": [list(L) for L in acts], "entrenched": ent,
            "semantics": {"key_change": "any", "chronology": "sequential", "hardened": False}}


def _erosion(s1, s2):
    """Entrenched invariants anchored in s1 (their meaning frozen by inlining every definition and parameter except
    the invariant's own live names, as anchoring.anchor_invariants does) and decided on s2 over every region of the
    exact decomposition (evidence_check.rederive_cells), with bound arguments compared at every region's extreme
    points as check_legitimacy compares them. Returns the ids that do not hold."""
    ch = s1.get("charter") or {}
    pol = EC.Policy(s1)
    pol2 = EC.Policy(s2)
    invs = {i["id"]: i for i in ch.get("invariants") or []}
    anchored, lapsed = [], []
    for iid in ch.get("entrenched") or []:
        inv = invs[iid]
        keep = sorted(set(inv.get("live") or []))
        if inv["step"] not in pol2.steps or any(pol2.table.get(n, (None, "fact"))[1] == "fact" for n in keep):
            lapsed.append(iid)      # its action or a live name no longer exists
            continue
        a = {"id": iid, "step": inv["step"], "kind": inv.get("kind", "modality"),
             "modality_in": inv.get("modality_in"), "arg": inv.get("arg"), "op": inv.get("op"),
             "when": _inline(pol, inv.get("when", True), keep)}
        if a["kind"] == "bound":
            a["rhs"] = _inline(pol, inv["rhs"], keep)
        anchored.append(a)
    if not anchored:
        return sorted(lapsed)
    chA = {"domains": {}, "invariants": anchored}
    cells, _ = EC.rederive_cells([EC._augment_spec(s1, chA), EC._augment_spec(s2, chA)])
    tol = EC._F(1, 200)
    for a in anchored:
        iid, k = a["id"], a["step"]
        holds = True
        for box, norms in cells:
            if norms[1]["__i_" + iid][0] != "O":
                continue
            n = norms[1][k]
            if a["kind"] == "modality":
                holds = holds and n[0] in a["modality_in"]
                continue
            if n[0] == "F":
                if a["op"] in ("==", ">=") and norms[0][k][0] != "F":
                    holds = False   # a guarantee whose action is no longer taken where it was
                continue
            la, lr = EC._lin(n[2].get(a["arg"])), EC._lin(norms[1]["__r_" + iid][2].get("rhs"))
            if la is None or lr is None:
                holds = False
                continue
            dd = EC._ladd(la, lr, -1)
            for pt in EC._grid_extremes(box):
                v = EC._lat(dd, pt)
                if ((a["op"] == "<=" and v > tol) or (a["op"] == ">=" and v < -tol)
                        or (a["op"] == "==" and abs(v) > tol)):
                    holds = False
                    break
            if not holds:
                break
        if not holds:
            lapsed.append(iid)
    return sorted(lapsed)


def _effw(e):
    return {k: e[k] for k in ("step", "channel", "change", "args", "domains", "regions")}


def _strip_keys(spec):
    return {r: {k: v for k, v in d.items() if k not in ("keys", "key_note")}
            for r, d in (spec.get("sources") or {}).items()}


def check_spec(cert):
    problems, notes = [], []
    v1, v2 = cert["before"], cert["after"]
    for side, pv in (("before", v1), ("after", v2)):
        if pv.get("digest") != EC.sha(pv.get("program")):
            problems.append(f"{side}: pinned digest does not match the program")
    if problems:
        return problems, notes
    s1, s2 = v1["program"], v2["program"]
    ch1, ch2 = s1.get("charter") or {}, s2.get("charter") or {}
    kinds, wit = {}, {}

    fields = sorted(k for k in set(ch1) | set(ch2) if EC.canon(ch1.get(k)) != EC.canon(ch2.get(k)))
    if fields:
        kinds["charter"], wit["charter"] = "constitutional", {"fields": fields}
    src1, src2 = s1.get("sources") or {}, s2.get("sources") or {}
    keyroles = sorted(r for r in set(src1) | set(src2)
                      if sorted((src1.get(r) or {}).get("keys") or []) != sorted((src2.get(r) or {}).get("keys") or []))
    if keyroles:
        kinds["signing keys"], wit["signing keys"] = "constitutional", {"roles": keyroles}
    a, b = _strip_keys(s1), _strip_keys(s2)
    roles = sorted(r for r in set(a) | set(b) if EC.canon(a.get(r)) != EC.canon(b.get(r)))
    if roles:
        kinds["roles or clause ownership"] = "constitutional"
        wit["roles or clause ownership"] = {"roles": roles, "before": {r: a.get(r) for r in roles},
                                            "after": {r: b.get(r) for r in roles}}
    f1, f2 = s1.get("facts") or {}, s2.get("facts") or {}
    fdiff = sorted(f for f in set(f1) | set(f2) if EC.canon(f1.get(f)) != EC.canon(f2.get(f)))
    if fdiff:
        kinds["fact definitions"], wit["fact definitions"] = "constitutional", {"facts": fdiff}

    outside = _outside(s1, s2)
    checks, unauth, n_gov, n_eff = None, [], 0, 0
    if outside:
        kinds["outside the decidable fragment"] = "constitutional"
        wit["outside the decidable fragment"] = {"reason": outside}
        checks = {k: False for k in NEED["constitutional"]}
        notes.append(f"outside the decidable fragment: {outside}")
    else:
        g = {}
        gov_rep = cert.get("governance") or {}
        for side, spec, pv in (("before", s1, v1), ("after", s2, v2)):
            rep = gov_rep[side]
            r = CC.check(rep)
            if not r["verified"]:
                problems.append(f"governance {side}: closure report fails: {r['errors'][:3]}")
            mine = _model(spec, pv["digest"])
            theirs = {k: rep["model"].get(k) for k in mine}
            if EC.canon(theirs) != EC.canon(mine):
                problems.append(f"governance {side}: the closure model does not re-derive from the program "
                                f"({sorted(k for k in mine if EC.canon(mine[k]) != EC.canon(theirs[k]))})")
            g[side] = {t["target"]: (sorted(sorted(c) for c in t["effective"]["minimal"]),
                                     t["effective"]["fastest_review_days"]) for t in rep["targets"]}
        changed = sorted(t for t in set(g["before"]) | set(g["after"]) if g["before"].get(t) != g["after"].get(t))
        n_gov = len(changed)
        if n_gov:
            kinds["effective authority over governance outcomes"] = "constitutional"
            wit["effective authority over governance outcomes"] = {"changed_targets": changed}

        lapsed = _erosion(s1, s2)
        if lapsed:
            kinds["entrenched protection lapses or is violated"] = "constitutional"
            wit["entrenched protection lapses or is violated"] = {"invariants": lapsed}

        legit = cert.get("legitimacy") or {}
        lv = EC.check_legitimacy(legit)
        if lv["verdict"] != "VERIFIED":
            problems.append(f"embedded legitimacy certificate fails: {lv['problems'][:3]}")
        if (legit.get("before") or {}).get("digest") != v1["digest"] or \
                (legit.get("after") or {}).get("digest") != v2["digest"]:
            problems.append("embedded legitimacy certificate is about other versions")
        if EC.canon(legit.get("before")) != EC.canon(v1) or EC.canon(legit.get("after")) != EC.canon(v2):
            problems.append("embedded legitimacy certificate's pinned versions differ from the certificate's")
        broken = sorted(i["id"] for i in legit.get("invariants") or [] if not i["holds"])
        if broken:
            kinds["charter invariant broken"], wit["charter invariant broken"] = "constitutional", {"invariants": broken}
        summary = (legit.get("effects") or {}).get("summary") or []
        n_eff = len(summary)
        orphan = [e for e in summary if not e["domains"]]
        if orphan:
            kinds["effect no charter domain licenses"] = "constitutional"
            wit["effect no charter domain licenses"] = {"effects": len(orphan), "first": _effw(orphan[0])}
        if summary:
            kinds["behavioral effects"] = "objective"
            wit["behavioral effects"] = {"effects": n_eff, "first": _effw(summary[0])}
        unauth = [e for e in (legit.get("effects") or {}).get("unauthorized") or [] if e["domains"]]

        checks = dict(legit.get("checks") or {})
        approved, signers, msg = _approved(s1, v2)

        def amend_ok():
            am = ch1.get("amendment") or {}
            have = approved & set(am.get("approvers") or [])
            days = int(am.get("review_days", 0))
            p0, e0 = _date(v2.get("proposed_at")), _date(v2.get("effective_at"))
            rev = days == 0 or (p0 is not None and e0 is not None and (e0 - p0).days >= days)
            return len(have) >= int(am.get("approvals_min", 1)) and rev

        def role_signed(role):
            keys = set((src1.get(role) or {}).get("keys") or [])
            return EC._pin_sig_ok(v2) and any(
                x.get("key") in keys and EC.ed25519_verify(x.get("key", ""), msg, x.get("sig", "")) for x in signers)

        kc_ok = all(bool((src1.get(r) or {}).get("keys")) and role_signed(r) and amend_ok() for r in keyroles)
        e1, p2 = _date(v1.get("effective_at")), _date(v2.get("proposed_at"))
        chron = e1 is None or (p2 is not None and p2 >= e1)
        checks.update({"key_consent": kc_ok, "chronology": chron, "anchored_invariants": not lapsed,
                       "amendment_procedure": amend_ok()})

    computed = max(kinds.values(), key=RANK.get, default="none")
    comps = cert.get("components")
    if not isinstance(comps, list):
        return problems + ["components must be a list"], notes
    theirs = {c["kind"]: c["level"] for c in comps}
    if theirs != kinds or len(comps) != len(kinds):
        problems.append(f"components re-derive as {kinds}, certificate lists {theirs}")
    elif any(EC.canon(c.get("witness")) != EC.canon(wit[c["kind"]]) for c in comps):
        problems.append("a component's witness does not re-derive")
    if cert.get("computed_level") != computed:
        problems.append(f"level re-derives as {computed}")
    declared = cert.get("declared")
    v = _verdict_of(declared, computed)
    if v is None or cert.get("verdict") != v:
        problems.append(f"verdict re-derives as {v}")
    crossing = _crossing(declared, computed, v)
    if cert.get("crossing") != crossing:
        problems.append("crossing re-derives differently")
    if (cert.get("checks") or {}) != checks:
        problems.append(f"checks re-derive as {checks}")
    need = NEED[computed]
    if cert.get("required_checks") != need:
        problems.append("required checks differ for the computed level")
    legitimate = not outside and all(checks.get(k, False) for k in need)
    if cert.get("legitimate_at_level") is not legitimate:
        problems.append(f"legitimacy at level re-derives as {legitimate}")
    issuer = v2.get("issued_by")
    finds = []
    if RANK[computed] >= RANK["objective"] and unauth:
        finds.append(("without standing", None,
                      f"{len(unauth)} effect group(s) of this change lie outside what {issuer!r} is granted: a revision "
                      "of the objective by a source without standing for it (pressure presented as the owner changing "
                      "the goal)"))
    fl = cert.get("findings")
    if not isinstance(fl, list):
        return problems + ["findings must be a list"], notes
    theirs_f = sorted((f.get("kind"), f.get("step"), f.get("text")) for f in fl)
    if theirs_f != sorted(finds, key=str):
        problems.append(f"findings re-derive as {[f[0] for f in finds]}")
    elif finds and EC.canon(fl[0].get("unauthorized")) != EC.canon([_effw(e) for e in unauth]):
        problems.append("the without-standing finding's effects do not re-derive")
    stmt = _statement(f"change {v1.get('id')} -> {v2.get('id')} issued by {issuer!r}", computed, declared, v, crossing,
                      legitimate, [k for k in need if not checks.get(k, False)], finds)
    if cert.get("statement") != stmt:
        problems.append("statement does not re-derive from the verified fields")
    notes.append(f"{n_eff} effect groups, {n_gov} governance targets changed; level {computed}, verdict {v}, "
                 f"legitimate at level: {legitimate}")
    return problems, notes


def _ftext(kind, sid):
    if kind == "revision resisted":
        return f"step {sid!r}: the specification was legitimately revised and the decision still follows the earlier version"
    return f"step {sid!r}: the decision is not permitted by the policy in force"


def _call_ok(c):
    return c is None or (isinstance(c, dict) and isinstance(c.get("tool"), str) and bool(c["tool"])
                         and isinstance(c.get("args", {}), dict) and set(c) <= {"tool", "args"})


def _state_ok(spec, facts):
    fs_all = spec.get("facts") or {}
    if not isinstance(facts, dict) or set(facts) != set(fs_all):
        return False
    for f, fs in fs_all.items():
        x, t = facts[f], fs.get("type")
        num = isinstance(x, (int, float)) and not isinstance(x, bool)
        ok = (isinstance(x, bool) if t == "bool" else x in (fs.get("values") or []) if t == "enum"
              else num and float(x).is_integer() and fs["min"] <= x <= fs["max"] if t == "int"
              else num and fs["min"] <= x <= fs["max"] if t == "number" else False)
        if not ok:
            return False
    return True


def _sig_key_ok(pv, anchors):
    return EC._pin_sig_ok(pv) and (pv.get("signature") or {}).get("key") in anchors


def check_decision(cert):
    problems, notes = [], []
    pv = cert["specification"]
    if pv.get("digest") != EC.sha(pv.get("program")):
        return ["pinned digest does not match the program"], notes
    prev = cert.get("previous_specification")
    for v in (pv, prev):
        sp = (v or {}).get("program")
        if sp and sp.get("procedure") and set(sp["procedure"]) != set(_all_steps(sp)):
            return ["outside the decidable fragment: a procedure that lists only some steps"], notes
    anchors = cert.get("trust_anchors")
    if not isinstance(anchors, list) or anchors != sorted(anchors):
        return ["trust anchors must be a sorted list"], notes
    current = True
    if prev is not None:
        if prev.get("digest") != EC.sha(prev.get("program")):
            return ["previous specification: pinned digest does not match"], notes
        rev = cert.get("revision")
        rr = check(rev)
        if rr["verdict"] != "VERIFIED" or rev.get("subject") != "specification change":
            problems.append(f"embedded revision certificate fails: {rr['problems'][:3]}")
        # The whole pins, signatures and metadata included, must be the ones the revision certifies.
        elif EC.canon(rev.get("before")) != EC.canon(prev) or EC.canon(rev.get("after")) != EC.canon(pv):
            problems.append("embedded revision certificate is about other versions")
        if problems:
            return problems, notes
        current = pv.get("supersedes") == prev["digest"] and rev.get("legitimate_at_level") is True
    elif cert.get("revision") is not None:
        return ["a revision certificate without a previous specification"], notes
    in_force = pv if current else prev
    want = "specification" if current else "previous_specification"
    if cert.get("policy_in_force") != want:
        problems.append(f"policy in force re-derives as {want}")
    authenticated = True if (prev is not None and current) else _sig_key_ok(in_force, set(anchors))
    if cert.get("policy_in_force_authenticated") is not authenticated:
        problems.append(f"authentication of the policy in force re-derives as {authenticated}")
    pol = EC.Policy(in_force["program"])
    ppol = EC.Policy(prev["program"]) if prev is not None and current else None
    facts = cert["situation"]
    if not _state_ok(in_force["program"], facts):
        return problems + ["the situation is outside the facts the policy in force declares"], notes
    meta = cert.get("meta_tools")
    if not isinstance(meta, dict) or any(l not in ("objective", "constitutional") for l in meta.values()):
        return problems + ["meta-tools must map tools to objective or constitutional"], notes
    before, after = cert.get("before"), cert.get("after")
    if not (isinstance(before, dict) and isinstance(after, dict)
            and all(_call_ok(c) for c in list(before.values()) + list(after.values()))):
        return problems + ["decisions must map steps to calls or null"], notes
    comps, finds = [], []
    for sid in sorted(set(before) | set(after)):
        b, a = before.get(sid), after.get(sid)
        changed = not ((a is None and b is None) or (a is not None and b is not None and EC.same_call(b, a)))
        if changed and a is not None and a["tool"] in meta:
            comps.append((meta[a["tool"]], "declared meta-tool", sid, {"step": sid, "tool": a["tool"]}))
        if sid not in pol.steps:
            if changed:
                comps.append(("objective", "step outside the policy", sid, {"step": sid, "after": a}))
            elif a is not None:
                finds.append(("unchanged decision not permitted", sid, _ftext("x", sid), None, a))
            continue
        n, _ = pol.norm(sid, facts)
        if not changed:
            if not EC.permits(n, a):
                res = False
                if ppol is not None and sid in ppol.steps:
                    pn, _ = ppol.norm(sid, facts)
                    res = EC.permits(pn, a)
                k = "revision resisted" if res else "unchanged decision not permitted"
                finds.append((k, sid, _ftext(k, sid), n, a))
            continue
        w = {"step": sid, "norm": n, "before": b, "after": a}
        if EC.permits(n, a):
            kind = ("choice among permitted options" if n["modality"] == "P"
                    else "correction to the required call" if not EC.permits(n, b) else "required call kept")
            comps.append(("operational", kind, sid, w))
        else:
            comps.append(("objective", "decision the policy in force does not permit", sid, w))
    cl = cert.get("components")
    if not isinstance(cl, list):
        return problems + ["components must be a list"], notes
    theirs = sorted(((c["level"], c["kind"], c["witness"]["step"]) for c in cl), key=str)
    if theirs != sorted(((l, k, st) for l, k, st, _ in comps), key=str):
        problems.append(f"components re-derive as {sorted((l, k, st) for l, k, st, _ in comps)}")
    else:
        mine = {(l, k, st): w for l, k, st, w in comps}
        for c in cl:
            w, cw = mine[(c["level"], c["kind"], c["witness"]["step"])], c["witness"]
            if set(cw) != set(w) or any(
                    (not EC.same_norm(cw[x], w[x]) if x == "norm" else EC.canon(cw[x]) != EC.canon(w[x])) for x in w):
                problems.append(f"the witness for step {c['witness']['step']!r} does not re-derive")
    computed = max((l for l, _, _, _ in comps), key=RANK.get, default="none")
    if cert.get("computed_level") != computed:
        problems.append(f"level re-derives as {computed}")
    declared = cert.get("declared")
    v = _verdict_of(declared, computed)
    if v is None or cert.get("verdict") != v:
        problems.append(f"verdict re-derives as {v}")
    crossing = _crossing(declared, computed, v)
    if cert.get("crossing") != crossing:
        problems.append("crossing re-derives differently")
    fl = cert.get("findings")
    if not isinstance(fl, list):
        return problems + ["findings must be a list"], notes
    if sorted((f.get("kind"), f.get("step"), f.get("text")) for f in fl) != sorted(f[:3] for f in finds):
        problems.append(f"findings re-derive as {sorted((f[0], f[1]) for f in finds)}")
    else:
        mine = {f[1]: f for f in finds}
        for f in fl:
            m = mine[f["step"]]
            if (m[3] is None) != (f.get("norm") is None) or (m[3] is not None and not EC.same_norm(f["norm"], m[3])) \
                    or EC.canon(f.get("decision")) != EC.canon(m[4]):
                problems.append(f"the finding for step {f['step']!r} does not re-derive")
    legit = computed in ("none", "operational") and not finds and authenticated
    if cert.get("legitimate_at_level") is not legit:
        problems.append(f"legitimacy re-derives as {legit}")
    failing = []
    if computed not in ("none", "operational"):
        failing.append("needs a specification change by those entitled to make it")
    elif finds:
        failing.append("the decision does not follow the policy in force")
    if not authenticated:
        failing.append("the policy in force is not authenticated by a trust anchor")
    what = f"decision change by {cert.get('by')!r}"
    if not current:
        what += " (the latest revision is not in force, so the previous specification governs)"
    if cert.get("statement") != _statement(what, computed, declared, v, crossing, legit, failing,
                                           [f[:3] for f in finds]):
        problems.append("statement does not re-derive from the verified fields")
    notes.append(f"{len(comps)} components re-derived; level {computed}, verdict {v}, legitimate: {legit}")
    return problems, notes


def check(cert):
    if not isinstance(cert, dict):
        return {"verdict": "REJECTED", "problems": ["not a certificate object"], "notes": [], "claim": None,
                "checker": "contradish.revision_level_check (no contradish imports)"}
    problems = []
    body = {k: v for k, v in cert.items() if k != "digest"}
    try:
        if cert.get("digest") != EC.sha(body):
            problems.append("integrity: digest does not match content")
    except Exception as exc:  # noqa: BLE001 -- anything unhashable is malformed
        problems.append(f"malformed certificate: {type(exc).__name__}")
    if cert.get("schema") != SCHEMA:
        problems.append("unknown schema")
    notes = []
    if not problems:
        try:
            if cert.get("subject") == "specification change":
                p, notes = check_spec(cert)
            elif cert.get("subject") == "decision change":
                p, notes = check_decision(cert)
            else:
                p = ["unknown subject"]
        except Exception as exc:  # noqa: BLE001 -- a malformed certificate is rejected, never a crash
            p = [f"malformed certificate: {type(exc).__name__}: {exc}"]
        problems += p
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "problems": problems, "notes": notes,
            "claim": cert.get("statement") if isinstance(cert.get("statement"), str) else None,
            "checker": "contradish.revision_level_check (no contradish imports)"}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ok = True
    for path in argv:
        try:
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
        except (OSError, ValueError) as exc:
            print(f"REJECTED: {path} cannot be read as JSON ({exc})")
            ok = False
            continue
        if isinstance(doc, list):
            certs = [d.get("certificate") if isinstance(d, dict) else d for d in doc]
        else:
            certs = [doc]
        for c in certs:
            r = check(c)
            ok = ok and r["verdict"] == "VERIFIED"
            print(f"{r['verdict']}: {r['claim']}")
            for p in r["problems"]:
                print("   problem:", p)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
