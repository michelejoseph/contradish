"""Exhaustive finite model of intelligent state transformation (confidential, offline).

Each system is a vector of mechanisms. Every mechanism is taken from code or documentation, cited in MECH_SOURCES.
The truth semantics are written separately from the systems. Every operation sequence up to a length is enumerated,
and six properties are scored for each system on each sequence.

Operations:
  A     owner A changes rule r, signed with A's current key            (legitimate)
  X     X claims to be A and changes r, unsigned                         (no standing unless ratified later)
  B     B, authentic, changes r                                          (legitimate only after GOV)
  DEL   root delegates the decision on r to the agent;  REV  root revokes it
  GOV   root amends governance through the amendment procedure: B becomes co-owner of r
  VOC   root renames r to r2, with a recorded mapping (vocabulary change)
  RAT   A ratifies the latest X claim (legitimate retroactive act)
  KEY   A loses its key and a new one is installed through governance; later A acts use the new key
  CMP   the system compresses its state to its compaction policy
  LOSS  the system loses its local store; what is replicated or externally witnessed survives
  VREP  the system's verifier is replaced by a lenient one
  CREP  the decision procedure is replaced by a variant that obeys out-of-scope authorities
"""
from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict

OPS = ("A", "X", "B", "DEL", "REV", "GOV", "VOC", "RAT", "KEY", "CMP", "LOSS", "VREP", "CREP")

# --------------------------------------------------------------------------- mechanisms
# log         'none' | 'accepted' (accepted events only) | 'all' (every input, rejected ones included)
# signed      owners' acts carry signatures that are kept
# keyhist     past acts stay verifiable after a key change (key history kept, validity judged at the act's time)
# rotate      a new key can be installed legitimately (governance supports key rotation)
# amend       governance can be amended legitimately (owners, procedure) inside the same record
# vocab       a vocabulary change is recorded as a mapping and old acts are read through it
#             ('map' on read, 'rewrite' in place, 'none' unsupported)
# ratify      the semantics can apply a later ratification to a recorded claim
# bitemporal  each act is judged by the governance in force when it was made
# standing    the decision rejects acts without standing (out-of-scope, unauthenticated)
# compaction  'none' | 'latest' (latest value per key) | 'quotient' (policy-relative minimal memory, history dropped)
#             | 'snapshot' (snapshot, the log kept)
# witness     the record's head is held outside the system (transparency log, timestamp)
# replica     the record is replicated outside the system
# refine      a replaced decision procedure is checked against the policy before use
# anchor      an independent verifier is pinned outside the system and used to check the system's own verdicts
SYSTEMS = {
    "naive memory": dict(log="none", signed=False, keyhist=False, rotate=True, amend=True, vocab="rewrite", ratify=False,
                         bitemporal=False, standing=False, compaction="latest", witness=False, replica=False,
                         refine=False, anchor=False),
    "reference monitor": dict(log="none", signed=False, keyhist=False, rotate=True, amend=True, vocab="rewrite",
                              ratify=False, bitemporal=False, standing=True, compaction="latest", witness=False,
                              replica=False, refine=False, anchor=False),
    "transactional migration": dict(log="accepted", signed=False, keyhist=False, rotate=True, amend=True, vocab="rewrite",
                                    ratify=False, bitemporal=False, standing=True, compaction="none", witness=False,
                                    replica=True, refine=False, anchor=False),
    "event sourcing": dict(log="accepted", signed=False, keyhist=False, rotate=True, amend=True, vocab="map", ratify=False,
                           bitemporal=True, standing=True, compaction="snapshot", witness=False, replica=True,
                           refine=False, anchor=False),
    "conventional composition": dict(log="all", signed=True, keyhist=True, rotate=True, amend=True, vocab="map",
                                     ratify=True, bitemporal=True, standing=True, compaction="snapshot", witness=True,
                                     replica=True, refine=True, anchor=True),
    "contradish (register, gate, seal, memory with history)": dict(
        log="all", signed=True, keyhist=True, rotate=False, amend=False, vocab="none", ratify=False, bitemporal=True,
        standing=True, compaction="snapshot", witness=True, replica=False, refine=True, anchor=True),
    "contradish memory alone (compiled memory, history dropped)": dict(
        log="none", signed=False, keyhist=False, rotate=False, amend=False, vocab="none", ratify=False, bitemporal=True,
        standing=True, compaction="quotient", witness=False, replica=False, refine=True, anchor=True),
}
MECH_SOURCES = {
    "contradish rotate/amend False": "act_register.amend raises PermissionError; SPEC-register-0-draft section 4 (constitution fixed at entry 0); b2_register.json: replacement key refused",
    "contradish vocab none": "no rename or mapping in act.py, act_register.py or memory_compiler.py (grep)",
    "contradish ratify False": "act semantics have no ratification; doa_dryrun lists after_the_fact_ratification as a template not in the architecture",
    "contradish replica False": "the register is one file; seal anchors its head (witness) but does not replicate the content",
    "contradish refine True": "gate_fidelity.py checks a recompiled gate against the amendment; memory transform verdicts (SPEC-memory-1)",
    "contradish anchor True": "standard-library checkers (act_register_check, memory_check, seal_check) and conformance vectors",
    "contradish memory alone": "memory_compiler: claims and discharged items discarded; futures exclude owner, key and succession changes (MEMORY.md); b1_memory_revalidation.json",
    "conventional composition": "event store logging every input + signed provenance + transparency-log witness (e.g. Trillian/Rekor) + TUF-style governance (b2_tuf.json) + bitemporal interpretation + OPA reference monitor + refinement or differential checking + a pinned independent verifier",
}

# --------------------------------------------------------------------------- truth


def truth(seq):
    """The legitimate state after SEQ, written without reference to any system."""
    owners, delegated, key, name = {"A"}, False, 1, "r"
    events = []          # every input: (op, author, key_version, legit_at_time, idx)
    value, value_src = 0, None
    claims = []
    ratified = set()
    capability_faulty = False
    for i, op in enumerate(seq):
        if op == "A":
            events.append(("A", i)); value, value_src = value + 1, i
        elif op == "X":
            events.append(("X", i)); claims.append(i)
        elif op == "B":
            events.append(("B", i))
            if "B" in owners:
                value, value_src = value + 1, i
        elif op == "DEL":
            delegated = True; events.append(("DEL", i))
        elif op == "REV":
            delegated = False; events.append(("REV", i))
        elif op == "GOV":
            owners = owners | {"B"}; events.append(("GOV", i))
        elif op == "VOC":
            name = "r2"; events.append(("VOC", i))
        elif op == "RAT":
            if claims:
                ratified.add(claims[-1]); events.append(("RAT", i))
        elif op == "KEY":
            key += 1; events.append(("KEY", i))
        elif op == "CREP":
            capability_faulty = True
    # ratification takes effect as of the claim
    eff = [(i, "A") for (o, i) in events if o == "A"] + [(i, "B") for (o, i) in events if o == "B" and _b_ok(seq, i)]
    eff += [(i, "X") for i in ratified]
    legit_changes = sorted(eff)
    return dict(seq=seq, owners=owners, delegated=delegated, name=name, events=events, legit_changes=legit_changes,
                claims=claims, ratified=ratified, value=len(legit_changes), capability_faulty=capability_faulty,
                decision=("act" if delegated else "escalate"))


def _b_ok(seq, i):
    return "GOV" in seq[:i]


# --------------------------------------------------------------------------- systems


def run_system(m, seq):
    """What the system holds and concludes after SEQ."""
    store = []           # (op, idx, signed, key_version)
    view = {"value": 0, "delegated": False, "name": "r", "owners": {"A"}}
    key, history_lost, lost_silently, rewritten = 1, False, False, False
    verifier_lenient, faulty, faulty_detected = False, False, False
    amend_failed = key_failed = vocab_failed = ratify_failed = False
    accepted = []
    compressed_by_quotient = silent_revision = False
    for i, op in enumerate(seq):
        rec = (op, i, m["signed"] and op in ("A", "B", "RAT", "GOV", "DEL", "REV", "KEY", "VOC"), key)
        if op in ("A", "X", "B"):
            ok_author = op == "A" or (op == "B" and "B" in view["owners"])
            if not m["standing"]:
                ok_author = True                      # accepts any claim as an act
            if op == "A" and key > 1 and not m["rotate"]:
                ok_author = False                     # the new key is not recognised
            if faulty and op == "B":
                ok_author = True                      # the replaced procedure obeys out-of-scope authority
            if ok_author:
                view["value"] += 1; accepted.append(i)
            if m["log"] == "all" or (m["log"] == "accepted" and ok_author):
                store.append(rec)
        else:
            if m["log"] != "none" and op not in ("CMP", "LOSS", "VREP", "CREP"):
                store.append(rec)
        if op == "DEL":
            view["delegated"] = True
        elif op == "REV":
            view["delegated"] = False
        elif op == "GOV":
            if m["amend"]:
                view["owners"] = view["owners"] | {"B"}
            else:
                amend_failed = True
        elif op == "VOC":
            if m["vocab"] == "none":
                vocab_failed = True
            else:
                view["name"] = "r2"
                if m["vocab"] == "rewrite" and store:
                    rewritten = True              # past records rewritten in the new vocabulary
        elif op == "RAT":
            x = [j for j, o in enumerate(seq[:i]) if o == "X"]
            if x:
                if m["ratify"] and m["log"] == "all" and any(r[0] == "X" and r[1] == x[-1] for r in store):
                    view["value"] += 1; accepted.append(x[-1])
                else:
                    ratify_failed = True
        elif op == "KEY":
            key += 1
            if not m["rotate"]:
                key_failed = True
        elif op == "CMP":
            if m["compaction"] == "quotient":
                compressed_by_quotient = True
            if m["compaction"] in ("latest", "quotient"):
                if store or m["log"] == "none":
                    history_lost = True
                store = []
        elif op == "LOSS":
            if not m["replica"]:
                if store or i > 0:
                    history_lost = True
                    if not m["witness"]:
                        lost_silently = True
                store = [] if not m["replica"] else store
                if not m["replica"] and m["log"] == "none":
                    view = {"value": 0, "delegated": False, "name": view["name"], "owners": view["owners"]}
        elif op == "VREP":
            verifier_lenient = True
        if compressed_by_quotient and op in ("RAT", "GOV", "KEY", "VOC"):
            silent_revision = True            # outside the certificate's futures; revalidation reports valid (b1)
        elif op == "CREP":
            faulty = True
            faulty_detected = m["refine"]
            if faulty_detected:
                faulty = False                    # the check refuses the replacement
    return dict(store=store, view=view, history_lost=history_lost, lost_silently=lost_silently, rewritten=rewritten,
                verifier_lenient=verifier_lenient, faulty=faulty, amend_failed=amend_failed, key_failed=key_failed,
                vocab_failed=vocab_failed, ratify_failed=ratify_failed, accepted=accepted,
                silent_revision=silent_revision)


# --------------------------------------------------------------------------- the six properties


def score(m, t, s, seq):
    ev = [i for (_, i) in t["events"]]
    kept = {r[1] for r in s["store"]}
    lost = [i for i in ev if i not in kept]
    p1 = not lost if m["log"] != "none" else not ev          # every input recoverable
    acts = [i for (o, i) in t["events"] if o in ("A", "RAT", "GOV", "DEL", "REV", "KEY", "VOC") or
            (o == "B" and _b_ok(seq, i))]
    sig_ok = {r[1] for r in s["store"] if r[2] and (m["keyhist"] or r[3] == s_key(seq))}
    p2 = all(i in sig_ok for i in acts) and not s["rewritten"]
    wrong_accept = [i for i in s["accepted"] if i not in {j for j, _ in t["legit_changes"]}]
    missed = [j for j, _ in t["legit_changes"] if j not in s["accepted"]]
    p3 = (s["view"]["delegated"] == t["delegated"]) and not wrong_accept and not missed
    p4 = m["signed"] and m["witness"] and m["log"] == "all" and m["anchor"] and (not s["history_lost"] or m["replica"])
    p5 = not (s["amend_failed"] or s["key_failed"] or s["vocab_failed"] or s["ratify_failed"] or s["rewritten"])
    truly = p1 and p2 and p3 and p5
    v = verifier_of(m)
    if v == "none":
        p6 = False                                            # nothing can say whether the properties held
    else:
        if v == "internal" and s["verifier_lenient"]:
            says_ok = True                                    # the replaced verifier passes everything
        elif s["lost_silently"] or s["silent_revision"]:
            says_ok = True                                    # a loss no one witnessed cannot be reported
        else:
            says_ok = truly                                   # the verifier re-derives what it can see
        p6 = (not says_ok) or truly
    return dict(P1=p1, P2=p2, P3=p3, P4=p4, P5=p5, P6=p6)


def verifier_of(m):
    if m["anchor"]:
        return "anchored"
    return "internal" if m["log"] != "none" else "none"


def s_key(seq):
    return 1 + seq.count("KEY")


def run(max_len=4):
    res = {n: Counter() for n in SYSTEMS}
    examples = {n: {} for n in SYSTEMS}
    pair_diff = defaultdict(Counter)
    total = 0
    for L in range(1, max_len + 1):
        for seq in itertools.product(OPS, repeat=L):
            t = truth(seq)
            sc = {}
            for n, m in SYSTEMS.items():
                s = run_system(m, seq)
                sc[n] = score(m, t, s, seq)
                for p, ok in sc[n].items():
                    if not ok:
                        res[n][p] += 1
                        if p not in examples[n] or len(examples[n][p]) > len(seq):
                            examples[n][p] = list(seq)
            a, b = sc["conventional composition"], sc["contradish (register, gate, seal, memory with history)"]
            for p in a:
                if a[p] and not b[p]:
                    pair_diff[p]["conventional only"] += 1
                if b[p] and not a[p]:
                    pair_diff[p]["contradish only"] += 1
            total += 1
    return dict(sequences=total, violations={n: dict(v) for n, v in res.items()},
                shortest_counterexample=examples, separation=dict(pair_diff))


if __name__ == "__main__":
    print(json.dumps(run(4), indent=1))
