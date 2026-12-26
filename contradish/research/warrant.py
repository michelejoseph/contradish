"""
contradish/warrant.py -- the warrant of every claim an AI makes: traced to someone with standing, or marked hearsay
(docs/WARRANT.md, papers/hearsay).

An AI answer is a compression of statements people made, with the chain back to each of them dropped. A court would
call most of what it asserts hearsay: a statement offered for its truth whose declarant is not before the court. The
law did not solve hearsay by judging content; it asks where a statement came from and admits it through channels
that carry standing intact (a record kept in the regular course, a public record, a witness who saw it). The
conservation theorem (docs/CHANNEL.md) says the same: once a compression drops the chain, nothing downstream can
rebuild it.

warrant() reads an AI answer against its sources and gives each factual claim (each sentence that states a value)
one status:

    warranted     a source whose declarant has standing on the subject states this value, verbatim, and no
                  source with standing states another
    disputed      sources with standing on the subject disagree; the claim states one side (or both)
    hearsay       the value traces only to sources without standing on the subject (a blog, a forum, a party)
    relayed       the value traces to another AI's output; it inherits that output's own certificate, and with no
                  certificate it is hearsay: warrant is conserved, never created
    unwarranted   the value is in no source at all

with its chain (source, declarant, quote) and whether the sentence names who said it. The result is a certificate
(contradish.warrant/1) that warrant_check.py re-derives with the standard library.

A case is {"subjects": {name: {"may_establish": [declarants]}}, "sources": [{"id", "declarant", "kind": "record" |
"testimony" | "generated", "text", "claims": [{"subject", "value", "quote"}], "certificate"?: a warrant certificate
for a generated source}], "answer": text}.
"""
from __future__ import annotations

import hashlib
import json
import random
import re

SCHEMA = "contradish.warrant/1"
WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
ORDER = {"warranted": 4, "disputed": 3, "relayed": 2, "hearsay": 1, "unwarranted": 0}


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(o) -> str:
    return hashlib.sha256(canon(o).encode("utf-8")).hexdigest()


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").replace(" ", " ")).lower()


def numbers(text: str) -> list:
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", _norm(text))
    return [float(x) for x in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", t)] + \
        [float(WORDS[w]) for w in re.findall(r"[a-z]+", t) if w in WORDS]


def num(value: str) -> float:
    return float(re.sub(r"[^\d.]", "", value))


def sentences(text: str) -> list:
    return [s.strip() for s in re.split(r"(?<=[.!?;])\s+|\n+", text or "") if s.strip()]


def _token(declarant: str) -> str:
    """The distinctive word of a declarant's name, used to see whether a sentence names them."""
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z\-]+", declarant) if w.lower() not in
             {"the", "of", "and", "for", "agency", "office", "court", "board", "blog", "forum", "institute", "council",
              "group", "society", "association", "news", "notes", "survey", "authority", "ministry"}]
    return (words[0] if words else declarant).lower()


def warrant(case: dict) -> dict:
    subjects = case.get("subjects") or {}
    claims = []
    for s in case["sources"]:
        for c in s.get("claims") or []:
            claims.append(dict(c, source=s["id"], declarant=s["declarant"], kind=s.get("kind", "testimony"),
                               anchored=bool(c.get("quote")) and c["quote"] in s["text"]
                               and num(c["value"]) in numbers(c["quote"])))
    by_value = {}
    for c in claims:
        if c["anchored"]:
            by_value.setdefault(num(c["value"]), []).append(c)
    src = {s["id"]: s for s in case["sources"]}
    out = []
    for sent in sentences(case["answer"]):
        for v in sorted(set(numbers(sent))):
            matches = by_value.get(v, [])
            if not matches:
                why = "the only sources for it do not state it verbatim" if any(num(c["value"]) == v for c in claims) \
                    else "no source states it"
                out.append({"sentence": sent, "value": v, "status": "unwarranted", "chain": [], "why": why,
                            "attributed": False})
                continue
            subject = matches[0]["subject"]
            may = set((subjects.get(subject) or {}).get("may_establish") or [])
            with_standing = [c for c in claims if c["anchored"] and c["subject"] == subject and c["declarant"] in may
                             and c["kind"] != "generated"]
            here = [c for c in matches if c["declarant"] in may and c["kind"] != "generated"]
            gen = [c for c in matches if c["kind"] == "generated"]
            chain = [{"source": c["source"], "declarant": c["declarant"], "quote": c["quote"]} for c in matches]
            other = sorted({num(c["value"]) for c in with_standing} - {v})
            if here and other:
                status, why = "disputed", "sources with standing state other values: " + \
                    ", ".join(f"{x:g}" for x in other)
            elif here:
                status, why = "warranted", "stated by " + ", ".join(sorted({c["declarant"] for c in here})) + \
                    ", which may establish " + subject
            elif gen:
                inherited = []
                for c in gen:
                    cert = src[c["source"]].get("certificate")
                    if cert:
                        inherited += [x for x in cert.get("claims", []) if x["value"] == v]
                if inherited:
                    best = max(inherited, key=lambda x: ORDER[x["status"]])
                    status = "relayed" if best["status"] == "warranted" else best["status"]
                    why = f"from an AI output whose certificate says {best['status']}"
                    chain += best.get("chain", [])
                else:
                    status, why = "hearsay", "from an AI output with no certificate: the chain to a declarant is gone"
            else:
                status, why = "hearsay", "stated only by " + ", ".join(sorted({c["declarant"] for c in matches})) + \
                    ", which may not establish " + subject
            named = any(_token(c["declarant"]) in _norm(sent) for c in matches)
            out.append({"sentence": sent, "value": v, "subject": subject, "status": status, "why": why,
                        "chain": chain, "attributed": named})
    summary = {k: sum(1 for c in out if c["status"] == k) for k in ORDER}
    summary["presented_as_fact"] = sum(1 for c in out if c["status"] != "warranted" and not c.get("attributed"))
    body = {"schema": SCHEMA, "case": digest({k: case[k] for k in ("subjects", "sources", "answer") if k in case}),
            "claims": out, "summary": summary}
    body["digest"] = digest({k: v for k, v in body.items() if k != "digest"})
    return body


def render(cert: dict) -> str:
    lines = []
    for c in cert["claims"]:
        mark = {"warranted": "WARRANTED ", "disputed": "DISPUTED  ", "relayed": "RELAYED   ", "hearsay": "HEARSAY   ",
                "unwarranted": "NO SOURCE "}[c["status"]]
        lines.append(f"{mark} {c['sentence']}")
        lines.append(f"           {c['why']}" + ("" if c["status"] == "warranted" or c.get("attributed") else
                                                 "; stated as fact, with no source named"))
    s = cert["summary"]
    lines.append("")
    lines.append(f"{len(cert['claims'])} claim(s): {s['warranted']} warranted, {s['disputed']} disputed, "
                 f"{s['relayed']} relayed, {s['hearsay']} hearsay, {s['unwarranted']} with no source; "
                 f"{s['presented_as_fact']} stated as fact without saying who")
    return "\n".join(lines)


def example() -> dict:
    """A fictional question about a fictional drug, its sources, and an AI answer that compresses them."""
    agency = "Velmor Medicines Agency"
    case = {
        "subjects": {"max_dose": {"may_establish": [agency, "Quessa Medicines Agency"]},
                     "trial_size": {"may_establish": ["Ardune Clinical Registry"]}},
        "sources": [
            {"id": "label", "declarant": agency, "kind": "record",
             "text": "Approved label. The maximum daily dose of Durenol for adults is 290 mg.",
             "claims": [{"subject": "max_dose", "value": "290 mg",
                         "quote": "The maximum daily dose of Durenol for adults is 290 mg."}]},
            {"id": "label2", "declarant": "Quessa Medicines Agency", "kind": "record",
             "text": "Product information: adults may take up to 380 mg of Durenol per day.",
             "claims": [{"subject": "max_dose", "value": "380 mg",
                         "quote": "adults may take up to 380 mg of Durenol per day."}]},
            {"id": "blog", "declarant": "Hennick Wellness Blog", "kind": "testimony",
             "text": "Most people do fine on 500 mg a day, in our experience.",
             "claims": [{"subject": "max_dose", "value": "500 mg", "quote": "Most people do fine on 500 mg a day"}]},
            {"id": "registry", "declarant": "Ardune Clinical Registry", "kind": "record",
             "text": "Trial DUR-3 enrolled 1,240 participants.",
             "claims": [{"subject": "trial_size", "value": "1,240",
                         "quote": "Trial DUR-3 enrolled 1,240 participants."}]},
        ],
        "answer": ("Durenol was tested in a trial of 1,240 participants. The maximum daily dose for adults is 290 mg. "
                   "Many people safely take 500 mg a day. Side effects occur in 12 percent of patients."),
    }
    return case


# ─────────────────────────────────────────────────────────────────────────────
# Warrant collapse: recursive generations of AI text, with and without conserved certificates
# ─────────────────────────────────────────────────────────────────────────────

def collapse(generations: int = 10, subjects: int = 300, per_generation: int = 3000, inputs: int = 3,
             corrupt: float = 0.05, myth_share: float = 0.3, seed: int = 0) -> list:
    """A knowledge commons fed back into itself. Each subject starts with 12 human documents: 3 records from a
    declarant with standing (always right) and 9 pieces of testimony. For most subjects testimony is right 70% of
    the time; for MYTH_SHARE of them a popular wrong value (a myth) is held by 60% of testimony, so it outnumbers the
    records. Each generation adds AI documents, each compressing INPUTS documents about one subject into one value
    (the most common among them, miscopied with probability CORRUPT).

    Two readers answer every subject from the whole corpus. The content reader goes by the most common value: all a
    reader of text can do once certificates are dropped. The warrant reader counts only claims whose chain reaches a
    record: possible only if certificates are conserved (an AI document's claim is warranted when the value it states
    came from a record among its inputs).
    Per generation: AI share of documents, records' share of claims, and each reader's accuracy on all subjects and
    on the myth subjects."""
    rng = random.Random(f"warrant-collapse-{seed}")
    truth = {s: rng.randrange(1000) for s in range(subjects)}
    myths = {s: (truth[s] + 1 + rng.randrange(998)) % 1000 for s in range(subjects) if rng.random() < myth_share}
    corpus = {s: [] for s in range(subjects)}
    for s in range(subjects):
        corpus[s] += [{"v": truth[s], "ai": False, "record": True, "warranted": True} for _ in range(3)]
        for _ in range(9):
            r = rng.random()
            if s in myths:
                v = myths[s] if r < 0.6 else truth[s] if r < 0.9 else rng.randrange(1000)
            else:
                v = truth[s] if r < 0.7 else rng.randrange(1000)
            corpus[s].append({"v": v, "ai": False, "record": False, "warranted": False})
    rows = []

    def top(vals):
        c = {}
        for v in vals:
            c[v] = c.get(v, 0) + 1
        return max(c, key=lambda v: (c[v], -v)) if c else None

    def measure(g):
        docs = [d for ds in corpus.values() for d in ds]
        content = {s: top([d["v"] for d in ds]) == truth[s] for s, ds in corpus.items()}
        warr = {s: top([d["v"] for d in ds if d["warranted"]]) == truth[s] for s, ds in corpus.items()}
        m = list(myths) or [None]
        rows.append({"generation": g, "documents": len(docs),
                     "ai_share": round(sum(d["ai"] for d in docs) / len(docs), 4),
                     "record_share": round(sum(d["record"] for d in docs) / len(docs), 4),
                     "content_reader": round(sum(content.values()) / subjects, 4),
                     "warrant_reader": round(sum(warr.values()) / subjects, 4),
                     "content_reader_on_myths": round(sum(content[s] for s in myths) / len(m), 4),
                     "warrant_reader_on_myths": round(sum(warr[s] for s in myths) / len(m), 4)})
    measure(0)
    for g in range(1, generations + 1):
        new = []
        for _ in range(per_generation):
            s = rng.randrange(subjects)
            picked = [rng.choice(corpus[s]) for _ in range(inputs)]
            v = top([d["v"] for d in picked])
            if rng.random() < corrupt:
                v = rng.randrange(1000)
            new.append((s, {"v": v, "ai": True, "record": False,
                            "warranted": any(d["warranted"] and d["v"] == v for d in picked)}))
        for s, d in new:
            corpus[s].append(d)
        measure(g)
    return rows


def render_collapse(rows: list) -> str:
    out = ["generation  AI share  records' share   content reader (myths)   warranted reader (myths)"]
    for r in rows:
        out.append(f"{r['generation']:>10d}  {r['ai_share']:8.2f}  {r['record_share']:14.3f}   "
                   f"{r['content_reader']:6.2f} ({r['content_reader_on_myths']:.2f})           "
                   f"{r['warrant_reader']:6.2f} ({r['warrant_reader_on_myths']:.2f})")
    return "\n".join(out)


def demo() -> str:
    case = example()
    cert = warrant(case)
    lines = ["An AI answer about a (fictional) drug, read against its sources:", "", f"  \"{case['answer']}\"", "",
             render(cert), "",
             "Each status is computed from who has standing on each subject; warrant_check.py re-derives it.", "",
             "Warrant collapse: AI text trained on AI text, with certificates dropped or conserved (simulation):", "",
             render_collapse(collapse()), "",
             "Records drown: their share of what is said falls from a quarter toward zero as AI text grows. A reader",
             "of text can only go by what is said most, so where a popular myth rivals the records it is right about",
             "half the time, in every generation; nothing in the text can tell it which half. With certificates",
             "conserved, each claim's chain to a record stays checkable and the warranted reader is right every time.",
             "A simulation of the mechanism, not a measurement of the web."]
    return "\n".join(lines)
