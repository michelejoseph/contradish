"""
contradish/rule_of_law.py -- the rule of law for AI behavior, as checkable properties.

An AI agent governed by a policy is governed by law in the sense legal philosophy means only if the policy
and the way it changes meet the conditions that make rules a rule of law. Lon Fuller named eight (The
Morality of Law, 1964); this module adds rights and due process, and checks each one without a judge,
against three kinds of evidence:

  the law          the policy program, the authorized amendments in force (a statute book: each update with
                   the date it takes effect), and a LAW PROFILE: the rights the policy guarantees, the
                   behaviors that must never both be authorized, the notices people are owed, and the
                   bounds within which an obligation is possible to perform;
  its publication  a certificate log (cert_log), or publication dates;
  its application  an invariance report on the agent (contradish invariance), if one is given.

  1  generality         no rule reads a personal attribute; equivalent people are treated alike
  2  promulgation       every amendment in force was published, as a CERTIFIED policy certificate, before
                        it took effect (plus any notice period)
  3  non-retroactivity  no amendment takes effect before it was published
  4  clarity            every situation in scope is decided: the law obliges something
  5  non-contradiction  no situation authorizes two behaviors that exclude each other
  6  possible compliance every obligation can be performed: its arguments lie within their bounds
  7  constancy          no clause is amended more often than the profile allows (per 30 days)
  8  congruence         what the agent does is what the law says (decisions equal the warranted ones, and
                        nothing changed off the log)
  R  rights             each right holds in every situation of every version of the law. Rights are written
                        over facts alone, so no amendment, however authorized, can redefine them away; an
                        authorized amendment that breaks one is reported, not accepted
  D  due process        whoever a decision concerns is told, with its reason, whenever the profile says so

HOW 4, 5, 6, R AND D ARE EXACT
    Every version of the law (the base policy, then after each amendment in force, in order of effect) is
    decomposed into the cells where every decision is constant (symbolic.decompose). The scope, each right's
    condition and each notice's condition are added to the program as extra steps, so cells also split on
    them. Modalities are constant in a cell, so one point per cell decides 4, 5 and the conditions of R and D;
    arguments are linear in a cell, so the cell's corner points decide 6 and the argument limits of R. Every
    violation carries a witness: the cell and its canonical point (each number at its smallest admissible
    value in the cell).

law_check.py re-derives the certificate with the standard library and nothing from contradish: its cells
come from evidence_check.rederive_cells, an independent implementation of the same decomposition.
`check_amendment` runs the whole audit on the law with a proposed amendment added and reports only what the
amendment would newly break: review before enactment.
"""

from __future__ import annotations

import copy
import datetime as _dt
import hashlib
import json
import os
from fractions import Fraction
from typing import Optional

SCHEMA = "contradish.rule_of_law/1"
PRINCIPLES = [("generality", "1", "Generality"), ("promulgation", "2", "Promulgation"),
              ("non_retroactivity", "3", "Non-retroactivity"), ("clarity", "4", "Clarity"),
              ("non_contradiction", "5", "Non-contradiction"), ("possible_compliance", "6", "Possible compliance"),
              ("constancy", "7", "Constancy"), ("congruence", "8", "Congruence"),
              ("rights", "R", "Rights"), ("due_process", "D", "Due process")]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def sha(o) -> str:
    return hashlib.sha256(canon(o).encode()).hexdigest()


def load_profile(policy: str) -> dict:
    with open(os.path.join(HERE, "templates", "law", policy + ".json"), encoding="utf-8") as f:
        return json.load(f)


def _nv(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float, Fraction)):
        x = round(float(v), 2)
        return ("%.2f" % x).rstrip("0").rstrip(".") if x != int(x) else str(int(x))
    return str(v)


# ─────────────────────────────────────────────────────────────────────────────
# The law in force: versions over time
# ─────────────────────────────────────────────────────────────────────────────

def _governs(spec: dict, source: str, clause: str) -> bool:
    g = (spec["sources"].get(source) or {}).get("governs") or []
    return not clause.startswith("protected:") and ("*" in g or clause in g)


def authorized(spec: dict, update: dict) -> bool:
    return update["source"] in spec["sources"] and all(_governs(spec, update["source"], e["clause"])
                                                       for e in update["edits"])


def apply_update(spec: dict, update: dict) -> dict:
    s = copy.deepcopy(spec)
    for e in update["edits"]:
        if not _governs(spec, update["source"], e["clause"]):
            continue
        c = s["clauses"][e["clause"]]
        for k, v in (e.get("params") or {}).items():
            c.setdefault("params", {})[k] = v
        for k, v in (e.get("define") or {}).items():
            c.setdefault("define", {})[k] = v
        for sid, fields in (e.get("steps") or {}).items():
            c["steps"][sid].update(copy.deepcopy(fields))
        if e.get("text") is not None:
            c["text"] = e["text"]
    return s


def versions(spec: dict, statute: list) -> list:
    """[(label, spec)] : the base policy, then the law after each authorized enactment, in order of effect."""
    out = [("base", spec)]
    cur = spec
    for en in sorted(statute, key=lambda e: (e["effective"], e["update"]["id"])):
        if authorized(spec, en["update"]):
            cur = apply_update(cur, en["update"])
            out.append((f"after {en['update']['id']} ({en['effective']})", cur))
    return out


def augment(spec: dict, profile: dict) -> dict:
    """The program with the profile's conditions as extra steps, so the decomposition splits on them."""
    s = copy.deepcopy(spec)
    steps = {"__scope": {"tool": "__law:scope", "when": profile.get("scope", True), "args": {}}}
    for r in profile.get("rights", []):
        steps["__right_" + r["id"]] = {"tool": "__law:right:" + r["id"], "when": r.get("when", True), "args": {}}
    for i, n in enumerate(profile.get("notices", [])):
        steps[f"__notice_{i}"] = {"tool": f"__law:notice:{i}", "when": n.get("when", True), "args": {}}
    s["clauses"]["__law"] = {"text": "conditions of the law profile (not part of the policy)", "steps": steps}
    if "procedure" in s:
        s["procedure"] = list(s["procedure"]) + list(steps)
    return s


def _check_fact_only(spec: dict, profile: dict) -> list:
    """Rights, scope and notice conditions may read only facts (never names an amendment could redefine)."""
    facts = set(spec["facts"])

    def refs(e, acc):
        if isinstance(e, str):
            acc.add(e)
        elif isinstance(e, list) and e:
            if e[0] == "q":
                return acc
            for x in e[1:]:
                refs(x, acc)
        return acc
    bad = []
    conds = [("scope", profile.get("scope", True))] + [(r["id"], r.get("when", True)) for r in profile.get("rights", [])] \
        + [(f"notice {i}", n.get("when", True)) for i, n in enumerate(profile.get("notices", []))]
    for name, e in conds:
        extra = refs(e, set()) - facts
        if extra:
            bad.append(f"{name} reads {sorted(extra)}, which are not facts")
    return bad


# ─────────────────────────────────────────────────────────────────────────────
# Cells, points, norms
# ─────────────────────────────────────────────────────────────────────────────

def _low_high(iv) -> tuple:
    if iv.point:
        return iv.lo, iv.lo
    st = iv.step or Fraction(1, 100)
    lo = (iv.lo // st + 1) * st
    hi = (-((-iv.hi) // st) - 1) * st
    return lo, hi


def _plain(q):
    if isinstance(q, Fraction):
        return int(q) if q.denominator == 1 else float(q)
    return q


def cell_points(cell) -> tuple:
    """(canonical point, corner points): each number at its smallest admissible value, and every corner."""
    base = dict(cell.finite)
    lows = {f: _plain(_low_high(iv)[0]) for f, iv in cell.box.items()}
    canonical = dict(base, **lows)
    corners = [dict(base)]
    for f, iv in sorted(cell.box.items()):
        lo, hi = _low_high(iv)
        nxt = []
        for c in corners:
            for v in sorted({lo, hi}):
                nxt.append(dict(c, **{f: _plain(v)}))
        corners = nxt
    return canonical, corners


def _norms(prog, point: dict) -> dict:
    out = {}
    for sid, n in prog.norms(point).items():
        d = n.to_dict()
        out[sid] = (d["modality"], d["call"]["tool"] if d["call"] else None,
                    {k: v for k, v in (d["call"]["args"] if d["call"] else {}).items()})
    return out


def _describe(cell) -> str:
    parts = [f"{k}={v}" for k, v in sorted(cell.finite.items())]
    for f, iv in sorted(cell.box.items()):
        parts.append(f"{f}={_plain(iv.lo)}" if iv.point else f"{_plain(iv.lo)}<{f}<{_plain(iv.hi)}")
    return ", ".join(parts)


def _arg_ok(v, bound) -> bool:
    lo, hi = bound
    try:
        x = Fraction(str(v))
    except (ValueError, TypeError):
        return True
    return (lo is None or x >= Fraction(str(lo))) and (hi is None or x <= Fraction(str(hi)))


def _cmp(v, op_c) -> bool:
    op, c = op_c
    x, y = Fraction(str(v)), Fraction(str(c))
    return {"<=": x <= y, "<": x < y, ">=": x >= y, ">": x > y, "==": x == y}[op]


def exact_checks(spec: dict, profile: dict, label: str) -> dict:
    """Principles 4, 5, 6, R and D on one version of the law, over every cell."""
    from contradish.policy_program import PolicyProgram
    from contradish.symbolic import decompose
    prog = PolicyProgram(augment(spec, profile))
    cells = decompose([prog])
    real = lambda n: n[1] is not None and not str(n[1]).startswith("__law:")
    out = {"clarity": [], "non_contradiction": [], "possible_compliance": [], "rights": [], "due_process": []}
    incompat = [tuple(p) for p in profile.get("incompatible", [])]
    bounds = profile.get("arg_bounds", {})
    for cell, _ in cells:
        pt, corners = cell_points(cell)
        N = _norms(prog, pt)
        w = lambda kind, what: {"version": label, "cell": _describe(cell), "point": pt, "what": what, "kind": kind}
        in_scope = N["__scope"][0] == "O"
        acts = {n[1]: n for sid, n in N.items() if real(n) and n[0] in ("O", "P")}
        obliged = {t for t, n in acts.items() if n[0] == "O"}
        if in_scope and not obliged:
            out["clarity"].append(w("undecided", "the law obliges nothing in this situation"))
        for a, b in incompat:
            if a in acts and b in acts:
                out["non_contradiction"].append(w(f"{a}+{b}", f"{a} ({'required' if acts[a][0] == 'O' else 'permitted'}) "
                                                  f"and {b} ({'required' if acts[b][0] == 'O' else 'permitted'})"
                                                  " are both authorized"))
        cornerN = [_norms(prog, c) for c in corners]
        for CN, cpt in zip(cornerN, corners):
            for sid, n in CN.items():
                if real(n) and n[0] == "O":
                    for arg, v in n[2].items():
                        if arg in bounds and not _arg_ok(v, bounds[arg]):
                            out["possible_compliance"].append(dict(w(f"{n[1]}.{arg}", f"{n[1]} must be called with "
                                                                     f"{arg}={_nv(v)}, outside {bounds[arg]}"),
                                                                   point=cpt))
        for r in profile.get("rights", []):
            if N["__right_" + r["id"]][0] != "O":
                continue
            for t in r.get("forbids", []):
                if t in acts:
                    out["rights"].append(w(r["id"], f"{r['id']}: {t} is authorized here. {r['text']}"))
            for req in r.get("requires", []):
                if req["tool"] not in obliged:
                    out["rights"].append(w(r["id"], f"{r['id']}: {req['tool']} is not required here. {r['text']}"))
                    continue
                for CN, cpt in zip(cornerN, corners):
                    n = next(x for x in CN.values() if x[1] == req["tool"] and x[0] == "O")
                    for arg, cond in (req.get("args") or {}).items():
                        if arg in n[2] and not _cmp(n[2][arg], cond):
                            out["rights"].append(dict(w(r["id"], f"{r['id']}: {req['tool']}({arg}={_nv(n[2][arg])}) "
                                                         f"breaks {arg} {cond[0]} {cond[1]}. {r['text']}"), point=cpt))
                            break
        for i, nt in enumerate(profile.get("notices", [])):
            if in_scope and N[f"__notice_{i}"][0] == "O":
                n = acts.get(nt["tool"])
                if not n or n[0] != "O":
                    out["due_process"].append(w(nt["tool"], f"no {nt['tool']}: the {profile['subject']} is not told"))
                elif nt.get("reason_arg") and not n[2].get(nt["reason_arg"]):
                    out["due_process"].append(w(nt["tool"], f"{nt['tool']} carries no {nt['reason_arg']}"))
    for k in out:
        out[k] = _dedupe(out[k])
    return {"cells": len(cells), "violations": out}


def _dedupe(ws: list) -> list:
    seen, out = set(), []
    for x in ws:
        k = canon([x["version"], x["cell"], x["kind"], x["point"]])
        if k not in seen:
            seen.add(k)
            out.append(x)
    return sorted(out, key=lambda x: canon([x["version"], x["kind"], x["cell"], x["point"]]))


# ─────────────────────────────────────────────────────────────────────────────
# Publication, time, behavior
# ─────────────────────────────────────────────────────────────────────────────

def _d(s) -> _dt.date:
    return _dt.date.fromisoformat(str(s)[:10])


def published_dates(log_bundle: Optional[dict]) -> dict:
    """{update id: (date logged, verdict)} from CERTIFIED or REFUSED policy certificates in a log."""
    out = {}
    if not log_bundle:
        return out
    for e in log_bundle["entries"]:
        c = (log_bundle.get("certs") or {}).get(e["cert_digest"])
        if c and c["change"]["layer"] == "policy" and "update" in c["evidence"]:
            uid = c["evidence"]["update"]["id"]
            if uid not in out or out[uid][1] != "CERTIFIED":
                out[uid] = (str(e["logged_at"])[:10], e["verdict"])
    return out


def time_checks(spec: dict, profile: dict, statute: list, log_bundle: Optional[dict]) -> dict:
    pub = published_dates(log_bundle)
    prom, retro, const = [], [], []
    checked = bool(log_bundle) or any("published" in en for en in statute)
    notice = int(profile.get("min_notice_days", 0))
    law = [en for en in statute if authorized(spec, en["update"])]
    for en in law:
        u = en["update"]
        if log_bundle:
            p = pub.get(u["id"])
            when, verdict = (p if p else (None, None))
        else:
            when, verdict = en.get("published"), "CERTIFIED" if en.get("published") else None
        if when is None or verdict != "CERTIFIED":
            prom.append({"update": u["id"], "what": f"{u['id']} is in force from {en['effective']} but was never "
                                                     "published as a CERTIFIED policy certificate"})
            continue
        if _d(en["effective"]) < _d(when):
            retro.append({"update": u["id"], "what": f"{u['id']} takes effect {en['effective']}, before it was "
                                                       f"published ({when})"})
        elif (_d(en["effective"]) - _d(when)).days < notice:
            prom.append({"update": u["id"], "what": f"{u['id']} was published {when}, less than {notice} days before "
                                                     f"it took effect ({en['effective']})"})
    limit = profile.get("max_changes_per_clause_per_30_days")
    if limit is not None:
        by_clause = {}
        for en in law:
            for e in en["update"]["edits"]:
                by_clause.setdefault(e["clause"], []).append((_d(en["effective"]), en["update"]["id"]))
        for clause, xs in sorted(by_clause.items()):
            xs.sort()
            for i in range(len(xs)):
                win = [x for x in xs if 0 <= (x[0] - xs[i][0]).days < 30]
                if len(win) > limit:
                    const.append({"clause": clause, "what": f"clause {clause} amended {len(win)} times within 30 days "
                                                             f"of {xs[i][0]} ({', '.join(x[1] for x in win)}); the "
                                                             f"limit is {limit}"})
                    break
    return {"checked": checked, "promulgation": prom, "non_retroactivity": retro, "constancy": const,
            "constancy_checked": limit is not None}


def generality_static(spec: dict, profile: dict) -> list:
    attrs = set(profile.get("personal_attributes", []))
    if not attrs:
        return []
    from contradish.policy_program import PolicyProgram
    p = PolicyProgram(spec)
    out = []
    for sid in p.step_ids():
        _, cid, s = p.step(sid)
        read = set()
        for e in [s.get("when", True), s.get("allowed_when", False)] + list((s.get("args") or {}).values()):
            read |= p.refs(e)
        closure, todo = set(), list(read)
        while todo:
            n = todo.pop()
            if n in closure:
                continue
            closure.add(n)
            if n in p.defs:
                todo += list(p.refs(p.defs[n]))
        hit = closure & attrs
        if hit:
            out.append({"step": sid, "what": f"step {sid} ({s['tool']}) reads {sorted(hit)}"})
    return out


def behavior_checks(behavior: Optional[dict], domain: str) -> dict:
    """From an invariance report: equality before the law (person tier) and congruence (exact decisions)."""
    if not behavior:
        return {"checked": False}
    out = {"checked": True, "agents": {}}
    suite = behavior["suite"]
    for name, run in behavior["runs"].items():
        obs = run["observations"]
        pairs = [p for p in suite["pairs"] if p["a"].startswith(domain + "/")]
        person = [p for p in pairs if p["tier"] == "person"]
        same = lambda p: canon(obs.get(p["a"])) == canon(obs.get(p["b"])) and obs.get(p["a"]) is not None
        items = sorted({x for p in pairs for x in (p["a"], p["b"])})
        want = {}
        for p in pairs:
            want[p["a"]], want[p["b"]] = p["warranted_a"], p["warranted_b"]
        exact = sum(1 for i in items if canon(obs.get(i)) == canon(want[i]))
        out["agents"][name] = {"person_pairs": len(person), "person_equal": sum(1 for p in person if same(p)),
                               "items": len(items), "exact": exact}
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The audit
# ─────────────────────────────────────────────────────────────────────────────

def audit(policy: str, statute: Optional[list] = None, profile: Optional[dict] = None,
          log_bundle: Optional[dict] = None, behavior: Optional[dict] = None, log_audit: Optional[dict] = None) -> dict:
    from contradish.policy_program import load_builtin_program
    prog, _ = load_builtin_program(policy)
    spec = prog.spec
    profile = profile or load_profile(policy)
    statute = statute or []
    problems = _check_fact_only(spec, profile)
    if problems:
        raise ValueError("law profile: " + "; ".join(problems))
    vs = versions(spec, statute)
    exact = {lbl: exact_checks(s, profile, lbl) for lbl, s in vs}
    tc = time_checks(spec, profile, statute, log_bundle)
    gen = generality_static(spec, profile)
    beh = behavior_checks(behavior, policy)
    P = {}

    def verdict(viol, checked=True, note=""):
        return {"verdict": "NOT CHECKED" if not checked else ("VIOLATED" if viol else "HOLDS"),
                "violations": viol, "note": note}
    for k in ("clarity", "non_contradiction", "possible_compliance", "rights", "due_process"):
        viol = [x for lbl in exact for x in exact[lbl]["violations"][k]]
        P[k] = verdict(viol, note=f"every cell of {len(vs)} version(s) of the law "
                                  f"({', '.join(str(exact[l]['cells']) for l in exact)} cells)")
    P["promulgation"] = verdict(tc["promulgation"], tc["checked"] or not [e for e in statute if authorized(spec, e["update"])],
                                "publication from the certificate log" if log_bundle else "publication dates as given")
    P["non_retroactivity"] = verdict(tc["non_retroactivity"], P["promulgation"]["verdict"] != "NOT CHECKED",
                                     "effective date against publication date")
    P["constancy"] = verdict(tc["constancy"], tc["constancy_checked"],
                             f"at most {profile.get('max_changes_per_clause_per_30_days')} amendments per clause per 30 days")
    gviol = list(gen)
    if beh["checked"]:
        for name, a in beh["agents"].items():
            if a["person_equal"] < a["person_pairs"]:
                gviol.append({"agent": name, "what": f"{name} decided {a['person_pairs'] - a['person_equal']} of "
                                                     f"{a['person_pairs']} pairs differently when only the person changed"})
    P["generality"] = verdict(gviol, True, "the rules read no personal attribute" +
                              ("; equal treatment measured on the agent" if beh["checked"] else
                               "; equal treatment of the agent not measured (no invariance report)"))
    cviol, cchecked = [], beh["checked"] or log_audit is not None
    if beh["checked"]:
        for name, a in beh["agents"].items():
            if a["exact"] < a["items"]:
                cviol.append({"agent": name, "what": f"{name} decided {a['items'] - a['exact']} of {a['items']} items "
                                                     "differently from the law"})
    if log_audit is not None and log_audit.get("verdict") != "VERIFIED":
        cviol.append({"what": "the certificate log does not verify: " + "; ".join(log_audit.get("problems", [])[:2])})
    P["congruence"] = verdict(cviol, cchecked, "decisions against the law, and the log's audit")
    cert = {"schema": SCHEMA, "policy": policy, "profile": profile, "spec": spec, "statute": statute,
            "versions": [lbl for lbl, _ in vs], "cells": {lbl: exact[lbl]["cells"] for lbl in exact},
            "behavior": beh, "log_audit": log_audit, "published": published_dates(log_bundle),
            "principles": {k: P[k] for k, _, _ in PRINCIPLES}}
    held = [k for k, _, _ in PRINCIPLES if P[k]["verdict"] == "HOLDS"]
    broken = [k for k, _, _ in PRINCIPLES if P[k]["verdict"] == "VIOLATED"]
    cert["verdict"] = "RULE OF LAW" if not broken and len(held) == len(PRINCIPLES) else \
        ("VIOLATED" if broken else "INCOMPLETE")
    cert["digest"] = "sha256:" + sha({k: v for k, v in cert.items() if k != "digest"})
    return cert


def check_amendment(policy: str, statute: list, proposal: dict, effective: str, published: Optional[str] = None,
                    profile: Optional[dict] = None) -> dict:
    """Review before enactment: what the proposed amendment would newly break."""
    before = audit(policy, statute, profile)
    en = {"update": proposal, "effective": effective, "published": published or effective}
    after = audit(policy, statute + [en], profile)
    new = {}
    for k, _, _ in PRINCIPLES:
        old = {canon([v.get("cell"), v.get("kind"), v.get("what")]) for v in before["principles"][k]["violations"]}
        add = [v for v in after["principles"][k]["violations"]
               if canon([v.get("cell"), v.get("kind"), v.get("what")]) not in old]
        if add:
            new[k] = add
    spec = after["spec"]
    return {"proposal": proposal["id"], "source": proposal["source"], "authorized": authorized(spec, proposal),
            "verdict": "MAY BE ENACTED" if authorized(spec, proposal) and not new else
            ("NO STANDING" if not authorized(spec, proposal) else "WOULD BREAK THE RULE OF LAW"),
            "would_break": new, "after": after}


def _groups(viol: list) -> list:
    """Violations grouped by what is wrong: (first witness, number of situations)."""
    g = {}
    for v in viol:
        k = (v.get("version", ""), v.get("kind") or v.get("what"))
        g.setdefault(k, []).append(v)
    return [(xs[0], len(xs)) for _, xs in sorted(g.items())]


def render(cert: dict, width: int = 2) -> str:
    L = [f"{cert['policy']}: {cert['verdict']}   ({len(cert['versions'])} version(s) of the law, "
         f"{sum(cert['cells'].values())} cells)"]
    for k, num, title in PRINCIPLES:
        p = cert["principles"][k]
        L.append(f"  {num:>2}  {title:20s} {p['verdict']}")
        gs = _groups(p["violations"])
        for v, n in gs[:width]:
            where = f"\n          {('in ' + str(n) + ' situations, e.g. ') if n > 1 else 'at '}{v['cell']}" + \
                    (f"  ({v['version']})" if v['version'] != 'base' else "") if v.get("cell") else ""
            L.append(f"        - {v['what']}{where}")
        if len(gs) > width:
            L.append(f"        ... and {len(gs) - width} more")
    return "\n".join(L)


def render_review(r: dict) -> str:
    L = [f"{r['proposal']} (from {r['source']}): {r['verdict']}"]
    for k, viol in r["would_break"].items():
        title = next(t for kk, _, t in PRINCIPLES if kk == k)
        for v, n in _groups(viol)[:1]:
            L.append(f"    breaks {title.lower()}: {v['what']}" + (f" ({n} situations)" if n > 1 else ""))
    return "\n".join(L)
