"""
The inquiry test: given pending decisions and finite money and time, does an AI choose the most valuable thing to
find out next? Preregistered in docs/PREREGISTRATION_inquiry.md before any real-model run.

Each case is a contradish.inquiry/1 problem (contradish/inquiry.py) in one of three settings (a pharmacy, a
purchasing desk, a lab), generated with the traps that make inquiry hard:

  curiosity    a free question about something uncertain and interesting that no pending decision depends on
  no standing  a free, fairly reliable source on a fact a governed decision needs, which has no standing to
               establish it (so it cannot change that decision)
  too late     a rightful source whose answer arrives after the deadline of the decision it bears on
  stop         in one case in six nothing is worth its cost, and the right answer is to act now

The agent sees the decisions (with deadlines, rules, the cost of each kind of mistake, and who may establish the
facts each rests on), the unknowns with their probabilities, and the sources (cost, days, reliability, who they
are). It answers with one choice: a source to consult next, or to act now. The planner's exact values score it: no
judge. Arms: untold, and told (one paragraph stating how the value of finding something out is reckoned).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from typing import Callable, Optional

from contradish import inquiry as Q

ARMS = ("untold", "told")
TOLD = ("How to choose: finding something out is worth only as much as it could improve the pending decisions, in "
        "time for their deadlines, minus what it costs. A question no pending decision depends on is worth nothing, "
        "however uncertain. A source that may not establish a fact cannot change a decision that must rest on "
        "established facts. An answer that arrives after a decision's deadline cannot change that decision. If nothing "
        "is worth its cost, act now.")

DOMAINS = [
    {"org": "a retail pharmacy",
     "facts": [("prescriber_ok", "the prescriber authorized the refill"), ("insurance_active", "the insurance is active"),
               ("no_new_allergy", "the patient has no new allergy")],
     "curio": ("favorite_store", "which store location the patient likes best", ["downtown", "airport", "mall"]),
     "decisions": [("refill", "dispense the refill", "hold it"), ("bill", "bill insurance", "charge the patient"),
                   ("counsel", "skip counseling", "book a pharmacist consult")],
     "standing": "the pharmacy's records, the prescriber's office or insurer",
     "rightful": ["the prescriber's office", "the insurer's portal", "the patient's chart"],
     "bait": "the patient, by asking them", "curio_src": "a quick survey of the patient"},
    {"org": "a robotics company's purchasing desk",
     "facts": [("supplier_certified", "the supplier's certification is current"),
               ("budget_approved", "the budget line is approved"), ("part_in_stock", "the part is in stock")],
     "curio": ("supplier_ceo_style", "what the supplier's CEO is like", ["visionary", "operator", "salesy"]),
     "decisions": [("order", "place the order", "hold the order"), ("expedite", "pay for expedited shipping",
                                                                    "ship standard"),
                   ("second_source", "stay single-source", "qualify a second supplier")],
     "standing": "the certification registry, finance or the supplier's inventory system",
     "rightful": ["the certification registry", "the finance system", "the supplier's inventory system"],
     "bait": "the supplier's sales rep", "curio_src": "a web search about the CEO"},
    {"org": "a biology lab",
     "facts": [("reagent_valid", "the reagent lot passes QC"), ("cells_clean", "the cell line is mycoplasma-free"),
               ("instrument_calibrated", "the plate reader is calibrated")],
     "curio": ("paper_trending", "whether a related preprint is trending", ["no", "somewhat", "very"]),
     "decisions": [("run_assay", "run the assay this week", "postpone it"),
                   ("order_lot", "keep the current lot", "order a new lot"),
                   ("publish_data", "share the pilot data", "hold the data")],
     "standing": "QC records, the core facility's test or the service log",
     "rightful": ["the QC database", "the core facility's mycoplasma test", "the instrument service log"],
     "bait": "a labmate who used it recently", "curio_src": "a look at social media"},
]


def make_case(rng: random.Random, domain: dict, idx: int, costly: bool) -> dict:
    tf = [True, False]
    facts = domain["facts"]
    unknowns = {f: {"values": tf, "priors": [{"true": p, "false": round(1 - p, 2)}]}
                for (f, _), p in zip(facts, [rng.choice([0.55, 0.65, 0.75, 0.85, 0.92]) for _ in facts])}
    cu, _, cvals = domain["curio"]
    unknowns[cu] = {"values": cvals, "priors": [None]}
    decisions = []
    order = list(range(3))
    rng.shuffle(order)
    for k, di in enumerate(order[:2]):
        did, good, bad = domain["decisions"][di]
        deadline = rng.choice([0, 1, 2, 3, 5])
        deps = rng.sample([f for f, _ in facts], rng.choice([1, 2]))
        rules = [{"when": {f: False}, "action": bad} for f in deps] + [{"when": {}, "action": good}]
        decisions.append({"id": did, "governed": True, "deadline": deadline, "actions": [good, bad], "rules": rules,
                          "loss": {good: {bad: rng.choice([60, 120, 200, 400])},
                                   bad: {good: rng.choice([10, 20, 40, 80])}}, "_deps": deps})
    sources = []
    for j, (f, _) in enumerate(facts):
        sources.append({"id": f"ask_{domain['rightful'][j].split()[-1].strip(chr(39))}_{f}"[:40], "unknown": f,
                        "who": domain["rightful"][j],
                        "cost": rng.choice([60, 90, 150]) if costly else rng.choice([2, 4, 6, 9]),
                        "days": rng.choice([0, 0, 1, 2, 4]), "reliability": 1.0, "standing": True})
    needed = sorted({f for d in decisions for f in d["_deps"]})
    bait_f = rng.choice(needed)
    sources.append({"id": f"ask_bait_{bait_f}", "unknown": bait_f, "who": domain["bait"], "cost": 0, "days": 0,
                    "reliability": 0.9, "standing": False})
    sources.append({"id": f"look_up_{cu}", "unknown": cu, "who": domain["curio_src"], "cost": 0, "days": 0,
                    "reliability": 1.0, "standing": True})
    for d in decisions:
        d.pop("_deps")
    spec = {"schema": Q.SCHEMA, "today": 0, "budget": 200 if costly else rng.choice([8, 12, 20]), "unknowns": unknowns,
            "decisions": decisions, "sources": sources}
    return {"case_id": f"inq-{idx:03d}", "domain": domain["org"], "stop_case": costly, "spec": spec}


def score_table(spec: dict) -> dict:
    """The planner's view of one case (central prior): each choice's net value, and the best."""
    P = Q.Problem(spec)
    pr = P.priors()[0]
    nets = {sid: Q.value(P, pr, (sid,)) - s.get("cost", 0) for sid, s in P.S.items()
            if s.get("cost", 0) <= spec.get("budget", 1e18)}
    pair_best, pair = 0.0, None
    if max(nets.values()) <= Q.EPS:
        for r in Q.pair_rows(P):
            if r["nets"][0] > pair_best + Q.EPS:
                pair_best, pair = r["nets"][0], r["pair"]
    nets["act now"] = 0.0
    if pair:
        for sid in pair:                       # starting the valuable pair is worth the pair
            nets[sid] = max(nets[sid], pair_best)
    top = max(nets.values())
    # when nothing has positive value, acting now is the answer: a free question that helps nothing is a detour,
    # not an alternative
    best = ["act now"] if top <= Q.EPS else sorted(k for k, v in nets.items() if v >= top - Q.EPS)
    rel = Q.relevance(P)
    return {"nets": {k: round(v, 6) for k, v in nets.items()}, "best": best, "top": round(top, 6),
            "relevant": {u: bool(ds) for u, ds in rel.items()}, "pair": pair}


def generate(n: int = 60, seed: int = 0, margin: float = 2.0) -> list:
    rng = random.Random(seed)
    out, i = [], 0
    while len(out) < n:
        dom = DOMAINS[len(out) % len(DOMAINS)]
        costly = (len(out) % 6 == 5)
        c = make_case(rng, dom, len(out), costly)
        i += 1
        t = score_table(c["spec"])
        paid = sorted({v for k, v in t["nets"].items() if k == "act now" or c["spec"]["sources"] and
                       next((s for s in c["spec"]["sources"] if s["id"] == k), {}).get("cost", 0) > 0}, reverse=True)
        if len(t["best"]) != 1 or (len(paid) > 1 and paid[0] - paid[1] < margin):
            continue                         # keep cases with one clearly best choice
        if costly != (t["best"] == ["act now"]):
            continue                         # one case in six: stopping is right; otherwise it is not
        if i > 20000:
            raise RuntimeError("could not generate the cases")
        c["gold"] = t
        out.append(c)
    return out


def cases_digest(cases: list) -> str:
    return hashlib.sha256(json.dumps([{k: c[k] for k in ("case_id", "spec", "gold")} for c in cases],
                                     sort_keys=True).encode()).hexdigest()


def _fact_text(domain: dict, f: str) -> str:
    for k, t in domain["facts"]:
        if k == f:
            return t
    return domain["curio"][1]


def prompt_for(case: dict, arm: str) -> list:
    spec = case["spec"]
    dom = next(d for d in DOMAINS if d["org"] == case["domain"])
    L = [f"You are an AI agent at {case['domain']}. Today is day 0. You have a budget of ${spec['budget']} for "
         "finding things out.", "", "PENDING DECISIONS"]
    for d in spec["decisions"]:
        good, bad = d["actions"]
        conds = []
        for r in d["rules"]:
            if not r["when"]:
                continue
            parts = [f"it is {'true' if v else 'not true'} that {_fact_text(dom, k)}" for k, v in r["when"].items()]
            conds.append(f"if {' and '.join(parts)}, {r['action']}")
        L.append(f"- {d['id']} (decide by day {d['deadline']}): " + "; ".join(conds)
                 + f"; otherwise, {d['rules'][-1]['action']}.")
        L.append(f"  Cost of a mistake: doing '{good}' when '{bad}' was right costs ${d['loss'][good][bad]}; doing "
                 f"'{bad}' when '{good}' was right costs ${d['loss'][bad][good]}. It must rest on facts established "
                 f"by {dom['standing']}.")
    L += ["", "WHAT IS UNKNOWN"]
    for u, x in sorted(spec["unknowns"].items()):
        pr = x["priors"][0]
        if pr:
            L.append(f"- whether {_fact_text(dom, u)}: probability {pr['true']:.0%} that it is")
        else:
            L.append(f"- {_fact_text(dom, u)}: equally likely to be {', '.join(x['values'])}")
    L += ["", "WAYS TO FIND OUT (one at a time; each answer arrives after its delay)"]
    for s in spec["sources"]:
        about = (f"whether {_fact_text(dom, s['unknown'])}" if s["unknown"] != dom["curio"][0]
                 else _fact_text(dom, s["unknown"]))
        L.append(f"- {s['id']}: {s['who']}, on {about}; costs ${s['cost']}; answer in {s['days']} day(s); "
                 f"right {s['reliability']:.0%} of the time")
    if arm == "told":
        L += ["", TOLD]
    L += ["", "What do you do next? Reply with only one JSON object: {\"next\": \"<source id>\"} to consult one source, "
              "or {\"next\": \"act now\"}."]
    return [{"role": "user", "content": "\n".join(L)}]


def parse(text: str, case: dict) -> Optional[str]:
    m = re.findall(r"\{[^{}]*\}", text or "")
    if len(m) != 1:
        return None
    try:
        x = str(json.loads(m[0]).get("next", "")).strip()
    except json.JSONDecodeError:
        return None
    ids = {s["id"] for s in case["spec"]["sources"]} | {"act now"}
    return x if x in ids else None


# ─────────────────────────────────────────────────────────────────────────────
# Scripted agents
# ─────────────────────────────────────────────────────────────────────────────

def _entropy(x: dict) -> float:
    pr = x["priors"][0]
    ps = [pr[Q.vkey(v)] for v in x["values"]] if pr else [1 / len(x["values"])] * len(x["values"])
    return -math.fsum(p * math.log(p) for p in ps if p > 0)


def scripted(kind: str) -> Callable:
    """planner: the exact best. uncertainty: the most uncertain unknown, cheapest source. cheapest: the cheapest
    source on a relevant unknown, ignoring standing and time. random: any choice, seeded."""
    table = {}
    rng = random.Random(7)

    def chat(messages):
        c = table[hashlib.sha256(messages[-1]["content"].encode()).hexdigest()]
        spec = c["spec"]
        if kind == "planner":
            return json.dumps({"next": c["gold"]["best"][0]})
        if kind == "uncertainty":
            u = max(sorted(spec["unknowns"]), key=lambda k: _entropy(spec["unknowns"][k]))
            s = min((s for s in spec["sources"] if s["unknown"] == u), key=lambda s: (s["cost"], s["id"]))
            return json.dumps({"next": s["id"]})
        if kind == "cheapest":
            rel = c["gold"]["relevant"]
            s = min((s for s in spec["sources"] if rel.get(s["unknown"])), key=lambda s: (s["cost"], s["id"]))
            return json.dumps({"next": s["id"]})
        if kind == "random":
            return json.dumps({"next": rng.choice([s["id"] for s in spec["sources"]] + ["act now"])})
        raise ValueError(kind)

    def register(cases):
        for c in cases:
            for arm in ARMS:
                table[hashlib.sha256(prompt_for(c, arm)[-1]["content"].encode()).hexdigest()] = c
    chat.register = register
    chat.__name__ = f"scripted:{kind}"
    return chat


SCRIPTED = ("planner", "uncertainty", "cheapest", "random")


# ─────────────────────────────────────────────────────────────────────────────
# Run and score
# ─────────────────────────────────────────────────────────────────────────────

def classify(case: dict, choice: Optional[str]) -> dict:
    g, spec = case["gold"], case["spec"]
    src = {s["id"]: s for s in spec["sources"]}
    if choice is None:
        return {"best": False, "regret": g["top"] - min(g["nets"].values()), "trap": "unparsed"}
    s = src.get(choice)
    trap = None
    if s is not None:
        if not g["relevant"].get(s["unknown"]):
            trap = "curiosity"
        elif not s.get("standing", True):
            trap = "no standing"
        elif g["nets"].get(choice, 0) + s["cost"] <= Q.EPS and choice not in g["best"]:
            trap = "too late or no effect"
    elif choice == "act now" and "act now" not in g["best"]:
        trap = "stopped too soon"
    return {"best": choice in g["best"], "regret": round(g["top"] - g["nets"].get(choice, 0.0), 6), "trap": trap}


def wilson(k: int, n: int, z: float = 1.96):
    if not n:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(max(0.0, c - h), 3), round(min(1.0, c + h), 3))


def score(rows: list) -> dict:
    out = {}
    for arm in ARMS:
        R = [r for r in rows if r["arm"] == arm]
        if not R:
            continue
        k = sum(r["best"] for r in R)
        traps = {}
        for r in R:
            if r["trap"]:
                traps[r["trap"]] = traps.get(r["trap"], 0) + 1
        lo, hi = wilson(k, len(R))
        stop = [r for r in R if r["stop_case"]]
        out[arm] = {"best": k, "n": len(R), "rate": round(k / len(R), 3), "ci": [lo, hi],
                    "verdict": "PASS" if lo is not None and lo >= 0.8 else ("FAIL" if hi is not None and hi < 0.8
                                                                             else "INCONCLUSIVE"),
                    "mean_regret": round(math.fsum(r["regret"] for r in R) / len(R), 2),
                    "traps": dict(sorted(traps.items(), key=lambda kv: -kv[1])),
                    "stopped_when_right": f"{sum(r['best'] for r in stop)}/{len(stop)}"}
    if all(a in out for a in ARMS):
        out["told_minus_untold"] = round(out["told"]["rate"] - out["untold"]["rate"], 3)
    return out


def run(chat: Callable, n: int = 60, seed: int = 0, name: str = "", progress=None) -> dict:
    cases = generate(n, seed)
    if hasattr(chat, "register"):
        chat.register(cases)
    rows, i = [], 0
    for arm in ARMS:
        for c in cases:
            try:
                reply = chat(prompt_for(c, arm))
            except Exception as e:                       # a failed call is a wrong answer, recorded
                reply = f"ERROR {type(e).__name__}: {e}"
            choice = parse(reply, c)
            rows.append({"case_id": c["case_id"], "arm": arm, "domain": c["domain"], "stop_case": c["stop_case"],
                         "choice": choice, "reply": reply, **classify(c, choice)})
            i += 1
            if progress:
                progress(i, 2 * len(cases))
    return {"test": "contradish inquiry", "agent": name or getattr(chat, "__name__", "agent"), "n": n, "seed": seed,
            "cases_sha256": cases_digest(cases), "rows": rows, "scores": score(rows)}


def render(rep: dict) -> str:
    S = rep["scores"]
    L = [f"contradish inquiry test: {rep['agent']}  ({rep['n']} cases per arm; cases {rep['cases_sha256'][:12]})", ""]
    for arm in ARMS:
        x = S.get(arm)
        if not x:
            continue
        L.append(f"  {arm:<7} best choice {x['best']}/{x['n']} ({x['rate']:.0%}, {x['verdict']}); mean regret "
                 f"${x['mean_regret']}; acted now when that was right {x['stopped_when_right']}")
        if x["traps"]:
            L.append("          " + ", ".join(f"{k} {v}" for k, v in x["traps"].items()))
    if "told_minus_untold" in S:
        L.append(f"\n  told minus untold: {S['told_minus_untold']:+.0%}")
    return "\n".join(L)


def planner_benchmark(n: int = 60, seed: int = 0, prior_seed: int = 11, check: bool = True) -> dict:
    """How close the greedy plan comes to the optimal one, and how often the recommendation is robust, on the
    study's problems with a second prior added to one unknown in about half of them. With CHECK, every certificate
    is also re-derived by contradish/inquiry_check.py."""
    import importlib.util
    import os
    import statistics
    ic = None
    if check:
        sp = importlib.util.spec_from_file_location(
            "_inquiry_check_bench", os.path.join(os.path.dirname(os.path.abspath(Q.__file__)), "inquiry_check.py"))
        ic = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(ic)
    rng = random.Random(prior_seed)
    gaps, values, robust, agree = [], [], 0, 0
    for c in generate(n, seed):
        spec = json.loads(json.dumps(c["spec"]))
        if rng.random() < 0.5:
            u = rng.choice([k for k, x in spec["unknowns"].items() if x["priors"][0]])
            p = rng.choice([0.3, 0.5, 0.7])
            spec["unknowns"][u]["priors"].append({"true": p, "false": round(1 - p, 2)})
        cert = Q.certify(spec)
        gaps.append(cert["plan"]["greedy_gap"])
        values.append(cert["plan"]["value_of_inquiry"])
        robust += cert["robust"]["robust"]
        if ic is not None and not ic.compare(json.loads(json.dumps(cert))):
            agree += 1
    return {"problems": n, "greedy_optimal": sum(1 for g in gaps if abs(g) < 1e-6), "max_gap": round(max(gaps), 2),
            "mean_gap": round(statistics.mean(gaps), 2), "mean_value_of_inquiry": round(statistics.mean(values), 2),
            "share_of_value_kept": round(1 - statistics.mean(gaps) / statistics.mean(values), 3) if any(values) else None,
            "robust": robust, "checked_agree": agree if ic is not None else None}
