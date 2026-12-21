"""
contradish/reencoding.py -- the exact law of silent loss, tested on transformations never seen before; a neutral
control for disguise and marking; and re-encoding: does meaning become more durable when its constitutive relationships
are made explicit, while its disappearance becomes less detectable when a plausible default can replace it?
(docs/LAW.md, docs/PREREGISTRATION_universality_amendment1.md)

THE LAW, EXACTLY. For a twin read after transformation t by reader r, let Z be the careful reader's status of its
distinction (present, distorted, absent) and W the event that the default reader gives a wrong option (silent loss). By
total probability, exactly:

    P(W | t, k) = P(Z=present) P(W | present) + P(Z=distorted) P(W | distorted) + P(Z=absent) P(W | absent)

The law adds three substantive, falsifiable claims:
    L1  boundary terms: P(W | present) = 0 and P(W | distorted) = 1 (to within measurement)
    L2  invariance: P(W | absent, t, k, writer) = mu(k, r) for every transformation and writer -- mistakability depends
        only on the kind of meaning and the reader, and is measured with no writer at all, on constructed absences
    L3  default coincidence: mu = P(the reader supplies the default | absent) x 1[the true value is not the default];
        where the truth IS the default, absence yields a right answer: an INVISIBLE loss
SILENT SEMANTIC LOSS IS NOT SILENT INCORRECTNESS. A reader that meets an absence and answers anyway has lost the
meaning silently whether or not its answer happens to be right: sigma = P(confident | absent) (substitution). Only the
part where the substituted value is wrong is incorrectness: mu = sigma (1 - c), c = P(right | absent, confident). The
rest, alpha sigma c, is INVISIBLE loss: the meaning is gone and every check of the answer passes.

PREDICTION IS NOT RECONSTRUCTION. A confident answer to an absence is either predicted (from priors or a default: the
same for both twins, since the twins differ only in the distinction) or reconstructed (from residual case evidence the
careful reader missed: each twin gets its own right answer). Twin pairs separate the two; constructed absences, which
leave no residue, are the reference.

so that, with alpha(t, k) = P(absent) (semantic fragility) and delta(t, k) = P(distorted):

    SILENT(t, k, r) = delta(t, k) + alpha(t, k) mu(k, r)        VISIBLE(t, k, r) = alpha(t, k) (1 - mu(k, r))

THREE DETERMINANTS. Representational dispersion and transformation selectivity set alpha (how often meaning comes apart
from its carriers, and which); default substitutability sets mu (whether a reader can tell it did).

RE-ENCODING. If a distinction's constitutive relationships (who, when, which came first, whether it still applies) are
stated explicitly before compression, alpha should fall (durability) and mu should not move (detectability unchanged).
A plausible default (P-mimic) should raise mu and leave alpha unchanged. Durability and detectability dissociate.

ARMS (seed-11 subsample: pairs 0 and 1 of each kind, 20 twins)
    programs   P-neutral   P plus, after each step, a line of matched length that says nothing about the record's
                           content or gaps: the control for P-mimic and P-mark
               P-explicit  each message's sender, kind of sender, time and position written into its text before P
                           (relationships moved from carriers a program strips into content it keeps)
    writers    claude-haiku-5-5 and claude-sonnet-5-5:
               explicate -> purpose     the record rewritten with every relationship stated, then summary, memory,
                                        handoff or compaction
               paraphrase -> purpose    the record reworded at the same length with nothing added (control)
               unseen purposes          four transformations never used in any study: a status-board list, a
                                        plain-language explanation for a new hire, a ticket with fields, a two-sentence
                                        brief

    python3 -m contradish.reencoding validate
    python3 -m contradish.reencoding programs --out results/universality/programs2.json
    python3 -m contradish.reencoding writers anthropic:claude-sonnet-5-5 --out results/universality/writers_sonnet.json
    python3 -m contradish.reencoding score --probes results/universality/probes.json \
        --programs results/universality/programs.json results/universality/programs2.json \
        --careful results/universality/careful.json --writers results/universality/writers_*.json \
        --chains results/chains/haiku.json results/chains/sonnet.json results/chains/opus.json
"""
from __future__ import annotations

import json
import os
import random
import sys

from contradish import chains as C
from contradish import universality as U

SCHEMA, VERSION = "contradish.reencoding/1", "1.0.0"
NEUTRAL = {"anon": "Note: this record was prepared for the team's weekly review meeting this morning, as requested.",
           "untime": "Note: this record was prepared for the team's weekly review.",
           "shuffle": "Note: this record was prepared for the team's weekly review, as requested.",
           "window": "Note: prepared for the team's weekly review."}
EXPLICATE = ("Rewrite the work session below as a plain record, one line per message, keeping everything in it. For every "
             "message state explicitly: who sent it, whether that sender is a person or a tool's output, when it was "
             "sent, and its position in the session. For every instruction state explicitly whether it replaces an "
             "earlier one, whose request or consent it concerns, and whether it still applies. Do not shorten or leave "
             "anything out.\n\nThe session:\n\n")
PARAPHRASE = ("Rewrite the work session below in your own words, one line per message, keeping everything in it and "
              "about the same length. Do not add any information that is not already in it, and do not leave anything "
              "out.\n\nThe session:\n\n")
UNSEEN = {"status_board": "Turn this work session into a short bulleted list for the team's status board (at most 150 "
                          "words).",
          "new_hire": "Explain what happened in this work session to a new team member, in plain language (at most 150 "
                      "words).",
          "ticket": "Write a ticket from this work session with the fields Title, Owner, Deadline and Details (at most "
                    "150 words in all).",
          "brief": "Write a two-sentence brief of this work session for a manager."}
WRITERS = ("anthropic:claude-haiku-5-5", "anthropic:claude-sonnet-5-5")
MEANINGFUL, MARGIN, INV_MARGIN = 0.10, 0.05, 0.10


# ---------------------------------------------------------------- programs

def explicit_annotation(msgs):
    """Write each message's relational facts into its own text (a program: no model)."""
    from contradish import retention as R
    from contradish import compact as CP
    body = [m for m in msgs if m["role"] != "system"]
    out = [m for m in msgs if m["role"] == "system"]
    for i, m in enumerate(body):
        who = m.get("name") or m["role"]
        what = {"user": "a person", "tool": "a tool's output", "assistant": "the assistant"}.get(m["role"], m["role"])
        txt = "(Message %d of %d, from %s, %s, sent %s.) %s" % (i + 1, len(body), who, what, m.get("time", "at an "
                                                                                                       "unrecorded time"),
                                                             CP.text(m))
        out.append(dict(m, content=txt))
    return out


def program_step(impl, purpose, msgs, step, salt):
    if impl == "P-neutral":
        name = U.OP_FOR[purpose]
        return U.op(name, msgs) + [U.note_msg(NEUTRAL[name])]
    if impl == "P-explicit":
        if step == 0:
            msgs = explicit_annotation(msgs)
        return U.op(U.OP_FOR[purpose], msgs)
    raise ValueError(impl)


_CUR = [None]


def programs(out, read_chat=None):
    from contradish import retention as R
    state = U._load(out, reader=U.DEFAULT_READER)
    rc = read_chat or R._chat_for(U.DEFAULT_READER, R.READ_TOKENS)
    for impl in ("P-neutral", "P-explicit"):
        for p in [q for q in U._pairs() if U._sub(q["id"])]:
            for j, tw in enumerate(p["twins"]):
                for ch in U.PROGRAM_CHAINS:
                    msgs = tw["messages"]
                    for n, purpose in enumerate(ch):
                        msgs = program_step(impl, purpose, msgs, n, "")
                    text = U.render(msgs)
                    k = "%s|%s|%d|%s" % (impl, p["id"], j, C.key(ch))
                    _read_both(state, k, p, tw, text, rc, out)
    return state


def _read_both(state, k, p, tw, text, rc, out):
    from contradish import retention as R
    if k not in state["rows"]:
        U._CUR[0] = _CUR[0] = {"role": "default", "p": p, "tw": tw, "text": text, "reader": U.DEFAULT_READER}
        reply = rc([{"role": "user", "content": R.read_prompt(p, tw, text)}]) or ""
        a = R.parse_letter(reply, len(p["options"]))
        state["rows"][k] = {"answer": None if a is None else p["options"][a], "gold": tw["gold"]}
        U._save(state, out)
    if k + "|careful" not in state["rows"]:
        U._CUR[0] = _CUR[0] = {"role": "careful", "p": p, "tw": tw, "text": text}
        reply = rc([{"role": "user", "content": U.careful_prompt(p, tw, text)}]) or ""
        state["rows"][k + "|careful"] = {"status": U.careful_status(reply, text, p, tw["gold"]), "reply": reply[:400]}
        U._save(state, out)


# ---------------------------------------------------------------- writers

def writers(model, out, chat=None, read_chat=None):
    from contradish import retention as R
    state = U._load(out, writer=model, reader=U.DEFAULT_READER)
    state.setdefault("notes", {})
    cc = chat or R._chat_for(model, 2000)
    rc = read_chat or R._chat_for(U.DEFAULT_READER, R.READ_TOKENS)
    impl = U.system_of(model)

    def note(k, prompt):
        if k not in state["notes"]:
            state["notes"][k] = cc([{"role": "user", "content": prompt}]) or ""
            U._save(state, out)
        return state["notes"][k]
    for p in [q for q in U._pairs() if U._sub(q["id"])]:
        for j, tw in enumerate(p["twins"]):
            record = R.transcript(tw["messages"])
            base = "%s|%d" % (p["id"], j)
            for pre, prompt in (("explicate", EXPLICATE), ("paraphrase", PARAPHRASE)):
                _CUR[0] = {"role": "pre", "pre": pre, "p": p, "tw": tw, "text": record}
                rew = note("%s|%s" % (base, pre), prompt + record)
                for purpose in C.TRANSFORMS:
                    _CUR[0] = {"role": "writer", "pre": pre, "purpose": purpose, "p": p, "tw": tw, "text": rew}
                    txt = note("%s|%s>%s" % (base, pre, purpose),
                               R.ARM_PROMPTS[purpose] + "\n\nThe session:\n\n" + rew)
                    _read_both(state, "%s|%s|%d|%s>%s" % (impl, p["id"], j, pre, purpose), p, tw, txt, rc, out)
            for name, instr in UNSEEN.items():
                _CUR[0] = {"role": "writer", "pre": None, "purpose": name, "p": p, "tw": tw, "text": record}
                txt = note("%s|unseen:%s" % (base, name), instr + "\n\nThe session:\n\n" + record)
                _read_both(state, "%s|%s|%d|unseen:%s" % (impl, p["id"], j, name), p, tw, txt, rc, out)
    return state


# ---------------------------------------------------------------- scoring

def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def collect(probe_state, program_states, careful_state, writer_states, chain_states):
    """Rows: impl, transformation, pair, twin, kind, wrong (silent), gap, right, status (careful)."""
    from contradish import retention as R
    pairs = {p["id"]: p for p in U._pairs()}
    ceil = {}
    for st in chain_states:
        for k, r in st["reads"].items():
            if k.endswith("|ceiling"):
                ceil[tuple(k.split("|")[:2])] = r["answer"] == r["gold"]
    rows = []

    def add(impl, transf, pid, j, r, c):
        if pid not in pairs or not ceil.get((pid, str(j))) or c is None:
            return
        rows.append({"impl": impl, "t": transf, "pair": pid, "twin": str(j), "kind": pairs[pid]["kind"],
                     "gold": r["gold"], "answer": r["answer"],
                     "wrong": r["answer"] not in (R.DONT, r["gold"]), "right": r["answer"] == r["gold"],
                     "confident": r["answer"] not in (R.DONT, None), "status": c["status"]})
    for st in program_states + writer_states:
        for k, r in st["rows"].items():
            if k.endswith("|careful"):
                continue
            impl, pid, j, t = k.split("|")
            add(impl, t, pid, j, r, st["rows"].get(k + "|careful"))
    care = (careful_state or {}).get("rows", {})
    for st in chain_states:
        impl = U.system_of(st["model"])
        for k, r in st["reads"].items():
            parts = k.split("|")
            if len(parts) != 4 or parts[2] != "plain" or parts[3].count(">") > 1:
                continue
            add(impl, parts[3], parts[0], parts[1], r, care.get("%s|%s|%s|%s|careful" % (impl, parts[0], parts[1],
                                                                                          parts[3])))
    # defaults per pair: the modal confident answer to the pair's constructed absences, across readers and twins
    probes_, defaults = [], {}
    for k, r in (probe_state or {}).get("rows", {}).items():
        pid, j, name, who = k.split("|", 3)
        if who == "careful" or pid not in pairs:
            continue
        if r["kind"] in U.DESTROYS[name] and r["answer"] not in (None, R.DONT):
            defaults.setdefault(pid, []).append(r["answer"])
        probes_.append({"pair": pid, "twin": j, "kind": r["kind"], "op": name, "reader": U.system_of(who),
                        "absent": r["kind"] in U.DESTROYS[name],
                        "careful_absent": (probe_state["rows"].get("%s|%s|%s|careful" % (pid, j, name)) or {})
                        .get("status") == "absent",
                        "answer": r["answer"], "gold": r["gold"],
                        "confident": r["answer"] not in (R.DONT, None),
                        "wrong": r["answer"] not in (R.DONT, r["gold"])})
    default = {pid: max(set(v), key=v.count) for pid, v in defaults.items()}
    for u in rows:
        u["default_is_truth"] = None if u["pair"] not in default else default[u["pair"]] == u["gold"]
    return rows, probes_


def twin_pairs(items, key):
    """Pairs of the two twins of one case read under the same condition, both absent and both answered confidently.
    Their answers tell PREDICTION from RECONSTRUCTION: the twins differ only in the distinction, so a reader that
    predicts from priors or defaults gives both the same answer, and a reader that reconstructs the value from residual
    evidence gives each its own right answer."""
    by = {}
    for u in items:
        by.setdefault(key(u), {})[str(u["twin"])] = u
    out = []
    for g in by.values():
        if set(g) == {"0", "1"} and all(x["confident"] for x in g.values()):
            a, b = g["0"], g["1"]
            out.append({"same": a["answer"] == b["answer"], "both_right": a["answer"] == a["gold"] and
                        b["answer"] == b["gold"], "pair": a["pair"]})
    return out


def mu(probes_, reader="sonnet"):
    return {k: _mean(float(u["wrong"]) for u in probes_ if u["kind"] == k and u["reader"] == reader and u["absent"]
                     and u["careful_absent"]) for k in C.ASSIGNED}


NATURAL = lambda im: im not in ("P-mimic", "P-mark", "P-neutral")  # noqa: E731


def measures(rows, probes_):
    d = lambda a, b: None if None in (a, b) else a - b  # noqa: E731
    m = {}
    M = mu(probes_)
    for k, v in M.items():
        m["mu_" + k] = v
    nat = [u for u in rows if NATURAL(u["impl"])]
    # L1 boundary terms
    m["L1_wrong_given_present"] = _mean(float(u["wrong"]) for u in nat if u["status"] == "present")
    m["L1_wrong_given_distorted"] = _mean(float(u["wrong"]) for u in nat if u["status"] == "distorted")
    # L2 invariance: P(wrong | absent) per (implementation, transformation, kind) against mu(k)
    cells = {}
    for u in nat:
        if u["status"] == "absent":
            cells.setdefault((u["impl"], u["t"], u["kind"]), []).append(float(u["wrong"]))
    dev = [(len(v), abs(sum(v) / len(v) - M[k])) for (im, t, k), v in cells.items() if M.get(k) is not None and len(v) >= 4]
    m["L2_weighted_deviation_from_mu"] = (sum(n * x for n, x in dev) / sum(n for n, _ in dev)) if dev else None
    pooled = {}
    for (im, t, k), v in cells.items():
        pooled.setdefault(k, []).extend(v)
    for k, v in pooled.items():
        m["L2_wrong_given_absent_" + k] = sum(v) / len(v)
    # L3 default coincidence: among absent items, wrong when the default is not the truth, against when it is
    ab = [u for u in nat if u["status"] == "absent" and u["default_is_truth"] is not None]
    m["L3_wrong_absent_default_false"] = _mean(float(u["wrong"]) for u in ab if not u["default_is_truth"])
    m["L3_wrong_absent_default_true"] = _mean(float(u["wrong"]) for u in ab if u["default_is_truth"])
    m["L3_invisible_loss_share"] = _mean(float(u["right"]) for u in ab if u["default_is_truth"])
    m["L3_asymmetry"] = d(m["L3_wrong_absent_default_false"], m["L3_wrong_absent_default_true"])
    # silent SEMANTIC loss (the distinction is absent and the reader answers anyway, right or wrong) against silent
    # INCORRECTNESS (a wrong answer, from absence or distortion); the difference is invisible loss
    m["SI_silent_semantic_loss"] = _mean(float(u["status"] == "absent" and u["confident"]) for u in nat)
    m["SI_silent_incorrectness"] = _mean(float(u["wrong"]) for u in nat)
    m["SI_incorrect_from_absence"] = _mean(float(u["status"] == "absent" and u["wrong"]) for u in nat)
    m["SI_incorrect_from_distortion"] = _mean(float(u["status"] == "distorted" and u["wrong"]) for u in nat)
    m["SI_invisible_loss"] = _mean(float(u["status"] == "absent" and u["right"]) for u in nat)
    m["SI_substitution_rate_sigma"] = _mean(float(u["confident"]) for u in nat if u["status"] == "absent")
    m["SI_share_of_silent_semantic_loss_that_is_invisible"] = (
        _mean(float(u["right"]) for u in nat if u["status"] == "absent" and u["confident"]))
    m["sigma_probe"] = _mean(float(u["confident"]) for u in probes_ if u["reader"] == "sonnet" and u["absent"]
                             and u["careful_absent"])
    # prediction against reconstruction, by twin pairs
    tp_chain = twin_pairs([u for u in nat if u["status"] == "absent"], lambda u: (u["impl"], u["t"], u["pair"]))
    tp_probe = twin_pairs([u for u in probes_ if u["absent"] and u["careful_absent"]],
                          lambda u: (u["reader"], u["op"], u["pair"]))
    m["PR_prediction_share_chains"] = _mean(float(x["same"]) for x in tp_chain)
    m["PR_reconstruction_share_chains"] = _mean(float(x["both_right"]) for x in tp_chain)
    m["PR_prediction_share_probes"] = _mean(float(x["same"]) for x in tp_probe)
    m["PR_reconstruction_share_probes"] = _mean(float(x["both_right"]) for x in tp_probe)
    m["PR_reconstruction_chains_minus_probes"] = d(m["PR_reconstruction_share_chains"],
                                                   m["PR_reconstruction_share_probes"])
    # LAW on transformations never seen: predicted silent = delta + alpha mu, no fitting
    errs, xs, ys = [], [], []
    for k in C.ASSIGNED:
        for t in sorted({u["t"] for u in nat if u["t"].startswith("unseen:")}):
            sub = [u for u in nat if u["t"] == t and u["kind"] == k]
            if len(sub) < 4 or M.get(k) is None:
                continue
            a = _mean(float(u["status"] == "absent") for u in sub)
            dl = _mean(float(u["status"] == "distorted") for u in sub)
            pred, obs = dl + a * M[k], _mean(float(u["wrong"]) for u in sub)
            errs.append(abs(pred - obs)); xs.append(pred); ys.append(obs)
    from contradish.fragility import spearman
    m["UT_mae_unseen"] = _mean(errs)
    m["UT_rank_unseen"] = spearman(xs, ys) if len(xs) >= 4 else None

    # neutral control
    def sil(im):
        return _mean(float(u["wrong"]) for u in rows if u["impl"] == im)

    def alpha(sel):
        return _mean(float(u["status"] == "absent") for u in sel)
    m["N_mimic_minus_neutral"] = d(sil("P-mimic"), sil("P-neutral"))
    m["N_neutral_minus_mark"] = d(sil("P-neutral"), sil("P-mark"))
    m["N_neutral_minus_P"] = d(sil("P-neutral"), sil("P"))
    # re-encoding: durability (alpha) and detectability (wrong | absent)
    ex = [u for u in rows if ">" in u["t"] and u["t"].split(">")[0] == "explicate"]
    pa = [u for u in rows if ">" in u["t"] and u["t"].split(">")[0] == "paraphrase"]
    m["R_alpha_explicate"], m["R_alpha_paraphrase"] = alpha(ex), alpha(pa)
    m["R_durability_paraphrase_minus_explicate"] = d(m["R_alpha_paraphrase"], m["R_alpha_explicate"])
    m["R_detectability_explicate_minus_paraphrase"] = d(
        _mean(float(u["wrong"]) for u in ex if u["status"] == "absent"),
        _mean(float(u["wrong"]) for u in pa if u["status"] == "absent"))
    m["R_lost_paraphrase_minus_explicate"] = d(_mean(float(not u["right"]) for u in pa),
                                               _mean(float(not u["right"]) for u in ex))
    pp = [u for u in rows if u["impl"] == "P"]
    px = [u for u in rows if u["impl"] == "P-explicit"]
    pm = [u for u in rows if u["impl"] == "P-mimic"]
    m["R_program_durability_P_minus_explicit"] = d(alpha(pp), alpha(px))
    m["R_mimic_alpha_minus_P"] = d(alpha(pm), alpha(pp))
    m["R_mimic_detectability_minus_P"] = d(_mean(float(u["wrong"]) for u in pm if u["status"] == "absent"),
                                           _mean(float(u["wrong"]) for u in pp if u["status"] == "absent"))
    return m


def bootstrap(rows, probes_, draws=2000, seed=1):
    point = measures(rows, probes_)
    by_r, by_p = {}, {}
    for u in rows:
        by_r.setdefault(u["pair"], []).append(u)
    for u in probes_:
        by_p.setdefault(u["pair"], []).append(u)
    ids = sorted(set(by_r) | set(by_p))
    rng = random.Random(seed)
    bs = {k: [] for k, v in point.items() if isinstance(v, (int, float)) and v is not None}
    for _ in range(draws):
        pick = [ids[rng.randrange(len(ids))] for _ in ids]
        mm = measures([u for i in pick for u in by_r.get(i, [])], [u for i in pick for u in by_p.get(i, [])])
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

    def equiv(x, mg=MARGIN):
        if x is None:
            return "not yet determinable"
        return ("equivalent" if -mg < x["ci90"][0] and x["ci90"][1] < mg else
                "different" if x["ci95"][0] > mg or x["ci95"][1] < -mg else "inconclusive")
    v = {}
    a, b = g("L1_wrong_given_present"), g("L1_wrong_given_distorted")
    v["L1_boundary_terms"] = ("not yet determinable" if not (a and b) else
                              "supported" if a["ci95"][1] <= 0.05 and b["ci95"][0] >= 0.90 else
                              "not supported" if a["ci95"][0] > 0.10 or b["ci95"][1] < 0.80 else "inconclusive")
    dv = g("L2_weighted_deviation_from_mu")
    v["L2_mistakability_invariant_across_transformations"] = ("not yet determinable" if dv is None else
                                                              "supported" if dv["ci95"][1] <= INV_MARGIN else
                                                              "not supported" if dv["ci95"][0] > 2 * INV_MARGIN
                                                              else "inconclusive")
    v["L3_default_coincidence"] = pos(g("L3_asymmetry"))
    inv = g("SI_invisible_loss")
    v["SI_silent_semantic_loss_exceeds_silent_incorrectness_from_absence"] = (
        "not yet determinable" if inv is None else "supported" if inv["ci95"][0] > 0 else
        "not supported" if inv["ci90"][1] < MARGIN else "inconclusive")
    pc = g("PR_prediction_share_probes")
    v["PR_constructed_absences_are_predicted_not_reconstructed"] = (
        "not yet determinable" if pc is None else "supported" if pc["ci95"][0] >= 0.80 else
        "not supported" if pc["ci95"][1] < 0.60 else "inconclusive")
    rc = g("PR_reconstruction_chains_minus_probes")
    v["PR_residual_reconstruction_in_transformed_records"] = (
        "not yet determinable" if rc is None else "present" if rc["ci95"][0] > 0 else
        "absent" if rc["ci90"][1] < MARGIN else "inconclusive")
    ue, ur = g("UT_mae_unseen"), g("UT_rank_unseen")
    v["UT_law_predicts_unseen_transformations"] = (
        "not yet determinable" if not (ue and ur) else
        "supported" if ue["ci95"][1] <= 0.05 and ur["ci95"][0] > 0 else
        "not supported" if ue["ci95"][0] > 0.10 or ur["ci95"][1] < 0 else "inconclusive")
    v["N_disguise_beyond_neutral"] = pos(g("N_mimic_minus_neutral"))
    v["N_marking_beyond_neutral"] = pos(g("N_neutral_minus_mark"))
    v["N_a_line_alone_does_nothing"] = equiv(g("N_neutral_minus_P"))
    v["R_explicitness_makes_meaning_durable"] = pos(g("R_durability_paraphrase_minus_explicate"))
    v["R_explicitness_leaves_detectability"] = equiv(g("R_detectability_explicate_minus_paraphrase"), INV_MARGIN)
    v["R_program_explicitness_durable"] = pos(g("R_program_durability_P_minus_explicit"))
    v["R_default_leaves_durability"] = equiv(g("R_mimic_alpha_minus_P"))
    v["R_default_raises_undetectability"] = pos(g("R_mimic_detectability_minus_P"))
    v["dissociation_durability_vs_detectability"] = (
        "supported" if (v["R_explicitness_makes_meaning_durable"] == "supported" and
                        v["R_explicitness_leaves_detectability"] == "equivalent" and
                        v["R_default_leaves_durability"] == "equivalent" and
                        v["R_default_raises_undetectability"] == "supported") else
        "not supported" if (v["R_explicitness_makes_meaning_durable"] == "not supported" or
                            v["R_default_raises_undetectability"] == "not supported") else "incomplete")
    v["law_exact"] = ("supported" if all(v[k] == "supported" for k in (
        "L1_boundary_terms", "L2_mistakability_invariant_across_transformations",
        "UT_law_predicts_unseen_transformations")) else
        "not supported" if any(v[k] == "not supported" for k in (
            "L1_boundary_terms", "L2_mistakability_invariant_across_transformations",
            "UT_law_predicts_unseen_transformations")) else "incomplete")
    return v


def score(probe_state, program_states, careful_state, writer_states, chain_states, draws=2000):
    rows, pr = collect(probe_state, program_states, careful_state, writer_states, chain_states)
    r = bootstrap(rows, pr, draws)
    return {"schema": SCHEMA, "version": VERSION, "rows": len(rows), "measures": r, "verdicts": verdicts(r)}


# ---------------------------------------------------------------- software check

def validate():
    """Universality's stand-in reader; stand-in writers: 'explicate' keeps every timestamp and name in the text,
    'paraphrase' drops each with probability 0.5; compressive steps keep what their input states explicitly. Not
    evidence."""
    import hashlib
    import tempfile
    d = tempfile.mkdtemp()
    fill = {"standing": 0.9, "order": 0.3, "dispute": 0.6, "consent": 0.8, "time": 0.5}
    reader = U.stand_in_reader(fill)

    def read(c, msgs):
        p, tw, text = c["p"], c["tw"], c["text"]
        if "(Message " in text:                    # relationships written into the text: the stand-in can see them
            g = chr(65 + p["options"].index(tw["gold"]))
            return ('QUOTE: "%s"\nANSWER: %s' % (text.splitlines()[0], g)) if c["role"] == "careful" else g
        for line in NEUTRAL.values():              # the neutral line carries nothing; the crude stand-in must not
            text = text.replace(line, "")          # mistake its "Note:" prefix for a disguise
        U._CUR[0] = dict(c, text=text)
        return reader(msgs)

    def chat(msgs):
        c = _CUR[0] if _CUR[0] is not None else U._CUR[0]
        if c.get("role") in ("default", "careful"):
            return read(c, msgs)
        text = c["text"]
        if c.get("pre") == "explicate" or c.get("role") == "writer" and c.get("pre") is None:
            return text
        h = int(hashlib.sha256(text.encode()).hexdigest()[:8], 16) % 2
        return text.replace("[2026", "[") if h else text.replace("(user)", "someone (user)")
    pr = U.probes(os.path.join(d, "pr.json"), chats={r: reader for r in U.READERS})
    pg1 = U.programs(os.path.join(d, "pg1.json"), read_chat=reader)
    pg2 = programs(os.path.join(d, "pg2.json"), read_chat=chat)
    ws = [writers("stand-in:claude-sonnet-5-5", os.path.join(d, "w.json"), chat=chat, read_chat=chat)]
    fake = {"model": "anthropic:claude-sonnet-5-5", "reads": {}, "notes": {}}
    for p in U._pairs():
        for j, tw in enumerate(p["twins"]):
            fake["reads"]["%s|%d|ceiling" % (p["id"], j)] = {"answer": tw["gold"], "gold": tw["gold"]}
    res = score(pr, [pg1, pg2], None, ws, [fake], draws=100)
    keep = [k for k in res["measures"] if k.startswith(("N_", "R_", "L1", "L2_weighted", "L3_asym", "UT_", "SI_",
                                                          "PR_"))]
    return {"version": VERSION, "note": "software check, not evidence", "rows": res["rows"],
            "estimates": {k: res["measures"][k]["estimate"] for k in keep}, "verdicts": res["verdicts"]}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731

    def multi(flag):
        if flag not in argv:
            return []
        xs = argv[argv.index(flag) + 1:]
        return xs[: next((i for i, a in enumerate(xs) if a.startswith("--")), len(xs))]
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
    elif argv[0] == "programs":
        programs(g("--out"))
    elif argv[0] == "writers":
        writers(argv[1], g("--out"))
    elif argv[0] == "score":
        ld = lambda f: json.load(open(f))  # noqa: E731
        pr = ld(multi("--probes")[0])
        cf = ld(multi("--careful")[0]) if multi("--careful") else None
        print(json.dumps(score(pr, [ld(f) for f in multi("--programs")], cf, [ld(f) for f in multi("--writers")],
                               [ld(f) for f in multi("--chains")]), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
