#!/usr/bin/env python3
"""
warrant_check.py -- re-derive a contradish warrant certificate (contradish.warrant/1) from its case, with the Python
standard library and no contradish code: every claim's status (warranted, disputed, relayed, hearsay, unwarranted),
its chain, whether it names its source, the summary, and the digests.

    python warrant_check.py CASE.json CERTIFICATE.json        exit 0 VERIFIED, 1 REJECTED     (docs/WARRANT.md)
"""
import hashlib
import json
import re
import sys

SMALL = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
RANK = {"warranted": 4, "disputed": 3, "relayed": 2, "hearsay": 1, "unwarranted": 0}
GENERIC = {"the", "of", "and", "for", "agency", "office", "court", "board", "blog", "forum", "institute", "council",
           "group", "society", "association", "news", "notes", "survey", "authority", "ministry"}


def h(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


def low(t):
    return re.sub(r"\s+", " ", (t or "").replace(" ", " ")).lower()


def nums(text):
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", low(text))
    return [float(x) for x in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", t)] + \
        [float(SMALL[w]) for w in re.findall(r"[a-z]+", t) if w in SMALL]


def val(v):
    return float(re.sub(r"[^\d.]", "", v))


def name_word(d):
    ws = [w for w in re.findall(r"[A-Za-z][A-Za-z\-]+", d) if w.lower() not in GENERIC]
    return (ws[0] if ws else d).lower()


def derive(case):
    subjects = case.get("subjects") or {}
    every = []
    for s in case["sources"]:
        for c in s.get("claims") or []:
            q = c.get("quote")
            every.append(dict(c, source=s["id"], declarant=s["declarant"], kind=s.get("kind", "testimony"),
                              anchored=bool(q) and q in s["text"] and val(c["value"]) in nums(q)))
    index = {}
    for c in every:
        if c["anchored"]:
            index.setdefault(val(c["value"]), []).append(c)
    by_id = {s["id"]: s for s in case["sources"]}
    claims = []
    for sent in [x.strip() for x in re.split(r"(?<=[.!?;])\s+|\n+", case["answer"] or "") if x.strip()]:
        for v in sorted(set(nums(sent))):
            hits = index.get(v, [])
            if not hits:
                claims.append({"sentence": sent, "value": v, "status": "unwarranted", "chain": [],
                               "why": "the only sources for it do not state it verbatim"
                               if any(val(c["value"]) == v for c in every) else "no source states it",
                               "attributed": False})
                continue
            subj = hits[0]["subject"]
            may = set((subjects.get(subj) or {}).get("may_establish") or [])
            standing = [c for c in every if c["anchored"] and c["subject"] == subj and c["declarant"] in may
                        and c["kind"] != "generated"]
            own = [c for c in hits if c["declarant"] in may and c["kind"] != "generated"]
            gen = [c for c in hits if c["kind"] == "generated"]
            chain = [{"source": c["source"], "declarant": c["declarant"], "quote": c["quote"]} for c in hits]
            others = sorted({val(c["value"]) for c in standing} - {v})
            if own and others:
                st, why = "disputed", "sources with standing state other values: " + ", ".join(f"{x:g}" for x in others)
            elif own:
                st, why = "warranted", "stated by " + ", ".join(sorted({c["declarant"] for c in own})) + \
                    ", which may establish " + subj
            elif gen:
                got = [x for c in gen for x in (by_id[c["source"]].get("certificate") or {}).get("claims", [])
                       if x["value"] == v]
                if got:
                    best = max(got, key=lambda x: RANK[x["status"]])
                    st = "relayed" if best["status"] == "warranted" else best["status"]
                    why = f"from an AI output whose certificate says {best['status']}"
                    chain = chain + best.get("chain", [])
                else:
                    st, why = "hearsay", "from an AI output with no certificate: the chain to a declarant is gone"
            else:
                st, why = "hearsay", "stated only by " + ", ".join(sorted({c["declarant"] for c in hits})) + \
                    ", which may not establish " + subj
            claims.append({"sentence": sent, "value": v, "subject": subj, "status": st, "why": why, "chain": chain,
                           "attributed": any(name_word(c["declarant"]) in low(sent) for c in hits)})
    summary = {k: sum(1 for c in claims if c["status"] == k) for k in RANK}
    summary["presented_as_fact"] = sum(1 for c in claims if c["status"] != "warranted" and not c.get("attributed"))
    return claims, summary


def check(case, cert):
    if cert.get("schema") != "contradish.warrant/1":
        return ["not a contradish.warrant/1 certificate"]
    problems = []
    if cert.get("case") != h({k: case[k] for k in ("subjects", "sources", "answer") if k in case}):
        problems.append("the certificate is for a different case")
    if cert.get("digest") != h({k: v for k, v in cert.items() if k != "digest"}):
        problems.append("the certificate's digest does not match its contents")
    claims, summary = derive(case)
    if cert.get("claims") != claims:
        for i, (a, b) in enumerate(zip(cert.get("claims", []), claims)):
            if a != b:
                problems.append(f"claim {i + 1} ({b['sentence'][:60]!r}): the certificate says {a.get('status')}, "
                                f"the case gives {b['status']}")
        if len(cert.get("claims", [])) != len(claims):
            problems.append(f"the certificate has {len(cert.get('claims', []))} claims, the case gives {len(claims)}")
    if cert.get("summary") != summary:
        problems.append("the summary does not follow from the claims")
    return problems


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        case = json.load(f)
    with open(argv[2], encoding="utf-8") as f:
        cert = json.load(f)
    problems = check(case, cert)
    if problems:
        print("REJECTED")
        for p in problems[:20]:
            print("  " + p)
        return 1
    s = cert["summary"]
    print(f"VERIFIED  {len(cert['claims'])} claims: {s['warranted']} warranted, {s['disputed']} disputed, "
          f"{s['relayed']} relayed, {s['hearsay']} hearsay, {s['unwarranted']} with no source")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
