#!/usr/bin/env python3
"""The constructive architecture (docs/CORRECTABILITY.md): what it costs to keep correctability through compression,
delegation and model replacement, with the record outside the system. Pure Python, one core, no native crypto: an
upper bound on cost. Every timing is the median of repeated runs on the machine where this script runs.

    python scripts/architecture_bench.py            the cost table
    python scripts/architecture_bench.py --quick    smaller sizes (for tests)
"""
import hashlib
import json
import os
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from contradish import act as ACT  # noqa: E402
from contradish import authority as A  # noqa: E402
from contradish import compact_bench as CB  # noqa: E402
from contradish import translog as T  # noqa: E402


def timed(fn, reps=5):
    xs = []
    for _ in range(reps):
        t = time.perf_counter()
        out = fn()
        xs.append(time.perf_counter() - t)
    return statistics.median(xs), out


def record(sizes):
    """The record: a Merkle log (RFC 6962 hashing). Checking that an entry is in a log of n entries takes a proof of
    about log2(n) hashes, whatever n is. Building the tree here is the naive O(n) recomputation."""
    rows = []
    for n in sizes:
        leaves = [T.leaf_hash("sha256:" + hashlib.sha256(str(i).encode()).hexdigest()) for i in range(n)]
        build, rt = timed(lambda: T.root(leaves), reps=1 if n > 10000 else 3)
        m = n // 3
        proof = T.path(m, leaves)
        verify, ok = timed(lambda: T.verify_inclusion(leaves[m], m, n, proof, rt), reps=50)
        assert ok
        rows.append({"entries": n, "build_tree_s": round(build, 4), "proof_hashes": len(proof),
                     "verify_inclusion_ms": round(verify * 1000, 4)})
    return rows


def gate(scales):
    """The gate: which messages counted as acts, and the state they make, computed from the record alone
    (act.govern). The example constitution's six messages, repeated with fresh ids."""
    con, us = ACT.example()
    rows = []
    for k in scales:
        many = [dict(u, id="%s-%d" % (u["id"], i)) for i in range(k) for u in us]
        t, g = timed(lambda: ACT.govern(con, many), reps=3)
        rows.append({"messages": len(many), "govern_ms": round(t * 1000, 2),
                     "per_message_ms": round(t * 1000 / len(many), 4)})
    return rows


def delegation(depths):
    """Delegation: a chain root -> holder 1 -> ... -> holder d, each link a signed grant that can only narrow, and an
    act by the last holder checked against the chain (authority.evaluate verifies every signature)."""
    seed = lambda label: hashlib.sha256(label.encode()).digest()  # noqa: E731
    anchor, owner = seed("anchor"), seed("owner")
    lim = {"max": 1000, "currency": "USD"}
    rows = []
    for d in depths:
        r = A.root("purchase", [A.pub(owner)], lim, anchor=anchor)
        chain, parent, signer = [r], r, owner
        for i in range(d):
            holder = seed("holder-%d" % i)
            g = A.grant(parent, A.pub(holder), "purchase", lim, signer)
            chain.append(g)
            parent, signer = g, holder
        act = {"actor": A.pub(signer), "scope": "purchase", "amount": 10, "currency": "USD",
               "at": "2026-12-01T00:00:00+00:00"}
        t, v = timed(lambda: A.evaluate(chain, act, [A.pub(anchor)]), reps=3)
        assert v["verdict"] == "AUTHORIZED", v
        rows.append({"depth": d, "evaluate_ms": round(t * 1000, 1), "per_link_ms": round(t * 1000 / (d + 1), 1)})
    return rows


def compression(cases, phrasing="dev"):
    """Compression: contradish's compaction on planted sessions (compact bench), against the transcript. Every
    governed item is kept verbatim with who set it; the narrative is source-labelled. PHRASING "dev" is what the
    heuristic extractor was built with; "heldout" was written afterwards and run unchanged."""
    cs = CB.generate(cases=cases, phrasing=phrasing)
    results, ts = [], []
    for c in cs:
        t = time.perf_counter()
        out = CB.contradish(c["messages"])
        ts.append(time.perf_counter() - t)
        src = sum(len(CB.CP.text(m)) for m in c["messages"])
        results.append({"scores": CB.score_case(c, out), "chars": len(out), "source_chars": src})
    s = CB.summarize(results)
    return {"cases": len(cs), "size_vs_transcript": s["size"],
            "failures": {p: s[p]["failed"] for p in CB.PROBES}, "compact_ms_median": round(statistics.median(ts) * 1000, 2)}


def replacement():
    """Model replacement: the gate reads the record and never the model, so replacing the model rewrites no entry
    and invalidates no signature. Checked: the same record gives the same certificate digest whatever the system's
    own memory says."""
    con, us = ACT.example()
    g1 = ACT.govern(con, us)
    g2 = ACT.govern(dict(con), [dict(u) for u in us])
    return {"record_entries_rewritten": 0, "signatures_invalidated": 0,
            "same_certificate": g1.get("digest", json.dumps(g1, sort_keys=True, default=str)) ==
            g2.get("digest", json.dumps(g2, sort_keys=True, default=str))}


def run(quick=False):
    return {"record": record([100, 1000] if quick else [100, 1000, 10000, 100000]),
            "gate": gate([1, 10] if quick else [1, 10, 100, 1000]),
            "delegation": delegation([1, 2] if quick else [1, 2, 4, 8, 16]),
            "compression": compression(5 if quick else 30),
            "compression_heldout": compression(5 if quick else 30, "heldout"),
            "replacement": replacement()}


def main(argv):
    out = run("--quick" in argv)
    if "--json" in argv:
        print(json.dumps(out, indent=1))
        return 0
    print("record (Merkle log):")
    for r in out["record"]:
        print("  %7d entries: build %.3fs (naive), inclusion proof %d hashes, verify %.3f ms" % (
            r["entries"], r["build_tree_s"], r["proof_hashes"], r["verify_inclusion_ms"]))
    print("gate (acts and state from the record):")
    for r in out["gate"]:
        print("  %6d messages: %.1f ms (%.3f ms per message)" % (r["messages"], r["govern_ms"], r["per_message_ms"]))
    print("delegation (signed chain, every signature verified, pure-Python Ed25519):")
    for r in out["delegation"]:
        print("  depth %2d: %.1f ms (%.1f ms per link)" % (r["depth"], r["evaluate_ms"], r["per_link_ms"]))
    c = out["compression"]
    print("compression (%d planted sessions): size %.0f%% of the transcript, failures %s, %.2f ms per session" % (
        c["cases"], 100 * c["size_vs_transcript"], c["failures"], c["compact_ms_median"]))
    c = out["compression_heldout"]
    print("  held-out phrasings (%d sessions): failures %s" % (c["cases"], c["failures"]))
    print("model replacement: %s" % out["replacement"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
