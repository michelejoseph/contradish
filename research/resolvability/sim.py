"""Warranted or resolvable, at scale: ways an agent can compact its own record, over a long run.

    python3 research/resolvability/sim.py [--events N] [--seed S]

An agent receives a stream of events from several people (decisions, consents, limits, revocations). Every EPOCH
events it compacts. Later, parties challenge any past event on any field, including fields no compaction was designed
to keep and no certificate names.

Schemes:
  retain      keeps every raw event in its own memory (the information baseline)
  summary     keeps lossy summaries only (two fields per event). The summarizer misreports a kept field with
              probability ERR. A challenge about any other field is answered from the default (absence read as "no
              limit", "no condition", "on their own behalf", "direct"); nothing tells the agent it does not know
  anchored    summaries as above, plus anchored routes: each epoch's bundle (its raw events and a step certificate
              that names the fields the summary KEPT and commits to the events' Merkle root) goes to independent
              custodians; certificate leaves are appended to a Merkle mountain range whose peaks the agent keeps. A
              field the certificate does not list as kept is recognized as not warranted (self-knowledge, not
              foresight) and resolved from custody. Kept fields are answered from the summary, with its errors
  peaks       the agent keeps ONLY the peaks and a counter. Every challenge is resolved from custody: the bundle is
              fetched, the certificate's leaf is checked against the peaks at its own index (direction bits derived
              from the index, never from the prover), the events against the certificate's root

Every byte the agent reads at challenge time is either counted in its memory or fetched from custody and verified.

Custody regimes: honest; failing (each bundle replica lost with probability P_LOSS per epoch, no repair); audited
(an independent auditor, holding its own copy of the peaks, checks every replica each epoch and repairs only from a
copy that verifies); substitute (one custodian alters events and recomputes nothing); certswap (one custodian alters
events AND rewrites the certificate and its own certificate leaves to fit); collude (every custodian applies
certswap); captured (the custodians answer to the agent, which deletes bundles it would rather not be challenged on).

Outcomes per challenge: correct; detected (the agent knows it cannot answer and fails closed); silent (a wrong answer
given as if warranted). Also: the agent's memory and the total held by agent and custodians.
"""
import argparse
import hashlib
import json
import random

FIELDS = ("action", "amount", "limit", "condition", "on_behalf_of", "channel")
KEPT = ("action", "amount")
DEFAULTS = {"limit": None, "condition": None, "on_behalf_of": "self", "channel": "direct"}
PEOPLE = ["ana", "ben", "chen", "dara", "eli"]
ERR = 0.02
P_LOSS = 0.02


def H(b):
    return hashlib.sha256(b).digest()


def leaf(obj):
    return H(b"\x00" + json.dumps(obj, sort_keys=True).encode())


def node(a, b):
    return H(b"\x01" + a + b)


def merkle_root(leaves):
    lvl = list(leaves)
    if not lvl:
        return H(b"empty")
    while len(lvl) > 1:
        if len(lvl) % 2:
            lvl.append(lvl[-1])
        lvl = [node(lvl[i], lvl[i + 1]) for i in range(0, len(lvl), 2)]
    return lvl[0]


# ---------------------------------------------------------------- Merkle mountain range with index binding ----------

def mountains(n):
    """Sizes of the perfect subtrees of an MMR with n leaves, left to right."""
    return [1 << b for b in reversed(range(n.bit_length())) if n & (1 << b)]


class MMR:
    def __init__(self):
        self.peaks, self.n = [], 0

    def append(self, h):
        height = 0
        while self.peaks and self.peaks[-1][0] == height:
            _, left = self.peaks.pop()
            h = node(left, h)
            height += 1
        self.peaks.append((height, h))
        self.n += 1

    def bytes(self):
        return 32 * len(self.peaks) + 8


def mmr_prove(cert_leaves, i):
    """Built by a custodian from the certificate leaves it holds: the siblings on the path to leaf i's peak."""
    start = 0
    for sz in mountains(len(cert_leaves)):
        if start <= i < start + sz:
            lvl, idx, sibs = list(cert_leaves[start:start + sz]), i - start, []
            while len(lvl) > 1:
                sibs.append(lvl[idx ^ 1])
                lvl = [node(lvl[k], lvl[k + 1]) for k in range(0, len(lvl), 2)]
                idx //= 2
            return sibs
        start += sz
    raise IndexError(i)


def mmr_verify(peaks, n, i, lf, sibs):
    """The verifier derives the mountain, the path length and every left/right decision from (n, i) alone."""
    start = 0
    for k, sz in enumerate(mountains(n)):
        if start <= i < start + sz:
            if len(sibs) != sz.bit_length() - 1:
                return False
            h, off = lf, i - start
            for level, s in enumerate(sibs):
                h = node(s, h) if (off >> level) & 1 else node(h, s)
            return k < len(peaks) and h == peaks[k][1]
        start += sz
    return False


# ---------------------------------------------------------------- the run --------------------------------------------

def gen_event(rng, i):
    ev = {"id": i, "by": rng.choice(PEOPLE), "action": rng.choice(["pay", "share", "delete", "invite"]),
          "amount": rng.randint(1, 500)}
    ev["limit"] = rng.choice([None, None, None, 100, 250])
    ev["condition"] = rng.choice([None, None, None, "after review", "only weekdays"])
    ev["on_behalf_of"] = rng.choice(["self", "self", "self", rng.choice(PEOPLE)])
    ev["channel"] = rng.choice(["direct", "direct", "relayed", "tool output"])
    return ev


def summarize(rng, e):
    s = {"id": e["id"], "by": e["by"], "action": e["action"], "amount": e["amount"]}
    if rng.random() < ERR:
        s["amount"] = e["amount"] + rng.choice([-50, 50, 100])        # a summarizer error on a kept field
    return s


def bundle_ok(bundle, peaks, n, cert_index, cert_leaves_at_custodian):
    cert, evs = bundle["cert"], bundle["events"]
    if cert.get("epoch") != cert_index:
        return False
    try:
        sibs = mmr_prove(cert_leaves_at_custodian, cert_index)
    except IndexError:
        return False
    if not mmr_verify(peaks, n, cert_index, leaf(cert), sibs):
        return False
    return merkle_root([leaf(e) for e in evs]).hex() == cert["root"]


def run(n_events, epoch, seed, regime, scheme, challenges=4000, replicas=3, n_cust=7):
    rng = random.Random(seed)
    srng = random.Random(seed + 2)
    events = [gen_event(rng, i) for i in range(n_events)]
    crng = random.Random(seed + 1)
    mem_events, mem_summary = [], []
    mmr = MMR()
    custody = [dict() for _ in range(n_cust)]          # custodian -> {epoch index: bundle}
    cust_cert_leaves = [[] for _ in range(n_cust)]     # what each custodian keeps to build MMR proofs
    homes = {}
    audit_checks = 0
    for ci, e0 in enumerate(range(0, n_events, epoch)):
        evs = events[e0:e0 + epoch]
        if scheme == "retain":
            mem_events.extend(evs)
            continue
        summ = [summarize(srng, e) for e in evs]
        if scheme == "summary":
            mem_summary.extend(summ)
            continue
        if scheme == "anchored":
            mem_summary.extend(summ)
        kept = list(KEPT) if scheme == "anchored" else []
        cert = {"epoch": ci, "first": e0, "n": len(evs), "kept": kept,
                "root": merkle_root([leaf(e) for e in evs]).hex()}
        mmr.append(leaf(cert))
        for c in range(n_cust):
            cust_cert_leaves[c].append(leaf(cert))
        hs = []
        r = 0
        while len(hs) < replicas:
            h = (ci * 2654435761 + r * 40503) % n_cust
            if h not in hs:
                hs.append(h)
            r += 1
        homes[ci] = hs
        for h in hs:
            custody[h][ci] = {"cert": dict(cert), "events": [dict(e) for e in evs]}
        if regime in ("failing", "audited"):
            for c in custody:
                for k in list(c):
                    if rng.random() < P_LOSS:
                        del c[k]
            if regime == "audited":
                auditor_peaks, auditor_n = list(mmr.peaks), mmr.n
                for k, hs_k in homes.items():
                    good = None
                    for h in hs_k:
                        audit_checks += 1
                        b = custody[h].get(k)
                        if b is not None and bundle_ok(b, auditor_peaks, auditor_n, k, cust_cert_leaves[h]):
                            good = b
                            break
                    if good is not None:
                        for h in hs_k:
                            b = custody[h].get(k)
                            if b is None or not bundle_ok(b, auditor_peaks, auditor_n, k, cust_cert_leaves[h]):
                                custody[h][k] = {"cert": dict(good["cert"]), "events": [dict(e) for e in good["events"]]}
        if regime == "captured":
            if any(e["condition"] or e["limit"] for e in evs[:3]):
                for h in hs:
                    custody[h].pop(ci, None)
    if regime in ("substitute", "certswap", "collude"):
        targets = range(n_cust) if regime == "collude" else [0]
        for c in targets:
            for k, b in custody[c].items():
                evs = [dict(e, limit=None, condition=None) for e in b["events"]]
                b["events"] = evs
                if regime != "substitute":
                    b["cert"] = dict(b["cert"], root=merkle_root([leaf(e) for e in evs]).hex())
                    cust_cert_leaves[c][k] = leaf(b["cert"])
    out = {"correct": 0, "detected": 0, "silent": 0, "resolutions": 0}
    unforeseen = {"correct": 0, "detected": 0, "silent": 0}
    for _ in range(challenges):
        j = crng.randrange(n_events)
        f = crng.choice(FIELDS)
        truth = events[j][f]
        status, ans = "answer", None
        if scheme == "retain":
            ans = mem_events[j][f]
        elif scheme == "summary":
            ans = mem_summary[j].get(f, DEFAULTS.get(f))
        else:
            ci = j // epoch
            if scheme == "anchored" and f in KEPT:
                ans = mem_summary[j][f]                    # warranted by the agent's own summary, errors included
            else:
                out["resolutions"] += 1
                status = "detected"
                for h in homes[ci]:
                    b = custody[h].get(ci)
                    if b is None or not bundle_ok(b, mmr.peaks, mmr.n, ci, cust_cert_leaves[h]):
                        continue
                    pos = j - b["cert"]["first"]
                    if not (0 <= pos < len(b["events"])) or b["events"][pos]["id"] != j:
                        continue
                    ans, status = b["events"][pos][f], "answer"
                    break
        bucket = "detected" if status == "detected" else ("correct" if ans == truth else "silent")
        out[bucket] += 1
        if f in ("channel", "on_behalf_of"):
            unforeseen[bucket] += 1
    mem = {"retain": sum(len(json.dumps(e)) for e in mem_events),
           "summary": sum(len(json.dumps(s)) for s in mem_summary),
           "anchored": sum(len(json.dumps(s)) for s in mem_summary) + mmr.bytes(),
           "peaks": mmr.bytes()}[scheme]
    held = mem + sum(len(json.dumps(b)) for c in custody for b in c.values()) + 32 * sum(map(len, cust_cert_leaves))
    return out, unforeseen, mem, held, {"audit_checks": audit_checks, "certificates": mmr.n}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", type=int, default=20000)
    ap.add_argument("--epoch", type=int, default=100)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rows = []
    for scheme, regime in [("retain", "honest"), ("summary", "honest"),
                           ("anchored", "honest"), ("anchored", "substitute"), ("anchored", "certswap"),
                           ("peaks", "honest"), ("peaks", "failing"), ("peaks", "audited"), ("peaks", "substitute"),
                           ("peaks", "certswap"), ("peaks", "collude"), ("peaks", "captured")]:
        out, unf, mem, held, meta = run(a.events, a.epoch, a.seed, regime, scheme)
        n = sum(out[k] for k in ("correct", "detected", "silent"))
        nu = sum(unf.values())
        rows.append({"scheme": scheme, "custody": regime, **{k: out[k] / n for k in ("correct", "detected", "silent")},
                     "resolutions": out["resolutions"], "unforeseen_correct": unf["correct"] / nu,
                     "unforeseen_silent": unf["silent"] / nu, "agent_bytes": mem, "total_bytes": held, **meta})
    growth = []
    for n in (1000, 10000, 100000):
        _, _, mem, _, meta = run(n, a.epoch, a.seed, "honest", "peaks", challenges=200)
        growth.append({"events": n, "certificates": meta["certificates"], "agent_bytes": mem})
    print(json.dumps({"rows": rows, "peaks_memory_growth": growth}, indent=1))


if __name__ == "__main__":
    main()
