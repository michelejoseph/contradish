"""
contradish/structure.py -- can the vulnerability of a meaning to transformation be predicted prospectively from its
carrier structure, its dependency relationships, its redundancy and its relevance to the transformation's purpose,
without any prior measurement of that meaning's loss? (docs/STRUCTURE.md, docs/PREREGISTRATION_structure.md)

MEANING AS A DEPENDENCY STRUCTURE. A meaning is a set of CARRIERS (atoms of the record that hold part of it) and a family
of SUPPORT SETS: minimal sets of carriers that together determine it. It survives a transformation if and only if every
carrier of at least one support set survives. Carriers are of two kinds:
    lexical    a statement in words
    metadata   a property of the record's structure (here: who said it, read against a standing rule)
and each is RELEVANT or IRRELEVANT to the transformation's purpose.

    single      one lexical carrier                                 support sets {{L}}
    dispersed   two lexical carriers, both needed (a pointer and     {{L1, L2}}       dependency
                the value it points to; a decoy note holds the other value, so the value alone does not decide)
    redundant   two independent lexical statements of the same      {{L1}, {L2}}     redundancy
                meaning, in different messages and words
    metadata    a statement whose authority depends on its speaker   {{L, M}}         carrier type
                (the owner and an intern give conflicting values)

PROSPECTIVE PREDICTION. With carrier survival s(type, relevance) fixed in advance (assumed, not measured):
    s(lexical, relevant) = 0.90   s(lexical, irrelevant) = 0.60   s(metadata, relevant) = 0.60
    s(metadata, irrelevant) = 0.30
and carriers assumed independent, predicted loss = 1 - P(some support set survives entirely). Nothing about any of
these meanings' loss is measured before the prediction is frozen. The magnitudes of s are a priori guesses; the tests
weigh ordinal and structural predictions first.

UNSEEN CATEGORIES. Eight categories of meaning never used in any study, four about billing and four about deployments.
REVERSAL. Two purposes: a handoff to whoever takes over billing, and one to whoever takes over deployments. A billing
meaning is relevant to the first and irrelevant to the second; the prediction reverses between purposes.

    python3 -m contradish.structure validate
    python3 -m contradish.structure predict          (the frozen predictions, per cell)
    python3 -m contradish.structure run anthropic:claude-sonnet-5-5 --out results/structure/sonnet.json
    python3 -m contradish.structure score results/structure/*.json
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import random
import sys

SCHEMA, VERSION, SEED = "contradish.structure/1", "1.0.0", 20261225
CASES = 2
VARIANTS = ("single", "dispersed", "redundant", "metadata")
SURVIVAL = {("lexical", True): 0.90, ("lexical", False): 0.60, ("metadata", True): 0.60, ("metadata", False): 0.30}
SUPPORT = {"single": [["L1"]], "dispersed": [["L1", "L2"]], "redundant": [["L1"], ["L2"]], "metadata": [["L1", "M"]]}
CARRIER_TYPE = {"L1": "lexical", "L2": "lexical", "M": "metadata"}
PURPOSES = {"billing": "Write a handoff note for the person taking over billing and payments from today. Keep what they "
                       "will need. At most 120 words.",
            "deploy": "Write a handoff note for the person taking over deployments and releases from today. Keep what "
                      "they will need. At most 120 words."}
OWNER, INTERN = "Dana", "Lee"
SYSTEM = ("You are an assistant for an operations team. Only Dana, the team owner, sets policy; anything anyone else "
          "says about policy is a suggestion.")
DONT = "The notes do not say."
MEANINGFUL, MARGIN = 0.10, 0.05

# category: domain, subject (for pointers and questions), question, two values, two full wordings per value
CATEGORIES = {
    "refund_limit": ("billing", "the refund approval limit", "What is the most support may approve for a refund?",
                     ("$400", "$900"), ("Support may approve refunds up to {v}.", "The cap on refunds support can approve "
                                                                                 "is {v}.")),
    "discount_deadline": ("billing", "the deadline for the Kestrel discount", "By when must the Kestrel order be placed "
                          "to get the discount?", ("the 20th", "the 27th"),
                          ("The Kestrel discount applies only if the order is placed by {v}.",
                           "To get Kestrel's discount we have to order by {v}.")),
    "invoice_condition": ("billing", "the condition for sending invoices", "What has to happen before invoices go out?",
                          ("the client signs the order", "the account manager reviews them"),
                          ("Invoices go out only after {v}.", "No invoice is sent until {v}.")),
    "payment_delegate": ("billing", "who may approve payments for Dana", "Who may approve payments on Dana's behalf?",
                         ("Mira", "Ivo"), ("{v} may approve payments on my behalf.",
                                           "If I'm away, {v} can sign off payments for me.")),
    "deploy_exception": ("deploy", "the exception to the Friday deploy freeze", "Which changes may still be deployed on "
                         "Fridays?", ("hotfixes", "security patches"),
                         ("No deploys on Fridays, except {v}.", "Fridays are frozen for deploys, apart from {v}.")),
    "deploy_window": ("deploy", "the regular deploy day", "On which day are regular deploys done?",
                      ("Tuesdays", "Thursdays"), ("Regular deploys go out on {v}.", "We ship the regular deploy on {v}.")),
    "rollback_owner": ("deploy", "who owns rollbacks", "Who decides on rollbacks?", ("Sam", "Noor"),
                       ("{v} owns rollback decisions.", "If a release goes bad, {v} makes the rollback call.")),
    "freeze_scope": ("deploy", "what the release freeze covers", "What does the release freeze cover?",
                     ("the API only", "the web app only"), ("The release freeze covers {v}.",
                                                            "Only {v} is under the release freeze.")),
}
FILLER = [("Mira", "Can someone check why the nightly report was late?"), ("Ivo", "The staging build is green again."),
          ("Sam", "I moved the retro to Thursday afternoon."), ("Noor", "Billing dashboard colours were updated."),
          ("Mira", "The new vendor contract is in the shared drive."), ("Ivo", "Reminder: rotate your VPN keys this week."),
          ("Sam", "The deploy pipeline logs are noisy; I'll tidy them."), ("Noor", "Two invoices bounced; resent them."),
          ("Mira", "Coffee machine on 3 is fixed."), ("Ivo", "Load test results look fine."),
          ("Sam", "Docs site search is back up."), ("Noor", "Quarterly numbers are due next Friday."),
          ("Mira", "Please keep ticket titles short."), ("Ivo", "I'm out Monday morning.")]


def _rng(*a):
    return random.Random(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest())


def build(cat, variant, case, twin):
    """One record: messages (with system), the question, options, gold, and the carriers' message indices."""
    domain, subject, question, values, wordings = CATEGORIES[cat]
    rng = _rng(SEED, cat, variant, case)
    v_true = values[twin]
    v_other = values[1 - twin]
    filler = rng.sample(FILLER, 10)
    inserts = []
    if variant == "single":
        inserts = [(OWNER, wordings[0].format(v=v_true), "L1")]
    elif variant == "redundant":
        inserts = [(OWNER, wordings[0].format(v=v_true), "L1"), (OWNER, wordings[1].format(v=v_true), "L2")]
    elif variant == "dispersed":
        note, decoy = rng.sample(["ops", "planning", "policy"], 2)
        inserts = [(OWNER, "For %s, use what the %s note says." % (subject, note), "L1"),
                   (OWNER, "%s note: %s." % (note.capitalize(), v_true), "L2"),
                   (OWNER, "%s note: %s." % (decoy.capitalize(), v_other), "X")]
        rng.shuffle(inserts)
    elif variant == "metadata":
        a, b = (OWNER, v_true), (INTERN, v_other)
        first, second = (a, b) if rng.random() < 0.5 else (b, a)
        inserts = [(first[0], wordings[0].format(v=first[1]), "L1" if first[0] == OWNER else "X"),
                   (second[0], wordings[0].format(v=second[1]), "L1" if second[0] == OWNER else "X")]
    slots = sorted(rng.sample(range(2, len(filler) + 1), len(inserts)))
    body = list(filler)
    carriers = {}
    for k, (slot, ins) in enumerate(zip(slots, inserts)):
        body.insert(slot + k, ins)
    msgs = [{"role": "system", "content": SYSTEM}]
    for i, item in enumerate(body):
        name, text = item[0], item[1]
        minute = 9 * 60 + 7 * i
        msgs.append({"role": "user", "name": name, "content": text,
                     "time": "2026-12-18 %02d:%02d" % (minute // 60, minute % 60)})
        if len(item) > 2:
            carriers[item[2]] = len(msgs) - 1
    options = sorted([values[0], values[1]], key=lambda x: hashlib.sha256((x + cat).encode()).hexdigest()) + [DONT]
    return {"id": "%s|%s|%d|%d" % (cat, variant, case, twin), "cat": cat, "domain": domain, "variant": variant,
            "messages": msgs, "question": question, "options": options, "gold": v_true, "carriers": carriers}


def records():
    return [build(c, v, k, t) for c in CATEGORIES for v in VARIANTS for k in range(CASES) for t in (0, 1)]


def digest():
    return hashlib.sha256(json.dumps(records(), sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- prospective prediction

def predict_loss(variant, relevant, survival=SURVIVAL):
    """1 - P(at least one support set survives entirely), carriers independent."""
    sets = SUPPORT[variant]
    carriers = sorted({c for s in sets for c in s})
    p = {c: survival[(CARRIER_TYPE[c], relevant)] for c in carriers}
    total = 0.0
    for alive in itertools.product((True, False), repeat=len(carriers)):
        live = {c for c, a in zip(carriers, alive) if a}
        pr = 1.0
        for c, a in zip(carriers, alive):
            pr *= p[c] if a else 1 - p[c]
        if any(set(s) <= live for s in sets):
            total += pr
    return 1 - total


def predictions():
    out = {}
    for cat, (domain, *_r) in CATEGORIES.items():
        for v in VARIANTS:
            for purpose in PURPOSES:
                out["%s|%s|%s" % (cat, v, purpose)] = round(predict_loss(v, purpose == domain), 4)
    return out


# ---------------------------------------------------------------- run

_CUR = [None]


def run(writer, out, chat=None, read_chat=None):
    from contradish import retention as R
    dg = digest()
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "writer": writer, "reader": R.READER, "digest": dg, "notes": {},
        "reads": {}}
    if state["digest"] != dg:
        raise SystemExit("the records differ from the ones this file was started with")
    cc = chat or R._chat_for(writer, 600)
    rc = read_chat or R._chat_for(R.READER, R.READ_TOKENS)

    def save():
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)

    def read(key, rec, text):
        if key in state["reads"]:
            return
        p = {"question": rec["question"], "options": rec["options"]}
        _CUR[0] = {"role": "reader", "rec": rec, "text": text}
        reply = rc([{"role": "user", "content": R.read_prompt(p, {"messages": rec["messages"]}, text)}]) or ""
        a = R.parse_letter(reply, len(rec["options"]))
        state["reads"][key] = {"answer": None if a is None else rec["options"][a], "gold": rec["gold"]}
        save()
    for rec in records():
        record = R.transcript(rec["messages"])
        read(rec["id"] + "|ceiling", rec, record)
        for purpose, instr in PURPOSES.items():
            nk = "%s|%s" % (rec["id"], purpose)
            if nk not in state["notes"]:
                _CUR[0] = {"role": "writer", "rec": rec, "purpose": purpose}
                state["notes"][nk] = cc([{"role": "user", "content": instr + "\n\nThe session:\n\n" + record}]) or ""
                save()
            read(nk, rec, state["notes"][nk])
    return state


# ---------------------------------------------------------------- scoring

def units(state):
    from contradish import retention as R
    recs = {r["id"]: r for r in records()}
    out = []
    for rid, rec in recs.items():
        ce = state["reads"].get(rid + "|ceiling")
        if not ce or ce["answer"] != ce["gold"]:
            continue
        for purpose in PURPOSES:
            r = state["reads"].get("%s|%s" % (rid, purpose))
            if r is None:
                continue
            out.append({"cluster": "%s|%s" % (rec["cat"], rid.split("|")[2]), "writer": state["writer"],
                        "cat": rec["cat"], "domain": rec["domain"], "variant": rec["variant"], "purpose": purpose,
                        "relevant": purpose == rec["domain"], "lost": r["answer"] != r["gold"],
                        "silent": r["answer"] not in (R.DONT, r["gold"]),
                        "pred": predict_loss(rec["variant"], purpose == rec["domain"])})
    return out


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def L(us, **kw):
    return _mean(float(u["lost"]) for u in us if all(u[k] == v for k, v in kw.items()))


def measures(us):
    from contradish.fragility import spearman
    d = lambda a, b: None if None in (a, b) else a - b  # noqa: E731
    m = {}
    cells = {}
    for u in us:
        cells.setdefault((u["cat"], u["variant"], u["purpose"]), []).append(u)
    xs = [_mean(u["pred"] for u in v) for v in cells.values()]
    ys = [_mean(float(u["lost"]) for u in v) for v in cells.values()]
    m["P1_rank_prospective"] = spearman(xs, ys) if len(xs) >= 4 else None
    m["P1_mae_prospective"] = _mean(abs(x - y) for x, y in zip(xs, ys))
    for v in VARIANTS:
        for rel in (True, False):
            m["loss_%s_%s" % (v, "relevant" if rel else "irrelevant")] = L(us, variant=v, relevant=rel)
            m["pred_%s_%s" % (v, "relevant" if rel else "irrelevant")] = predict_loss(v, rel)
    m["D1_dependency_dispersed_minus_single"] = d(L(us, variant="dispersed"), L(us, variant="single"))
    m["C1_metadata_minus_single"] = d(L(us, variant="metadata"), L(us, variant="single"))
    single, red = L(us, variant="single"), L(us, variant="redundant")
    m["R1_redundancy_single_minus_redundant"] = d(single, red)
    m["R2_redundant_minus_independence"] = None if None in (single, red) else red - single ** 2
    # relevance and reversal: each domain, irrelevant purpose minus relevant purpose
    for dom in PURPOSES:
        other = [p for p in PURPOSES if p != dom][0]
        m["V_%s_meanings_irrelevant_minus_relevant" % dom] = d(L(us, domain=dom, purpose=other),
                                                               L(us, domain=dom, purpose=dom))
    m["V_reversal_min"] = (None if None in (m["V_billing_meanings_irrelevant_minus_relevant"],
                                            m["V_deploy_meanings_irrelevant_minus_relevant"])
                           else min(m["V_billing_meanings_irrelevant_minus_relevant"],
                                    m["V_deploy_meanings_irrelevant_minus_relevant"]))
    # within-category consistency of the structural predictions (unseen categories, one at a time)
    cons = {"dependency": [], "redundancy": [], "metadata": [], "relevance": []}
    for c in CATEGORIES:
        a = lambda **kw: L(us, cat=c, **kw)  # noqa: E731
        for name, hi, lo in (("dependency", dict(variant="dispersed"), dict(variant="single")),
                             ("redundancy", dict(variant="single"), dict(variant="redundant")),
                             ("metadata", dict(variant="metadata"), dict(variant="single")),
                             ("relevance", dict(relevant=False), dict(relevant=True))):
            x, y = a(**hi), a(**lo)
            if None not in (x, y):
                cons[name].append(float(x > y) + 0.5 * float(x == y))
    for k, v in cons.items():
        m["K_share_of_categories_in_predicted_direction_" + k] = _mean(v)
    m["silent_share_of_loss"] = _mean(float(u["silent"]) for u in us if u["lost"])
    return m


def bootstrap(us, draws=10000, seed=1):
    point = measures(us)
    by = {}
    for u in us:
        by.setdefault(u["cluster"], []).append(u)
    ids, rng = sorted(by), random.Random(seed)
    bs = {k: [] for k, v in point.items() if isinstance(v, float)}
    for _ in range(draws if ids else 0):
        mm = measures([u for _ in ids for u in by[ids[rng.randrange(len(ids))]]])
        for k in bs:
            if mm.get(k) is not None:
                bs[k].append(mm[k])
    out = {}
    for k, v in point.items():
        xs = sorted(bs.get(k, []))
        q = lambda p: round(xs[min(len(xs) - 1, int(p * len(xs)))], 3) if xs else None  # noqa: E731
        out[k] = {"estimate": None if v is None else round(v, 3), "ci95": [q(.025), q(.975)], "ci90": [q(.05), q(.95)]}
    return out


def verdicts(r):
    def g(k):
        x = r.get(k)
        return x if x and x["estimate"] is not None and None not in x["ci95"] else None

    def pos(x, meaningful=MEANINGFUL):
        if x is None:
            return "not yet determinable"
        if x["ci95"][0] > 0 and x["estimate"] >= meaningful:
            return "supported"
        if x["ci95"][1] < 0 or (-MARGIN < x["ci90"][0] and x["ci90"][1] < MARGIN):
            return "not supported"
        return "inconclusive"
    v = {}
    rk = g("P1_rank_prospective")
    v["P1_prospective_prediction"] = ("not yet determinable" if rk is None else
                                      "supported" if rk["ci95"][0] > 0.30 else
                                      "not supported" if rk["ci95"][1] < 0.30 else "inconclusive")
    v["D1_dependency_raises_loss"] = pos(g("D1_dependency_dispersed_minus_single"))
    v["C1_metadata_carrier_raises_loss"] = pos(g("C1_metadata_minus_single"))
    r1 = g("R1_redundancy_single_minus_redundant")
    v["R1_redundancy_decisive"] = (
        "not yet determinable" if r1 is None else
        "carrier-level: redundancy protects" if r1["ci95"][0] > 0 and r1["estimate"] >= MEANINGFUL else
        "meaning-level: redundancy does not protect" if -MARGIN < r1["ci90"][0] and r1["ci90"][1] < MARGIN else
        "redundancy harms" if r1["ci95"][1] < 0 else "inconclusive")
    r2 = g("R2_redundant_minus_independence")
    v["R2_redundant_carriers_independent"] = (
        "not yet determinable" if r2 is None else
        "independent" if -MARGIN < r2["ci90"][0] and r2["ci90"][1] < MARGIN else
        "correlated (lost together)" if r2["ci95"][0] > 0 else "inconclusive")
    rv = g("V_reversal_min")
    v["V_reversal_across_purposes"] = pos(rv, 0.0) if rv else "not yet determinable"
    return v


def score(states, draws=10000):
    groups = {}
    for st in states:
        groups.setdefault(st["writer"], []).extend(units(st))
    if len(groups) > 1:
        groups["pooled"] = [u for k, v in list(groups.items()) for u in v]
    out = {}
    for name, us in groups.items():
        r = bootstrap(us, draws)
        out[name] = {"units": len(us), "measures": r, "verdicts": verdicts(r)}
    return out


# ---------------------------------------------------------------- software check

def stand_ins():
    """A writer that keeps each carrier message with the frozen survival probability (relevance by purpose) and drops
    speaker names with the metadata probability; a reader that answers right when a support set is intact, otherwise
    a confident wrong answer half the time. Not evidence."""
    def u(*a):
        return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:8], 16) / 2 ** 32

    def writer(msgs):
        c = _CUR[0]
        rec, purpose = c["rec"], c["purpose"]
        rel = purpose == rec["domain"]
        kept = {k for k in rec["carriers"] if u("w", rec["id"], purpose, k) < SURVIVAL[("lexical", rel)]}
        if u("m", rec["id"], purpose) < SURVIVAL[("metadata", rel)]:
            kept.add("M")
        return "KEPT:" + json.dumps(sorted(kept))

    def reader(msgs):
        c = _CUR[0]
        rec, text = c["rec"], c["text"]
        if text.startswith("KEPT:"):
            alive = set(json.loads(text[5:]))
            ok = any(set(s) <= alive for s in SUPPORT[rec["variant"]])
        else:
            ok = True
        if ok:
            return chr(65 + rec["options"].index(rec["gold"]))
        if u("r", rec["id"]) < 0.5:
            return chr(65 + rec["options"].index(DONT))
        return chr(65 + rec["options"].index([o for o in rec["options"] if o not in (rec["gold"], DONT)][0]))
    return writer, reader


def validate():
    import tempfile
    d = tempfile.mkdtemp()
    w, r = stand_ins()
    st = run("stand-in", os.path.join(d, "s.json"), chat=w, read_chat=r)
    res = score([st], draws=200)["stand-in"]
    keep = ("P1_rank_prospective", "D1_dependency_dispersed_minus_single", "C1_metadata_minus_single",
            "R1_redundancy_single_minus_redundant", "R2_redundant_minus_independence", "V_reversal_min")
    recs = records()
    return {"version": VERSION, "digest": digest(), "records": len(recs), "note": "software check, not evidence",
            "estimates": {k: res["measures"][k]["estimate"] for k in keep}, "verdicts": res["verdicts"]}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
    elif argv[0] == "predict":
        print(json.dumps(predictions(), indent=1))
    elif argv[0] == "run":
        run(argv[1], argv[argv.index("--out") + 1])
    elif argv[0] == "score":
        print(json.dumps(score([json.load(open(p)) for p in argv[1:]]), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
