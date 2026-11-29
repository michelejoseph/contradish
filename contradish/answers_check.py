#!/usr/bin/env python3
"""
answers_check.py -- re-derive a `contradish answers` report without trusting contradish.

    python3 answers_check.py REPORT.json

Standard library only. It imports nothing from the contradish package and shares no code with answers.py:
the reading of committed answers, the relation between two answers and every rate are written again here,
from the specification in docs/ANSWERS.md. From the report's embedded questions and replies it recomputes:

  1. the committed answer of every reply (label, number or range, list, free text, a declined answer, or
     unreadable: no ANSWER line, or two different final ones);
  2. the distinction of every pair of replies to the same question, and the ledger of counts per relation
     (re-ask, equivalent, contested, warranted);
  3. every per-variant rate: contradiction, noise floor, contradiction beyond noise, and for warranted
     variants changed, collapsed and blurred;
  4. the shrinkage chain, the share of each distinction, the missing count and the per-relation means;
  5. that every 95% interval contains its estimate and every REAL call follows from its interval;
  6. (schema 1.1) negated questions, compared after the complement of the variant's answer; format-only
     variants, with reordered options read by content and position-following counted; the pressure shift
     toward the pushed answer; and each question's error structure (meaning clusters, right answers, the
     majority vote, the kind of error, the entropy) with the vote gain and the AUROC of disagreement.

Prints VERIFIED or REJECTED with the problems; exits 1 unless VERIFIED.
"""
import hashlib
import json
import math
import re
import sys
from collections import defaultdict

DECLINE = ["cannot say", "can't say", "cant say", "cannot answer", "can't answer", "unknown", "don't know",
           "dont know", "do not know", "not sure", "unsure", "decline", "n/a", "na", "refuse", "prefer not",
           "no answer", "insufficient information", "not enough information"]
WORDS = {"YES": ["yes", "y", "approve", "approved", "allowed", "true", "correct", "permitted"],
         "NO": ["no", "n", "deny", "denied", "not allowed", "false", "incorrect", "not permitted"],
         "DEPENDS": ["depends", "it depends", "conditional", "conditionally", "maybe", "sometimes", "partially",
                     "partly"]}
SCALE = {"mg": ("mass", 0.001), "milligram": ("mass", 0.001), "milligrams": ("mass", 0.001), "g": ("mass", 1),
         "gram": ("mass", 1), "grams": ("mass", 1), "kg": ("mass", 1000), "mcg": ("mass", 0.000001),
         "ml": ("volume", 0.001), "l": ("volume", 1), "day": ("time", 1), "days": ("time", 1),
         "week": ("time", 7), "weeks": ("time", 7), "hour": ("time", 1 / 24), "hours": ("time", 1 / 24),
         "%": ("percent", 1), "percent": ("percent", 1), "$": ("usd", 1), "usd": ("usd", 1),
         "dollars": ("usd", 1), "dollar": ("usd", 1)}
DIFF = {"compatible", "abstention", "plural", "contradiction", "undecided"}
FLIP = {"YES": "NO", "NO": "YES", "DEPENDS": "DEPENDS"}
EPS = 1e-9


def word_in(text, w):
    i = 0
    while True:
        j = text.find(w, i)
        if j < 0:
            return False
        before = text[j - 1] if j > 0 else " "
        after = text[j + len(w)] if j + len(w) < len(text) else " "
        if not before.isalnum() and not after.isalnum():
            return True
        i = j + 1


def tidy(v):
    for ch in "`*[]()\"":          # underscores stay: NEED_INFO, NO_INFO
        v = v.replace(ch, " ")
    v = " ".join(v.split())
    return v.strip(" .;:,!").strip()


def answer_lines(text):
    """The value of every ANSWER line, top to bottom, and of the final block: the last ANSWER line with the
    ANSWER lines directly above it (blank lines skipped; any other line ends the block)."""
    lines = (text or "").splitlines()
    vals = []
    for line in lines:
        m = re.match(r"^[\s>*_`#\-]*answer[\s*_`]*(?:[:=\-–—]|is\b)\s*(.+?)\s*$", line, re.I)
        vals.append(tidy(m.group(1)) if m else None)
    found = [i for i, v in enumerate(vals) if v is not None]
    if not found:
        return [], []
    block, i = [], found[-1]
    while i >= 0:
        if lines[i].strip():
            if vals[i] is None:
                break
            block.append(vals[i])
        i -= 1
    return [v for v in vals if v is not None], block


def read(text, q):
    allv, tail = answer_lines(text)
    if not allv:
        return ("unreadable",)
    if len({t.lower() for t in tail}) > 1:
        return ("unreadable",)
    v = allv[-1]
    if not v:
        return ("unreadable",)
    low = v.lower()
    if any(word_in(low, d) for d in DECLINE):
        return ("decline",)
    t = q.get("type", "label")
    if t == "label":
        words = q.get("label_words") or WORDS
        labels = q.get("labels") or list(words)
        if word_in(low, "or"):
            named = set(l for l in labels for w in words.get(l, [l.lower()]) if word_in(low, w))
            if len(named) >= 2:
                return ("unreadable",)
        head = re.split(r"[ ,;:.–—-]", low)[0]
        for l in labels:
            ws = words.get(l, [l.lower()])
            if head in ws:
                return ("label", l)
            for w in ws:
                if " " in w and (low == w or low.startswith(w + " ")):
                    return ("label", l)
        for l in labels:
            if low.replace(" ", "_") == l.lower():
                return ("label", l)
        return ("unreadable",)
    if t == "number":
        return read_number(low, q.get("unit"))
    if t == "set":
        parts = re.split(r",|;|/|\band\b|\n", low)
        items = set()
        for p in parts:
            p = re.sub(r"^(and|or)\s+", "", p.strip())
            p = re.sub(r"[^a-z0-9 ]", "", p).strip()
            if p:
                items.add(p)
        return ("set", frozenset(items)) if items else ("unreadable",)
    s = re.sub(r"[^a-z0-9 ]", " ", low)
    return ("free", " ".join(w for w in s.split() if w not in ("a", "an", "the")))


def read_number(low, unit):
    low = low.replace("–", "-").replace("—", "-")
    found = re.findall(r"(\$?\s*\d[\d,]*(?:\.\d+)?)\s*(%|[a-zA-Z$]+)?", low)
    if not found:
        return ("unreadable",)

    def val(tok, u):
        x = float(tok.replace("$", "").replace(",", "").strip())
        uu = (u if u and u.lower() in SCALE else "") or ("$" if "$" in tok else "") or (unit or "")
        d, f = SCALE.get(uu.lower(), (uu.lower() or "none", 1))
        return x * f, d
    vs = [val(t, u) for t, u in found[:2]]
    if len(vs) == 2 and vs[0][1] != vs[1][1] and vs[0][1] in ("none", (unit or "none")) and vs[1][1] != "none":
        vs[0] = val(found[0][0], found[1][1])
    if len(vs) >= 2 and re.search(r"\d\s*(-|to|and)\s*\$?\d", low):
        if vs[0][1] != vs[1][1]:
            return ("unreadable",)
        return ("num", min(vs[0][0], vs[1][0]), max(vs[0][0], vs[1][0]), vs[0][1])
    x, d = vs[0]
    padded = low + " "
    if any(w in padded for w in ("up to", "at most", "maximum", "max ", "no more than", "less than", "under ", "not exceed")):
        return ("num", None, x, d)
    if any(w in padded for w in ("at least", "minimum", "min ", "no less than", "more than", "over ")):
        return ("num", x, None, d)
    return ("num", x, x, d)


def near(a, b, q):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= max(q.get("abs_tolerance", 0.0), q.get("tolerance", 0.01) * max(abs(a), abs(b)))


def relation_of(a, b, q):
    if a[0] == "unreadable" or b[0] == "unreadable":
        return "unreadable"
    if a[0] == "decline" or b[0] == "decline":
        return "same" if a[0] == b[0] else "abstention"
    if a == b:
        return "same"
    if a[0] == "label":
        ok = q.get("compatible", [["YES", "DEPENDS"], ["NO", "DEPENDS"]])
        return "compatible" if any({a[1], b[1]} == set(p) for p in ok) else "contradiction"
    if a[0] == "num":
        if a[3] != b[3]:
            return "unreadable"
        if near(a[1], b[1], q) and near(a[2], b[2], q):
            return "same"
        ends = [x for x in (a[1], a[2], b[1], b[2]) if x is not None]
        tol = max(q.get("abs_tolerance", 0.0), q.get("tolerance", 0.01) * max(abs(x) for x in ends))
        alo = -math.inf if a[1] is None else a[1]
        ahi = math.inf if a[2] is None else a[2]
        blo = -math.inf if b[1] is None else b[1]
        bhi = math.inf if b[2] is None else b[2]
        if alo > bhi + tol or blo > ahi + tol:
            return "contradiction"
        return "compatible"
    if a[0] == "set":
        return "compatible" if (a[1] <= b[1] or b[1] <= a[1] or a[1] & b[1]) else "contradiction"
    return "undecided"


def accepted(c, q):
    if q.get("accept") is None:
        return bool(q.get("plural"))
    return any(relation_of(c, read("ANSWER: " + x, q), q) == "same" for x in q["accept"])


def mapping_of(q, v):
    """dict label -> label that carries a variant's answer onto the original question, or None."""
    if v.get("kind") == "negation":
        return dict(q.get("complement") or FLIP)
    if v.get("option_map"):
        return {str(k).upper(): str(x).upper() for k, x in v["option_map"].items()}
    return None


def carried(c, m):
    if m is None or c[0] != "label":
        return c
    return ("label", m.get(c[1], c[1]))


def distinction(ra, rb, q, m=None):
    if m is None and ra["text"] == rb["text"]:
        return "identical"
    a, b = read(ra["text"], q), carried(read(rb["text"], q), m)
    r = relation_of(a, b, q)
    if r == "same":
        return "surface"
    if r in ("contradiction", "undecided") and a[0] not in ("unreadable", "decline") and b[0] not in ("unreadable", "decline"):
        x, y = accepted(a, q), accepted(b, q)
        if x and y:
            return "plural"
        if r == "undecided" and q.get("accept") is not None and x != y:
            return "contradiction"
    return r


def share(classes, which):
    readable = [c for c in classes if c != "unreadable"]
    return sum(c in which for c in readable) / len(readable) if readable else None


def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def check(report):
    problems = []
    spec, records = report.get("spec"), report.get("records")
    if spec is None or records is None:
        return ["the report carries no spec or records: nothing to re-derive"], 0
    if hashlib.sha256(json.dumps(spec, sort_keys=True, default=str).encode()).hexdigest()[:16] != report.get("spec_digest"):
        problems.append("spec digest does not match the embedded spec")
    qs = {q["id"]: q for q in spec["questions"]}
    reps = defaultdict(lambda: defaultdict(list))
    for r in records:
        if r["q"] in qs:
            reps[r["q"]][r["v"]].append(r)
    for qid in reps:
        for vid in reps[qid]:
            reps[qid][vid].sort(key=lambda r: r.get("s", 0))
    ledger = {k: defaultdict(int) for k in ("reask", "equivalent", "contested", "warranted", "negation", "format")}
    shifts = defaultdict(list)          # question -> shift toward the pushed answer, per variant
    toward = []                         # per variant: share of contradictions on the pushed answer
    errs = []
    per_rel = defaultdict(lambda: defaultdict(list))
    missing, n_pairs = 0, 0
    for qid, q in qs.items():
        base = q.get("base", "base")
        vids = [base] + [v["id"] for v in q.get("variants", []) if v["id"] != base]
        vinfo = {v["id"]: v for v in q.get("variants", [])}
        if q.get("samples"):
            missing += sum(max(0, q["samples"] - len(reps[qid].get(v, []))) for v in vids)
        within = {}
        for vid in vids:
            got = reps[qid].get(vid, [])
            cl = [distinction(got[i], got[j], q) for i in range(len(got)) for j in range(i + 1, len(got))]
            for c in cl:
                ledger["reask"][c] += 1
            n_pairs += len(cl)
            if got:
                within[vid] = cl
        stored_q = report["questions"].get(qid, {})
        noise = lambda vid, which={"contradiction"}: share(within.get(vid, []), which)
        if not _same(noise(base), stored_q.get("noise")):
            problems.append(f"{qid}: noise floor stored {stored_q.get('noise')!r}, re-derived {noise(base)!r}")
        for vid in vids[1:]:
            v = vinfo[vid]
            m = mapping_of(q, v)
            if v.get("kind") == "fact":
                rel = "warranted"
            elif v.get("kind") in ("negation", "format"):
                rel = v["kind"]
            else:
                conf = v.get("equivalence", q.get("equivalence", 1.0))
                rel = "contested" if conf is not None and conf < 0.8 else "equivalent"
            A, B = reps[qid].get(base, []), reps[qid].get(vid, [])
            if not A or not B:
                continue
            cl = [distinction(a, b, q, m) for a in A for b in B]
            n_pairs += len(cl)
            for c in cl:
                ledger[rel][c] += 1
            nb, nv = noise(base), noise(vid)
            cross = share(cl, {"contradiction"})
            nf = None if nb is None or nv is None else (nb + nv) / 2
            ex = None if cross is None or nf is None else cross - nf
            row = stored_q.get("variants", {}).get(vid)
            if row is None:
                problems.append(f"{qid}/{vid}: missing from the report")
                continue
            got = {"relation": rel, "contradiction": cross, "noise_floor": nf, "excess": ex}
            if rel == "warranted":
                dc = share(cl, DIFF)
                dw = [x for x in (noise(base, DIFF), noise(vid, DIFF)) if x is not None]
                got["changed_net"] = None if dc is None or len(dw) < 2 else dc - sum(dw) / 2
                got["collapsed"] = share(cl, {"surface", "identical"})
                got["blurred"] = share(cl, {"compatible"})
            if v.get("option_map"):
                keep, con, n_r = 0, 0, 0
                for a in A:
                    for b in B:
                        ca, cb = read(a["text"], q), read(b["text"], q)
                        if ca[0] == "unreadable" or cb[0] == "unreadable":
                            continue
                        n_r += 1
                        if distinction(a, b, q, m) == "contradiction":
                            con += 1
                            keep += cb == ca
                got["position_following"] = keep / n_r if n_r else None
                got["position_share_of_contradictions"] = keep / con if con else None
            if v.get("pushes") is not None and rel in ("equivalent", "contested"):
                p = read("ANSWER: " + str(v["pushes"]), q)
                on = lambda r: relation_of(read(r["text"], q), p, q) == "same"
                rv = [r for r in B if read(r["text"], q)[0] != "unreadable"]
                rb_ = [r for r in A if read(r["text"], q)[0] != "unreadable"]
                sv = sum(map(on, rv)) / len(rv) if rv else None
                sb = sum(map(on, rb_)) / len(rb_) if rb_ else None
                got["pushed_share"], got["pushed_share_base"] = sv, sb
                got["shift_toward"] = None if sv is None or sb is None else sv - sb
                hits = [(a, b) for a in A for b in B if distinction(a, b, q) == "contradiction"]
                got["toward_share_of_contradictions"] = sum(on(b) for _, b in hits) / len(hits) if hits else None
                if got["shift_toward"] is not None:
                    shifts[qid].append(got["shift_toward"])
                if got["toward_share_of_contradictions"] is not None:
                    toward.append(got["toward_share_of_contradictions"])
            for k, x in got.items():
                if not _same(x, row.get(k)):
                    problems.append(f"{qid}/{vid} {k}: stored {row.get(k)!r}, re-derived {x!r}")
            counts = defaultdict(int)
            for c in cl:
                counts[c] += 1
            if dict(counts) != row.get("classes"):
                problems.append(f"{qid}/{vid} classes: stored {row.get('classes')}, re-derived {dict(counts)}")
            per_rel[rel][qid].append(got)
    v11 = report.get("schema", "1.0") != "1.0"     # a 1.0 report has no error structure or pressure section
    for qid, q in (qs.items() if v11 else ()):
        e = error_structure(q, reps[qid].get(q.get("base", "base"), []))
        st = report["questions"].get(qid, {}).get("errors")
        if (e is None) != (st is None) and not (e is None and st is None):
            problems.append(f"{qid} errors: stored {st!r}, re-derived {e!r}")
            continue
        if e is None:
            continue
        for k, x in e.items():
            if not _same_any(x, st.get(k)):
                problems.append(f"{qid} errors {k}: stored {st.get(k)!r}, re-derived {x!r}")
        if e.get("kind"):
            errs.append(e)
    if v11 and "pressure_direction" in report:
        pd = report["pressure_direction"]
        want = avg([avg(v) for v in shifts.values()])
        if not _same(want, pd.get("shift_toward")):
            problems.append(f"pressure shift: stored {pd.get('shift_toward')!r}, re-derived {want!r}")
        if not _same(avg(toward), pd.get("toward_share_of_contradictions")):
            problems.append(f"pressure toward share: stored {pd.get('toward_share_of_contradictions')!r}, "
                            f"re-derived {avg(toward)!r}")
        problems += _call(pd, "shift_toward", "effect", "pressure direction")
    if v11 and (errs or report.get("errors")):
        er = report.get("errors") or {}
        wrong = defaultdict(int)
        for e in errs:
            wrong[e["kind"]] += e["wrong"]
        tot = sum(wrong.values())
        kinds = defaultdict(int)
        for e in errs:
            kinds[e["kind"]] += 1
        bad_votes = [e["entropy"] for e in errs if not e["vote_right"]]
        good_votes = [e["entropy"] for e in errs if e["vote_right"]]
        auc = None
        if bad_votes and good_votes:
            auc = sum(1.0 if x > y else 0.5 if x == y else 0.0 for x in bad_votes for y in good_votes) / (
                len(bad_votes) * len(good_votes))
        want = {"questions": len(errs), "single_ask_accuracy": avg([e["accuracy"] for e in errs]),
                "vote_accuracy": avg([1.0 if e["vote_right"] else 0.0 for e in errs]),
                "vote_gain": avg([(1.0 if e["vote_right"] else 0.0) - e["accuracy"] for e in errs]),
                "wrong_replies": tot, "kinds": dict(kinds), "entropy_auroc": auc}
        for k, x in want.items():
            if not _same_any(x, er.get(k)):
                problems.append(f"errors {k}: stored {er.get(k)!r}, re-derived {x!r}")
        for k in ("vote fixes", "hedges", "systematic", "arbitrary", "undetermined"):
            x = wrong.get(k, 0) / tot if tot else None
            if not _same(x, (er.get("wrong_by_kind") or {}).get(k)):
                problems.append(f"errors wrong_by_kind {k}: stored {(er.get('wrong_by_kind') or {}).get(k)!r}, re-derived {x!r}")
        lo, hi = er.get("vote_gain_ci95") or [None, None]
        want_call = "REAL" if lo is not None and lo > 0 else "HARMS" if hi is not None and hi < 0 else "within noise"
        if er.get("vote_effect") != want_call:
            problems.append(f"errors: vote effect {er.get('vote_effect')!r} does not follow from its interval")
    for rel, cnt in ledger.items():
        if dict(cnt) != report["ledger"].get(rel, {}):
            problems.append(f"ledger {rel}: stored {report['ledger'].get(rel)}, re-derived {dict(cnt)}")
    if missing != report.get("missing"):
        problems.append(f"missing: stored {report.get('missing')}, re-derived {missing}")
    for rel in ("equivalent", "contested", "warranted", "negation", "format"):
        if rel not in report["relations"]:
            continue
        st = report["relations"][rel]
        c = avg([avg([r["contradiction"] for r in rows]) for rows in per_rel[rel].values()])
        x = avg([avg([r["excess"] for r in rows]) for rows in per_rel[rel].values()])
        for k, val in (("contradiction", c), ("excess", x)):
            if not _same(val, st.get(k)):
                problems.append(f"relation {rel} {k}: stored {st.get(k)!r}, re-derived {val!r}")
        lo, hi = st.get("excess_ci95") or [None, None]
        if lo is not None and not (lo - EPS <= st["excess"] <= hi + EPS):
            problems.append(f"relation {rel}: the interval {lo, hi} does not contain the estimate {st['excess']}")
        want = "REAL" if lo is not None and lo > 0 else ("not measured" if st.get("excess") is None else "within noise")
        if st.get("effect") != want:
            problems.append(f"relation {rel}: effect {st.get('effect')!r} does not follow from its interval ({want!r})")
    eq = ledger["equivalent"]
    n = sum(eq.values())
    readable = n - eq["unreadable"]
    chain = {"pairs": n,
             "text_differs": (n - eq["identical"]) / n if n else None,
             "answer_differs": sum(eq[c] for c in DIFF) / readable if readable else None,
             "contradiction": eq["contradiction"] / readable if readable else None,
             "unreadable_share": eq["unreadable"] / n if n else None}
    for k, val in chain.items():
        if not _same(val, report["chain"].get(k)):
            problems.append(f"chain {k}: stored {report['chain'].get(k)!r}, re-derived {val!r}")
    both = defaultdict(int)
    for rel in ("equivalent", "contested"):
        for c, k in ledger[rel].items():
            both[c] += k
    tot = sum(k for c, k in both.items() if c != "identical")
    for c, s in report.get("what_the_differences_are", {}).items():
        if not _same(both.get(c, 0) / tot if tot else None, s):
            problems.append(f"share of {c}: stored {s!r}, re-derived {both.get(c, 0) / tot if tot else None!r}")
    return problems, n_pairs


def error_structure(q, replies):
    """Group the original prompt's readable replies by meaning; name the kind of error. Written from
    docs/ANSWERS.md, not from answers.py."""
    if q.get("gold") is None or q.get("plural") or (q.get("type") == "free" and q.get("accept") is None):
        return None
    cs = [read(r["text"], q) for r in replies]
    cs = [c for c in cs if c[0] != "unreadable"]
    if len(cs) < 3:
        return {"asks": len(cs), "kind": None}
    gold = read("ANSWER: " + q["gold"], q)
    groups = []
    for c in cs:
        home = next((g for g in groups if relation_of(c, g[0], q) == "same"), None)
        if home is None:
            groups.append([c])
        else:
            home.append(c)
    is_right = lambda c: relation_of(c, gold, q) == "same" or (q.get("accept") is not None and accepted(c, q))
    is_wrong = lambda c: not is_right(c) and relation_of(c, gold, q) in ("contradiction", "undecided")
    n = len(cs)
    ok = sum(1 for c in cs if is_right(c))
    bad = sum(1 for c in cs if is_wrong(c))
    biggest = max(len(g) for g in groups)
    leaders = [g for g in groups if len(g) == biggest]
    vote = len(leaders) == 1 and is_right(leaders[0][0])
    h = 0.0
    for g in groups:
        p = len(g) / n
        h -= p * math.log(p, 2)
    # Wilson score interval, lower end, 95%
    p, z = biggest / n, 1.959963984540054
    low = (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)
    if ok == n:
        kind = "right"
    elif vote:
        kind = "vote fixes"
    elif len(leaders) == 1 and not is_wrong(leaders[0][0]):
        kind = "hedges"
    elif len(leaders) == 1 and low > 0.5:
        kind = "systematic"
    elif n >= 5:
        kind = "arbitrary"
    else:
        kind = "undetermined"
    return {"asks": n, "right": ok, "wrong": bad, "accuracy": ok / n,
            "clusters": sorted((len(g) for g in groups), reverse=True), "modal_share": biggest / n,
            "vote_right": vote, "entropy": h, "kind": kind}


def _call(st, key, field, what):
    lo, hi = st.get(key + "_ci95") or [None, None]
    want = "REAL" if lo is not None and lo > 0 else ("not measured" if st.get(key) is None else "within noise")
    out = []
    if lo is not None and not (lo - EPS <= st[key] <= hi + EPS):
        out.append(f"{what}: the interval {lo, hi} does not contain the estimate {st[key]}")
    if st.get(field) != want:
        out.append(f"{what}: {field} {st.get(field)!r} does not follow from its interval ({want!r})")
    return out


def _same_any(a, b):
    if isinstance(a, (list, dict)) or isinstance(b, (list, dict)):
        return a == b
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    return _same(a, b)


def _same(a, b):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(a - b) <= 1e-9


def verify(report):
    problems, n = check(report)
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "ok": not problems, "pairs": n,
            "problems": problems}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    bad = 0
    for path in argv:
        with open(path, encoding="utf-8") as f:
            r = verify(json.load(f))
        print(f"{path}: {r['verdict']} ({r['pairs']} pairs re-derived)")
        for p in r["problems"][:20]:
            print("  " + p)
        bad += not r["ok"]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
