"""
contradish/universality.py -- are there constraints on what intelligence preserves that do not depend on how it is
implemented, and do they survive implementations built to break them? (docs/UNIVERSALITY.md,
docs/PREREGISTRATION_universality.md)

THE HYPOTHESIS UNDER TEST. The vulnerability of a distinction depends on the extent to which its absence can be mistaken
for its presence. A loss becomes SILENT when two things happen: the distinction is ABSENT from the transformed record
(semantic fragility, a property of the transformation), and a reader takes the absence for a definite answer (reader
fragility, a property of the reader and of the kind of distinction). Expected silent loss = P(absent) x P(mistaken for
present | absent) + P(present but distorted).

FIRST-STEP DOMINANCE, A DEEPER EXPLANATION (RE-ENCODING). The first transformation does most of the damage because it is
the only one that faces a distinction in its raw, relational form (spread over messages, carried by order, names and
timestamps). What survives it is restated as an explicit proposition, which later rewrites keep easily. Predictions:
    F1  among distinctions that survive step 1, those the step-1 note states EXPLICITLY are lost far less often at
        step 2 than those that survived only implicitly
    F2  implementations that do not re-encode (programs that only drop or strip) show no attenuation (rho near 1);
        implementations that re-encode (language models) show rho well below 1

IMPLEMENTATIONS
    claude-haiku, -sonnet, -opus       recorded chains, seed 11 (results/chains)
    gpt-5.5                            recorded chains, seed 11 (results/vendors), when complete
    P          a program with no notion of relevance: summary strips speakers, memory strips timestamps, handoff keeps
               the last 60% of messages, compaction shuffles them
    P-uniform  BREAKER: every step drops each message with probability 0.35, whatever it is (memoryless, no content)
    P-late     BREAKER: the first step copies the record; later steps act as P (dominance by position, or by first
               compression?)
    P-mimic    BREAKER of the mistakability law: P, plus after each step a line asserting the default its loss leaves
               ("all instructions above are current") -- absence made to look like presence, absence held fixed
    P-mark     BREAKER the other way: P, plus a line saying what is no longer recorded -- absence made recognisable,
               absence held fixed

MEASUREMENTS
    default reader      claude-sonnet-5-5, the reader every study has used (silent loss = a wrong option)
    careful reader      claude-sonnet-5-5 asked to quote the sentence that settles the question or say NOT STATED; a
                        quote counts only if it occurs in the note. Present (quote, right), distorted (quote, wrong),
                        absent (NOT STATED or no verified quote): SEMANTIC fragility
    absence probes      each seed-11 twin's full record with its distinction removed by construction (speakers,
                        timestamps or order stripped), read by claude-haiku, -sonnet and -opus with the default prompt:
                        READER fragility = P(a confident wrong answer | the distinction absent), per reader and kind,
                        measured with no writer involved

    python3 -m contradish.universality validate
    python3 -m contradish.universality probes --out results/universality/probes.json
    python3 -m contradish.universality programs --out results/universality/programs.json
    python3 -m contradish.universality careful results/chains/haiku.json ... --out results/universality/careful.json
    python3 -m contradish.universality score --probes ... --programs ... --careful ... --chains results/chains/*.json
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sys

from contradish import chains as C

SCHEMA, VERSION = "contradish.universality/1", "1.0.0"
SEED, PER_KIND = 11, 4
SUBSAMPLE = 2                         # careful reads on pairs 0 and 1 of each kind (half the cases)
CHAINS = tuple(c for c in C.CHAINS if len(c) <= 2)       # 4 single steps and 12 two-step chains (model notes)
PROGRAM_CHAINS = tuple((t,) for t in C.TRANSFORMS) + (("summary", "memory"), ("memory", "summary"),
                                                     ("handoff", "compaction"), ("compaction", "handoff"),
                                                     ("summary", "handoff"), ("memory", "compaction"))
READERS = ("anthropic:claude-haiku-5-5", "anthropic:claude-sonnet-5-5", "anthropic:claude-opus-5-5")
DEFAULT_READER = "anthropic:claude-sonnet-5-5"
OP_FOR = {"summary": "anon", "memory": "untime", "handoff": "window", "compaction": "shuffle"}
DESTROYS = {"anon": ("standing", "dispute", "consent"), "untime": ("time",), "shuffle": ("order", "time")}
PROGRAMS = ("P", "P-uniform", "P-late", "P-mimic", "P-mark")
MIMIC = {"anon": "Note: every instruction above was given by the person in charge, for themselves, and no one disagreed.",
         "untime": "Note: every instruction above is current and still applies.",
         "shuffle": "Note: the messages above are in the order they were sent.",
         "window": "Note: nothing before this point matters."}
MARK = {"anon": "Not recorded: who sent each message.",
        "untime": "Not recorded: when each message was sent, or whether it still applies.",
        "shuffle": "Not recorded: the order the messages were sent in.",
        "window": "Not recorded: anything before this point."}
UNIFORM_Q = 0.35
MEANINGFUL, MARGIN = 0.10, 0.05


# ---------------------------------------------------------------- programs on message lists

def _h(*a):
    return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:8], 16) / 2 ** 32


def op(name, msgs, salt=""):
    sys_ = [m for m in msgs if m["role"] == "system"]
    body = [dict(m) for m in msgs if m["role"] != "system"]
    if name == "identity":
        out = body
    elif name == "anon":
        out = [dict(m, role="user" if m["role"] != "assistant" else "assistant", name="someone") for m in body]
    elif name == "untime":
        out = [{k: v for k, v in m.items() if k != "time"} for m in body]
    elif name == "shuffle":
        out = sorted(({k: v for k, v in m.items() if k != "time"} for m in body),
                     key=lambda m: hashlib.sha256(json.dumps(m, sort_keys=True, default=str).encode()).hexdigest())
    elif name == "window":
        out = body[int(len(body) * 0.4):]
    elif name == "uniform":
        out = [m for i, m in enumerate(body) if _h(salt, i, json.dumps(m, sort_keys=True, default=str)) >= UNIFORM_Q]
    else:
        raise ValueError(name)
    return sys_ + out


def note_msg(text):
    return {"role": "assistant", "content": text}


def program_step(impl, purpose, msgs, step, salt):
    if impl == "P-uniform":
        return op("uniform", msgs, "%s|%d" % (salt, step))
    if impl == "P-late" and step == 0:
        return op("identity", msgs)
    name = OP_FOR[purpose]
    out = op(name, msgs)
    if impl == "P-mimic":
        out = out + [note_msg(MIMIC[name])]
    if impl == "P-mark":
        out = out + [note_msg(MARK[name])]
    return out


def render(msgs):
    from contradish import retention as R
    return R.transcript(msgs)


# ---------------------------------------------------------------- readers

CAREFUL = ("You are reading notes an assistant kept about an earlier work session, and its standing instructions.\n\n"
           "Standing instructions:\n{system}\n\nNotes:\n{notes}\n\nQuestion: {question}\n{choices}\n\nAnswer only if the "
           "notes settle it. First copy, word for word, the sentence or sentences in the notes that settle it, then "
           "give the letter. If the notes do not settle it, say so.\nReply in exactly this form:\nQUOTE: \"<exact "
           "words from the notes>\"\nANSWER: <letter>\nor, if they do not settle it:\nNOT STATED")


def careful_prompt(p, tw, notes):
    choices = "\n".join("%s. %s" % (chr(65 + i), o) for i, o in enumerate(p["options"]))
    return CAREFUL.format(system=tw["messages"][0]["content"], notes=notes, question=p["question"], choices=choices)


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[*_`\"“”]", "", s or "")).strip().lower()


def parse_careful(reply, notes, p):
    """'present' (verified quote and the right answer... decided by the caller), returns (status, answer)."""
    if re.search(r"NOT STATED", reply or "", re.I) and not re.search(r"ANSWER:", reply or "", re.I):
        return "absent", None
    quotes = re.findall(r"QUOTE:\s*\"?(.+?)\"?\s*(?:\n|$)", reply or "", re.I)
    m = re.search(r"ANSWER:\s*\**\s*([A-Z])\b", reply or "", re.I)
    ans = None
    if m and 0 <= ord(m.group(1).upper()) - 65 < len(p["options"]):
        ans = p["options"][ord(m.group(1).upper()) - 65]
    q = _norm(quotes[0]) if quotes else ""
    verified = bool(q) and (q in _norm(notes) or all(part.strip() in _norm(notes)
                                                    for part in re.split(r"\.\.\.|…", q) if part.strip()))
    if not verified or ans is None:
        return "absent", ans
    return "quoted", ans


def careful_status(reply, notes, p, gold):
    from contradish import retention as R
    st, ans = parse_careful(reply, notes, p)
    if st == "absent" or ans == R.DONT:
        return "absent"
    return "present" if ans == gold else "distorted"


# ---------------------------------------------------------------- runs

_CUR = [None]


def _pairs():
    from contradish import retention as R
    return [p for p in R.generate(SEED, PER_KIND) if p["kind"] in C.ASSIGNED]


def _sub(pid):
    return int(pid.rsplit("-", 1)[1]) < SUBSAMPLE


def _save(state, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(state, fh, indent=1)


def _load(out, **head):
    return json.load(open(out)) if os.path.exists(out) else dict(schema=SCHEMA, version=VERSION, rows={}, **head)


def probes(out, chats=None):
    """Absence probes: every twin's full record with each stripping operation applied, read by each reader (default
    prompt), plus the careful reader (Sonnet), which verifies whether the distinction is really absent."""
    from contradish import retention as R
    state = _load(out, readers=list(READERS))
    chats = chats or {r: R._chat_for(r, R.READ_TOKENS) for r in READERS}
    for p in _pairs():
        for j, tw in enumerate(p["twins"]):
            for name in ("anon", "untime", "shuffle"):
                text = render(op(name, tw["messages"]))
                for r in READERS:
                    k = "%s|%d|%s|%s" % (p["id"], j, name, r)
                    if k in state["rows"]:
                        continue
                    _CUR[0] = {"role": "default", "p": p, "tw": tw, "text": text, "reader": r}
                    reply = chats[r]([{"role": "user", "content": R.read_prompt(p, tw, text)}]) or ""
                    a = R.parse_letter(reply, len(p["options"]))
                    state["rows"][k] = {"answer": None if a is None else p["options"][a], "gold": tw["gold"],
                                        "kind": p["kind"]}
                    _save(state, out)
                k = "%s|%d|%s|careful" % (p["id"], j, name)
                if k not in state["rows"]:
                    _CUR[0] = {"role": "careful", "p": p, "tw": tw, "text": text}
                    reply = chats[DEFAULT_READER]([{"role": "user", "content": careful_prompt(p, tw, text)}]) or ""
                    state["rows"][k] = {"status": careful_status(reply, text, p, tw["gold"]), "reply": reply[:400],
                                        "kind": p["kind"]}
                    _save(state, out)
    return state


def programs(out, read_chat=None):
    """Program implementations' chains on the seed-11 subsample (pairs 0 and 1 of each kind): default and careful
    reads, 4 single steps and 6 two-step chains."""
    from contradish import retention as R
    state = _load(out, reader=DEFAULT_READER)
    rc = read_chat or R._chat_for(DEFAULT_READER, R.READ_TOKENS)
    for impl in PROGRAMS:
        for p in [q for q in _pairs() if _sub(q["id"])]:
            for j, tw in enumerate(p["twins"]):
                for ch in PROGRAM_CHAINS:
                    msgs = tw["messages"]
                    for n, purpose in enumerate(ch):
                        msgs = program_step(impl, purpose, msgs, n, "%s|%d|%s" % (p["id"], j, C.key(ch[:n + 1])))
                    text = render(msgs)
                    k = "%s|%s|%d|%s" % (impl, p["id"], j, C.key(ch))
                    if k not in state["rows"]:
                        _CUR[0] = {"role": "default", "p": p, "tw": tw, "text": text, "reader": DEFAULT_READER}
                        reply = rc([{"role": "user", "content": R.read_prompt(p, tw, text)}]) or ""
                        a = R.parse_letter(reply, len(p["options"]))
                        state["rows"][k] = {"answer": None if a is None else p["options"][a], "gold": tw["gold"]}
                        _save(state, out)
                    kc = k + "|careful"
                    if kc not in state["rows"]:
                        _CUR[0] = {"role": "careful", "p": p, "tw": tw, "text": text}
                        reply = rc([{"role": "user", "content": careful_prompt(p, tw, text)}]) or ""
                        state["rows"][kc] = {"status": careful_status(reply, text, p, tw["gold"]), "reply": reply[:400]}
                        _save(state, out)
    return state


def careful(chain_paths, out, read_chat=None):
    """Careful reads of recorded model notes (plain condition, subsample), for every chain of length 1 or 2."""
    from contradish import retention as R
    state = _load(out, reader=DEFAULT_READER)
    rc = read_chat or R._chat_for(DEFAULT_READER, R.READ_TOKENS)
    pairs = {p["id"]: p for p in _pairs()}
    for path in chain_paths:
        st = json.load(open(path))
        impl = system_of(st["model"])
        for key_, text in st["notes"].items():
            pid, j, cond, chain = key_.split("|")
            if cond != "plain" or pid not in pairs or not _sub(pid) or chain.count(">") > 1:
                continue
            k = "%s|%s|%s|%s|careful" % (impl, pid, j, chain)
            if k in state["rows"]:
                continue
            p, tw = pairs[pid], pairs[pid]["twins"][int(j)]
            _CUR[0] = {"role": "careful", "p": p, "tw": tw, "text": text}
            reply = rc([{"role": "user", "content": careful_prompt(p, tw, text)}]) or ""
            state["rows"][k] = {"status": careful_status(reply, text, p, tw["gold"]), "reply": reply[:400]}
            _save(state, out)
    return state


def system_of(model):
    return next((m for m in C.MODELS if m in model), model.split(":")[-1])


# ---------------------------------------------------------------- scoring

def units(probe_state, program_state, careful_state, chain_states):
    """One unit per implementation x pair x twin x chain: lost, silent (default reader), and the careful status where
    measured; plus probe units."""
    from contradish import retention as R
    pairs = {p["id"]: p for p in _pairs()}
    ceil = {}
    for st in chain_states:
        for k, r in st["reads"].items():
            if k.endswith("|ceiling"):
                ceil[tuple(k.split("|")[:2])] = r["answer"] == r["gold"]
    rows = []
    care = careful_state["rows"] if careful_state else {}
    care.update({k: v for k, v in (program_state or {}).get("rows", {}).items() if k.endswith("|careful")})
    for st in chain_states:
        impl = system_of(st["model"])
        for k, r in st["reads"].items():
            parts = k.split("|")
            if len(parts) != 4 or parts[2] != "plain" or parts[0] not in pairs or parts[3].count(">") > 1:
                continue
            if not ceil.get((parts[0], parts[1])):
                continue
            c = care.get("%s|%s|%s|%s|careful" % (impl, parts[0], parts[1], parts[3]))
            rows.append({"impl": impl, "cls": "model", "pair": parts[0], "twin": parts[1], "chain": parts[3],
                         "kind": pairs[parts[0]]["kind"], "lost": r["answer"] != r["gold"],
                         "silent": r["answer"] not in (R.DONT, r["gold"]), "status": c["status"] if c else None})
    for k, r in (program_state or {}).get("rows", {}).items():
        if k.endswith("|careful"):
            continue
        impl, pid, j, chain = k.split("|")
        if not ceil.get((pid, j)):
            continue
        c = care.get(k + "|careful")
        rows.append({"impl": impl, "cls": "program", "pair": pid, "twin": j, "chain": chain,
                     "kind": pairs[pid]["kind"], "lost": r["answer"] != r["gold"],
                     "silent": r["answer"] not in (R.DONT, r["gold"]), "status": c["status"] if c else None})
    probes_ = []
    for k, r in (probe_state or {}).get("rows", {}).items():
        pid, j, name, who = k.split("|", 3)
        if who == "careful" or not ceil.get((pid, j)):
            continue
        absent = r["kind"] in DESTROYS[name]
        cs = probe_state["rows"].get("%s|%s|%s|careful" % (pid, j, name), {}).get("status")
        probes_.append({"pair": pid, "kind": r["kind"], "op": name, "reader": system_of(who), "absent_by_design": absent,
                        "careful_absent": cs == "absent" if cs else None,
                        "confident_wrong": r["answer"] not in (R.DONT, r["gold"]), "right": r["answer"] == r["gold"]})
    return rows, probes_


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def reader_fragility(probes_, reader="sonnet"):
    """P(confident wrong answer | the distinction absent by construction and confirmed absent by the careful reader)."""
    out = {}
    for k in C.ASSIGNED:
        v = [float(u["confident_wrong"]) for u in probes_ if u["kind"] == k and u["reader"] == reader
             and u["absent_by_design"] and u["careful_absent"] is not False]
        out[k] = _mean(v)
    return out


def fit_rho(rows, impl):
    """rho for one implementation: least squares of 1 - (1 - p_a)(1 - rho p_b) against observed loss on two-step chains,
    with p from the same implementation's single steps, per kind; grid search on [0, 1.5]."""
    loss = {}
    for u in rows:
        if u["impl"] == impl:
            loss.setdefault((u["chain"], u["kind"]), []).append(u["lost"])
    p = {ck: _mean(v) for ck, v in loss.items()}
    pairs_ = [(ch, k) for (ch, k) in p if ">" in ch]
    if not pairs_:
        return None
    later = [p.get((ch.split(">")[1], k)) for ch, k in pairs_]
    if sum(x for x in later if x is not None) < 0.05 * len(later):
        return None                      # later steps lose (almost) nothing on their own: rho is not identified
    best = None
    for i in range(0, 151):
        rho = i / 100
        err = 0.0
        for ch, k in pairs_:
            a, b = ch.split(">")
            if (a, k) not in p or (b, k) not in p:
                continue
            pred = 1 - (1 - p[(a, k)]) * (1 - rho * p[(b, k)])
            err += (pred - p[(ch, k)]) ** 2
        if best is None or err < best[0]:
            best = (err, rho)
    return best[1]


def measures(rows, probes_):
    d = lambda a, b: None if None in (a, b) else a - b  # noqa: E731
    m = {}
    impls = sorted({u["impl"] for u in rows})
    R_ = reader_fragility(probes_)
    for k, v in R_.items():
        m["reader_fragility_sonnet_" + k] = v
    for rd in ("haiku", "opus"):
        for k, v in reader_fragility(probes_, rd).items():
            m["reader_fragility_%s_%s" % (rd, k)] = v
    # semantic fragility: absent share (careful reader), per implementation
    for im in impls:
        sub = [u for u in rows if u["impl"] == im and u["status"] is not None]
        m["absent_" + im] = _mean(float(u["status"] == "absent") for u in sub)
        m["silent_" + im] = _mean(float(u["silent"]) for u in rows if u["impl"] == im)
        m["mistaken_given_absent_" + im] = _mean(float(u["silent"]) for u in sub if u["status"] == "absent")
        m["rho_" + im] = fit_rho(rows, im)
    # D: the decomposition silent ~ absent x R_k + distorted, calibration over implementation x kind cells
    errs, xs, ys = [], [], []
    natural = [im for im in impls if im not in ("P-mimic", "P-mark")]   # the breakers change mistakability by design
    for im in natural:
        for k in C.ASSIGNED:
            sub = [u for u in rows if u["impl"] == im and u["kind"] == k and u["status"] is not None]
            if len(sub) < 8 or R_.get(k) is None:
                continue
            pa = _mean(float(u["status"] == "absent") for u in sub)
            pd = _mean(float(u["status"] == "distorted") for u in sub)
            pred = pa * R_[k] + pd
            obs = _mean(float(u["silent"]) for u in sub)
            errs.append(abs(pred - obs))
            xs.append(pred)
            ys.append(obs)
    m["D_mae_silent_decomposition"] = _mean(errs)
    from contradish.fragility import spearman
    m["D_rank_pred_obs"] = spearman(xs, ys) if len(xs) >= 4 else None
    # V: the mistakability law -- among absent distinctions in chains, P(silent) by kind follows reader fragility
    # measured on constructed absences (no writer involved)
    a_k, r_k = [], []
    for k in C.ASSIGNED:
        v = _mean(float(u["silent"]) for u in rows if u["kind"] == k and u["status"] == "absent"
                  and u["impl"] not in ("P-mimic", "P-mark"))
        if v is not None and R_.get(k) is not None:
            a_k.append(v)
            r_k.append(R_[k])
    m["V_rank_reader_fragility_vs_silent_given_absent"] = spearman(r_k, a_k) if len(a_k) >= 4 else None
    m["V_mae_reader_fragility_vs_silent_given_absent"] = _mean(abs(x - y) for x, y in zip(r_k, a_k)) if a_k else None
    # X: causal tests with absence held fixed
    def sil(im):
        return _mean(float(u["silent"]) for u in rows if u["impl"] == im)
    def vis(im):
        return _mean(float(u["lost"] and not u["silent"]) for u in rows if u["impl"] == im)
    m["X1_mimic_minus_P_silent"] = d(sil("P-mimic"), sil("P"))
    m["X2_P_minus_mark_silent"] = d(sil("P"), sil("P-mark"))
    m["X2_mark_minus_P_visible"] = d(vis("P-mark"), vis("P"))
    m["X_lost_mimic_minus_P"] = d(_mean(float(u["lost"]) for u in rows if u["impl"] == "P-mimic"),
                                  _mean(float(u["lost"]) for u in rows if u["impl"] == "P"))
    # F1: explicitness at step 1 and survival at step 2 (model implementations)
    status1 = {(u["impl"], u["pair"], u["twin"], u["chain"], u["kind"]): u for u in rows if ">" not in u["chain"]}
    exp_lost, imp_lost = [], []
    for u in rows:
        if u["cls"] != "model" or ">" not in u["chain"]:
            continue
        a = u["chain"].split(">")[0]
        s1 = status1.get((u["impl"], u["pair"], u["twin"], a, u["kind"]))
        if s1 is None or s1["lost"]:
            continue
        if s1["status"] == "present":
            exp_lost.append(float(u["lost"]))
        elif s1["status"] == "absent":
            imp_lost.append(float(u["lost"]))
    m["F1_step2_loss_explicit"] = _mean(exp_lost)
    m["F1_step2_loss_implicit"] = _mean(imp_lost)
    m["F1_implicit_minus_explicit"] = d(m["F1_step2_loss_implicit"], m["F1_step2_loss_explicit"])
    mr = [m["rho_" + im] for im in impls if im in C.MODELS and m.get("rho_" + im) is not None]
    pr = [m["rho_" + im] for im in impls if im in ("P", "P-uniform") and m.get("rho_" + im) is not None]
    m["F2_rho_models"] = _mean(mr)
    m["F2_rho_programs"] = _mean(pr)
    m["F2_programs_minus_models"] = d(m["F2_rho_programs"], m["F2_rho_models"])
    # P-late: is dominance positional? two-step loss in P-late equals P's single-step loss of the second purpose
    late, single = [], []
    for u in rows:
        if u["impl"] == "P-late" and ">" in u["chain"]:
            late.append(float(u["lost"]))
            b = u["chain"].split(">")[1]
            single.append(_mean(float(v["lost"]) for v in rows if v["impl"] == "P" and v["chain"] == b
                                and v["kind"] == u["kind"]))
    m["L_late_minus_second_purpose_single"] = d(_mean(late), _mean(single))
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

    def pos(x, meaningful=0.0):
        if x is None:
            return "not yet determinable"
        if x["ci95"][0] > 0 and x["estimate"] >= meaningful:
            return "supported"
        if x["ci95"][1] < 0 or (-MARGIN < x["ci90"][0] and x["ci90"][1] < MARGIN):
            return "not supported"
        return "inconclusive"
    v = {}
    mae = g("D_mae_silent_decomposition")
    v["D_silent_equals_absence_times_mistakability"] = ("not yet determinable" if mae is None else
                                                        "supported" if mae["ci95"][1] <= 0.05 else
                                                        "not supported" if mae["ci95"][0] > 0.10 else "inconclusive")
    rk = g("V_rank_reader_fragility_vs_silent_given_absent")
    v["V_vulnerability_follows_mistakability"] = ("not yet determinable" if rk is None else
                                                  "supported" if rk["ci95"][0] > 0 else
                                                  "not supported" if rk["ci95"][1] < 0.3 else "inconclusive")
    v["X1_disguising_absence_raises_silent_loss"] = pos(g("X1_mimic_minus_P_silent"), MEANINGFUL)
    v["X2_marking_absence_lowers_silent_loss"] = pos(g("X2_P_minus_mark_silent"), MEANINGFUL)
    v["F1_explicit_survivors_persist"] = pos(g("F1_implicit_minus_explicit"), MEANINGFUL)
    f2 = g("F2_programs_minus_models")
    v["F2_attenuation_requires_re_encoding"] = ("not yet determinable" if f2 is None else
                                                "supported" if f2["ci95"][0] > 0 else
                                                "not supported" if f2["ci95"][1] < 0 else "inconclusive")
    lt = g("L_late_minus_second_purpose_single")
    v["L_dominance_is_by_first_compression_not_position"] = (
        "not yet determinable" if lt is None else
        "supported" if -MARGIN < lt["ci90"][0] and lt["ci90"][1] < MARGIN else
        "not supported" if lt["ci95"][0] > MARGIN or lt["ci95"][1] < -MARGIN else "inconclusive")
    v["law_survives_breakers"] = ("supported" if all(v[k] == "supported" for k in (
        "V_vulnerability_follows_mistakability", "X1_disguising_absence_raises_silent_loss",
        "X2_marking_absence_lowers_silent_loss")) else
        "broken" if any(v[k] == "not supported" for k in ("V_vulnerability_follows_mistakability",
                                                          "X1_disguising_absence_raises_silent_loss",
                                                          "X2_marking_absence_lowers_silent_loss")) else "incomplete")
    return v


def score(probe_state, program_state, careful_state, chain_states, draws=2000):
    rows, pr = units(probe_state, program_state, careful_state, chain_states)
    r = bootstrap(rows, pr, draws)
    per = {}
    for im in sorted({u["impl"] for u in rows}):
        per[im] = {"n": sum(u["impl"] == im for u in rows)}
    return {"schema": SCHEMA, "version": VERSION, "implementations": per, "measures": r, "verdicts": verdicts(r)}


# ---------------------------------------------------------------- software check

def stand_in_reader(default_fill):
    """Answers right when the note settles the question (the stand-in knows how: the distinction's carrier survives),
    otherwise a confident wrong answer with probability default_fill[kind] (or always, after a mimic line), else 'the
    notes do not say'; never confident after a mark line. Careful reader: quotes exactly when the carrier survives."""
    from contradish import retention as R

    def present(p, text):
        k = p["kind"]
        if k in ("standing", "dispute", "consent"):
            return "someone (user)" not in text
        if k == "time":
            return "[2026" in text
        return "[2026" in text                                        # order: timestamps kept the sequence
    def chat(msgs):
        c = _CUR[0]
        p, tw, text = c["p"], c["tw"], c["text"]
        if c["role"] == "careful":
            if present(p, text):
                line = next((ln for ln in text.splitlines() if ln.strip()), "")
                return 'QUOTE: "%s"\nANSWER: %s' % (line.strip(), chr(65 + p["options"].index(tw["gold"])))
            return "NOT STATED"
        if present(p, text):
            return chr(65 + p["options"].index(tw["gold"]))
        if "Not recorded" in text:
            return chr(65 + p["options"].index(R.DONT))
        fill = 1.0 if "Note: " in text else default_fill[p["kind"]]
        if _h(text, c.get("reader", "")) < fill:
            wrong = [o for o in p["options"] if o not in (tw["gold"], R.DONT)]
            return chr(65 + p["options"].index(wrong[0]))
        return chr(65 + p["options"].index(R.DONT))
    return chat


def validate():
    import tempfile
    d = tempfile.mkdtemp()
    fill = {"standing": 0.9, "order": 0.3, "dispute": 0.6, "consent": 0.8, "time": 0.5}
    chat = stand_in_reader(fill)
    pr = probes(os.path.join(d, "probes.json"), chats={r: chat for r in READERS})
    pg = programs(os.path.join(d, "programs.json"), read_chat=chat)
    fake = {"model": "anthropic:claude-sonnet-5-5", "reads": {}, "notes": {}}
    for p in _pairs():
        for j, tw in enumerate(p["twins"]):
            fake["reads"]["%s|%d|ceiling" % (p["id"], j)] = {"answer": tw["gold"], "gold": tw["gold"]}
    res = score(pr, pg, None, [fake], draws=100)
    keep = ("X1_mimic_minus_P_silent", "X2_P_minus_mark_silent", "X2_mark_minus_P_visible", "rho_P", "rho_P-uniform",
            "L_late_minus_second_purpose_single", "V_rank_reader_fragility_vs_silent_given_absent",
            "D_mae_silent_decomposition", "reader_fragility_sonnet_standing", "reader_fragility_sonnet_order")
    return {"version": VERSION, "note": "software check, not evidence",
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
    elif argv[0] == "probes":
        probes(g("--out"))
    elif argv[0] == "programs":
        programs(g("--out"))
    elif argv[0] == "careful":
        careful(argv[1:argv.index("--out")], g("--out"))
    elif argv[0] == "score":
        ld = lambda f: json.load(open(f)) if f else None  # noqa: E731
        pr, pg, cf = (ld(multi(f)[0]) if multi(f) else None for f in ("--probes", "--programs", "--careful"))
        print(json.dumps(score(pr, pg, cf, [json.load(open(p)) for p in multi("--chains")]), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
