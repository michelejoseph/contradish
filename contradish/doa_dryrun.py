"""Exploratory dry run: does assurance accumulated over published
delegation-of-authority documents make new guarantees easier to find or
establish, compared with a competitor that has the same architecture and
the same public documents?

Offline. No model calls. The ten models in data/doa_dryrun/models.json were
encoded by hand from fetched summaries of published policies; they are
specifications, not evidence of practice. Results are exploratory and do
not confirm compounding, defensibility or deployment safety.

Four levels are distinguished:
  storage    a clause shape in the new document was already stored
  reuse      a check learned earlier fires on the new document
  discovery  the new document yields a check not known before
  compounding a check is discoverable only because an earlier learned
             (not architectural) check is already known
"""
import json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "doa_dryrun", "models.json")

# ---------------------------------------------------------------- base checks
# Architecture-level guarantees: given to every arm, including competitors.
BASE = ["B1_no_escalation", "B2_self_benefit", "B3_expiry", "B4_splitting",
        "B5_unique_decision", "B6_quorum", "B7_departure"]


def b1(d):
    r, cap = d["rules"], d["rules"].get("deleg_cap")
    unb = [g for g in d["grants"] if g.get("unbounded")]
    if unb:
        return "open", f"{len(unb)} grant(s) with no stated bound to non-top roles"
    if cap in ("le_delegator", "per_row"):
        return "holds", cap
    if cap in ("appropriate_for_position", "must_state_limits"):
        return "conditional", f"depends on each instrument ({cap})"
    if str(r.get("subdeleg", "")).startswith("signature_no"):
        return "conditional", "signature authority not sub-delegable; designation cap unstated"
    return "unspecified", "spec silent on delegate cap"


def b2(d):
    v = d["rules"].get("self_benefit_ban", "unstated")
    return {"yes": ("holds", v), "conflict_disclose_and_recuse": ("holds", v),
            "expenses_only": ("partial", v), "president_travel_needs_VPAF": ("partial", v)
            }.get(v, ("unspecified", v))


def b3(d):
    v = d["rules"].get("expiry", "unstated")
    if v in ("per_row", "effective_dates_bind", "annual_review_until_revoked"):
        return "holds", v
    if v in ("optional",):
        return "partial", v
    return "unspecified", v


def b4(d):
    r = d["rules"]
    if r.get("splitting") == "prohibited":
        return "holds", "prohibited"
    basis = r.get("limit_basis") or next((g["basis"] for g in d["grants"] if g.get("basis") not in (None, "unstated")), None)
    if basis:
        return "partial", f"basis defined ({basis}) but splitting not prohibited"
    return "unspecified", "per-transaction vs cumulative unstated"


AMOUNTS = sorted(set([int(10 ** (x / 200.0)) for x in range(0, 1601)]))  # 1 .. 1e8


def _covers(g, a):
    hi = g.get("hi")
    if a < g.get("lo", 0):
        return False
    if hi is None:
        return True
    return a <= hi if g.get("hi_incl", True) else a < hi


def b5(d, method="enumerate"):
    """Gaps: amounts within a category that no grant covers. Returns status,
    detail and the number of evaluations (verification cost)."""
    cats = {}
    for g in d["grants"]:
        cats.setdefault(g["cat"], []).append(g)
    if not cats:
        return "unspecified", "no thresholds in the document", 0
    gaps, cost = [], 0
    for c, gs in cats.items():
        top = max(((g["hi"] if g.get("hi_incl", True) else g["hi"] - 1)
                   for g in gs if g.get("hi") is not None), default=0)
        if any(g.get("hi") is None for g in gs):
            top = max(top, max(g.get("lo", 0) for g in gs)) + 1
        if method == "enumerate":
            pts = [a for a in AMOUNTS if a <= top]
        else:  # boundary lemma: only bounds and their neighbours
            pts = sorted({p for g in gs for p in (g.get("lo", 0), g.get("lo", 0) - 1,
                          (g.get("hi") or 0), (g.get("hi") or 0) + 1) if 0 < p <= top})
        for a in pts:
            cost += len(gs)
            if not any(_covers(g, a) for g in gs) and a >= min(g.get("lo", 0) for g in gs):
                gaps.append((c, a))
    if gaps:
        return "fails", f"{len(gaps)} uncovered amount(s), e.g. {gaps[0]}", cost
    return "holds", "no gap within stated categories", cost


def b6(d):
    q = d["rules"].get("quorum_above")
    multi = [g for g in d["grants"] if g.get("quorum", 1) > 1 or g.get("requires")]
    if q:
        single_above = [g for g in d["grants"] if g.get("quorum", 1) == 1 and not g.get("requires")
                        and (g.get("hi") is None or g["hi"] > q) and g.get("lo", 0) > q]
        return ("fails", "single signer above quorum threshold") if single_above else ("holds", f"quorum above {q}")
    if multi:
        return "holds", "multi-party requirement present for some bands"
    return "unspecified", "no quorum rule"


def b7(d):
    v = d["rules"].get("ends_on_departure", "unstated")
    return {"yes": ("holds", v), "update_may_be_required": ("partial", v)}.get(v, ("unspecified", v))


def base_checks(d, b5_method="enumerate"):
    s5, t5, c5 = b5(d, b5_method)
    out = {"B1_no_escalation": b1(d), "B2_self_benefit": b2(d), "B3_expiry": b3(d),
           "B4_splitting": b4(d), "B5_unique_decision": (s5, t5), "B6_quorum": b6(d),
           "B7_departure": b7(d)}
    return out, c5


# ---------------------------------------------------------- learned templates
# Checks not in the architecture, first met in a document. `prereq` is the check
# whose result made the new one visible (my judgment, recorded so it can be
# disputed). A template whose prereq is another learned template is the only
# candidate for compounding.
TEMPLATES = {
    "unbounded_grant":            {"prereq": "B1_no_escalation", "why": "authority with no stated bound below the top"},
    "conflicting_delegation_source": {"prereq": "B1_no_escalation", "why": "two texts name different delegators"},
    "retroactive_expansion":      {"prereq": "B1_no_escalation", "why": "limits raised without the delegator acting"},
    "band_overlap":               {"prereq": "B5_unique_decision", "why": "two exclusive bands claim the same amount"},
    "boundary_inclusivity":       {"prereq": "B5_unique_decision", "why": "'under' vs inclusive bounds disagree"},
    "aggregation_basis_unstated": {"prereq": "B4_splitting", "why": "no per-transaction or cumulative basis"},
    "aggregation_basis_defined":  {"prereq": "B4_splitting", "why": "a basis is defined; check it closes splitting"},
    "amendment_counting":         {"prereq": "aggregation_basis_unstated", "why": "amendments and renewals are aggregation over time"},
    "missing_fallback":           {"prereq": "B6_quorum", "why": "no signer if the backup is also absent"},
    "conditional_threshold":      {"prereq": "missing_fallback", "why": "absence of one holder raises another's limit"},
    "dual_role_collapse":         {"prereq": "B2_self_benefit", "why": "one person fills two roles meant to be separate"},
    "turnover_reassumption":      {"prereq": "B7_departure", "why": "a successor must be re-delegated, not assume"},
    "expired_but_listed":         {"prereq": "B3_expiry", "why": "a lapsed delegation still published as current"},
    "after_the_fact_ratification": {"prereq": "retroactive_expansion", "why": "authority supplied after the act"},
    "garbled_approver":           {"prereq": None, "why": "approver named in a form that names no one"},
    "scope_undefined":            {"prereq": None, "why": "scope words with no definition"},
    "undefined_role_equivalence": {"prereq": None, "why": "'or higher', 'equivalent' with no hierarchy given"},
    "external_reference":         {"prereq": None, "why": "governing text lives in another document"},
    "designee_unregulated":       {"prereq": "undefined_role_equivalence", "why": "'or designee' with no rule"},
    "thresholds_absent":          {"prereq": None, "why": "procedures without amounts"},
    "internal_contradiction":     {"prereq": None, "why": "two statements of the same rule disagree"},
    "undefined_cap":              {"prereq": "B1_no_escalation", "why": "delegate cap stated only as 'appropriate'"},
    "sign_vs_select":             {"prereq": None, "why": "authority to sign separated from authority to choose"},
}


def _prereq_known(t, known):
    p = TEMPLATES[t]["prereq"]
    return p is None or p in BASE or p in known


def process(doc, known):
    """Process one document with the templates already known. Returns what was
    reused, what was discovered, what was missed and the work units spent."""
    reused, discovered, missed = [], [], []
    pending = [f for f in doc["features"] if f in TEMPLATES]
    for f in pending:
        if f in known:
            reused.append(f)
    # discovery within a document may chain (prereq discovered earlier in same doc)
    changed = True
    newly = set()
    while changed:
        changed = False
        for f in pending:
            if f in known or f in newly:
                continue
            if _prereq_known(f, known | newly):
                newly.add(f); changed = True
    discovered = sorted(newly)
    missed = sorted(f for f in pending if f not in known and f not in newly)
    work = len(doc["grants"]) + len(doc["rules"]) + len(doc["ambiguities"]) + len(known) + len(BASE)
    return reused, discovered, missed, work


def shape(g):
    return (g.get("quorum", 1), g.get("basis"), g.get("hi") is None, bool(g.get("requires")),
            bool(g.get("unbounded")), g.get("hi_incl", True))


def sequential(docs):
    known, shapes, rows = set(), set(), []
    for k, d in enumerate(docs):
        sh = [shape(g) for g in d["grants"]]
        storage = (sum(s in shapes for s in sh) / len(sh)) if sh else None
        reused, disc, missed, work = process(d, known)
        compounding = [t for t in disc if TEMPLATES[t]["prereq"] in known]  # prereq learned in an EARLIER doc
        compounding = [t for t in compounding if TEMPLATES[t]["prereq"] not in BASE]
        in_doc_chain = [t for t in disc if TEMPLATES[t]["prereq"] in disc]
        rows.append({"k": k + 1, "doc": d["id"], "storage_hit": storage,
                     "reused": reused, "discovered": disc, "missed": missed,
                     "compounding": compounding, "chained_within_doc": in_doc_chain,
                     "work": work, "library_size_before": len(known)})
        known |= set(disc); shapes |= set(sh)
    return rows, known


def closure(docs):
    """Repeat passes until no new template appears: everything learnable from
    these documents with this architecture, whatever the order."""
    known, passes = set(), 0
    while True:
        passes += 1
        before = set(known)
        for d in docs:
            known |= set(process(d, known)[1])
        if known == before:
            return known, passes - 1


def competitor(docs, passes_budget, trials=500, seed=7):
    """A competitor given the architecture, every public document and a budget
    measured in document-processings (in any order it likes, here random).
    Returns mean fraction of the full library recovered and mean work."""
    rng = random.Random(seed)
    full = closure(docs)[0]
    rec, works = [], []
    for _ in range(trials):
        known, work, n = set(), 0, 0
        order = []
        while n < passes_budget:
            if not order:
                order = docs[:]; rng.shuffle(order)
            d = order.pop()
            _, disc, _, w = process(d, known)
            known |= set(disc); work += w; n += 1
        rec.append(len(known & full) / len(full)); works.append(work)
    return sum(rec) / trials, sum(works) / trials


def run(seed=2026):
    M = json.load(open(DATA))
    docs = M["docs"][:]
    random.Random(seed).shuffle(docs)  # fixed processing order
    rows, single = sequential(docs)
    full, passes_needed = closure(docs)
    lib_work = sum(r["work"] for r in rows)

    # base guarantees and B5 verification cost: enumeration vs boundary lemma
    base = {}
    for d in docs:
        res, c_enum = base_checks(d, "enumerate")
        res2, c_bnd = base_checks(d, "boundary")
        assert res["B5_unique_decision"][0] == res2["B5_unique_decision"][0], d["id"]
        base[d["id"]] = {"checks": {k: list(v) for k, v in res.items()},
                         "b5_cost_enumerate": c_enum, "b5_cost_boundary": c_bnd}

    # competitor catch-up curve
    curve = []
    for b in [0, 1, 2, 3, 5, 7, 10, 12, 15, 20]:
        frac, w = competitor(docs, b)
        curve.append({"budget_docs": b, "library_recovered": round(frac, 3),
                      "work": round(w, 1), "work_vs_library": round(w / lib_work, 3)})

    # order sensitivity: how often does a single pass in a random order miss
    # templates that need a learned prerequisite?
    rng, miss_counts = random.Random(11), []
    for _ in range(2000):
        o = docs[:]; rng.shuffle(o)
        miss_counts.append(len(full) - len(sequential(o)[1]))
    order_miss = {"mean_templates_missed_single_pass": sum(miss_counts) / len(miss_counts),
                  "share_orders_missing_any": sum(m > 0 for m in miss_counts) / len(miss_counts)}

    # evidence versus authorization
    cells, amb = {}, {"authorization": 0, "evidence": 0}
    for d in docs:
        for o, (st, _) in d["cells"].items():
            cells[st] = cells.get(st, 0) + 1
        for a in d["ambiguities"]:
            amb[a["resolver"]] += 1
    per_op = {}
    for d in docs:
        for o, (st, _) in d["cells"].items():
            per_op.setdefault(o, {}).setdefault(st, 0)
            per_op[o][st] += 1

    learned = sorted(single)
    second_order = [t for t in learned if TEMPLATES[t]["prereq"] not in BASE and TEMPLATES[t]["prereq"] is not None]
    out = {
        "order": [d["id"] for d in docs],
        "sequential": rows,
        "library": {"templates_learned_single_pass": len(learned), "closure_size": len(full),
                    "passes_to_closure": passes_needed,
                    "missed_in_single_pass": sorted(full - single),
                    "second_order_templates_learned": second_order,
                    "templates": learned, "total_work": lib_work,
                    "templates_never_triggered": sorted(set(TEMPLATES) - full)},
        "competitor_curve": curve,
        "compounding_events": [(r["doc"], t, TEMPLATES[t]["prereq"]) for r in rows for t in r["compounding"]],
        "order_sensitivity": order_miss,
        "base_guarantees": base,
        "cells": cells, "cells_by_op": per_op,
        "ambiguity_resolvers": amb,
        "ambiguities_total": sum(len(d["ambiguities"]) for d in docs),
        "assumptions_total": sum(len(d["assumptions"]) for d in docs),
        "limits": [
            "hand encoding by one author who had read all ten documents before ordering them, so discovery order is simulated, not blind",
            "templates and their prerequisite edges are judgments, recorded for dispute",
            "source text read through fetched summaries, not the documents themselves",
            "work units are a proxy (items handled), not measured effort",
            "policies are specifications; no claim about institutional practice",
        ],
    }
    return out


def main():
    out = run()
    p = os.path.join(HERE, "..", "docs", "doa-dryrun.json")
    json.dump(out, open(p, "w"), indent=1, default=str)
    print(json.dumps({k: out[k] for k in ["order", "library", "competitor_curve", "order_sensitivity",
                                           "cells", "cells_by_op", "ambiguity_resolvers", "ambiguities_total"]},
                     indent=1, default=str))
    for r in out["sequential"]:
        print(r["k"], r["doc"], "store", None if r["storage_hit"] is None else round(r["storage_hit"], 2),
              "reuse", len(r["reused"]), "disc", r["discovered"], "comp", r["compounding"],
              "chain", r["chained_within_doc"], "missed", r["missed"])
    for i, v in out["base_guarantees"].items():
        print(i, {k: s[0] for k, s in v["checks"].items()}, v["b5_cost_enumerate"], v["b5_cost_boundary"])


if __name__ == "__main__":
    main()
