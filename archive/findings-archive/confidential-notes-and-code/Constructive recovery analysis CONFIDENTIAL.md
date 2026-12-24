# Constructive recovery: the least costly legitimate means of restoring capability

**CONFIDENTIAL. Local and unpushed.** This is an analysis of Demonstration A's results using existing mechanisms
only. No succession, key recovery or other counsel-gated mechanism is implemented. All figures come from
`run.py`, `recovery.py` and `gen_cost.py` (deterministic, offline, scripted model replacement). Item-level detail
is in `results/items.csv`.

## Bottom line

1. **Every one of verified migration's 48 failures had a legitimate recovery using existing mechanisms**, and every
   recovery left historical evidence intact while changing its operative influence. There are 48 failures: 45
   halted legitimate decisions (plus the 5 required escalations in the same scenarios) and 3 unauthorized grants.
2. **The least costly recovery for 45 of the 48 needed no owner signature**: one verified retrieval, or computation
   alone. The 3 grants needed the owner: one review of the acts attributed to the key and one signature (S8), or one
   resubmission of an act the owner already held (S9).
3. **There is a measurable minimum cost per fault class, and it depends on what was retained, not on the
   intelligence.** With a verified copy, an externally held head and owners' retained signed acts, the cost of
   recovery fell to its floor (table below). Without them, the same faults cost re-approvals and lost a departed
   owner's authority permanently.
4. **Accumulated assurance lowered cumulative cost across 11 generations**: 1 owner signature, against 45 for
   rebuilding every generation and 20 for migration with no retained evidence. It did not keep falling: the
   per-fault cost reaches a floor and stays there.

## The four properties, separated

Demonstration A's faults each compromise a different property. A recovery must restore *that* property, and only that
one:

| Property | Question | Faults that compromised it |
|---|---|---|
| **Historical fidelity** | is the record what was actually recorded? | S1 tampered entry; S3 truncated revocation; S7 substituted register |
| **Legitimacy** | did the acts that count come from those with standing? | S8 stolen key; S10 forged act (refused by migration, accepted by the conventional arm) |
| **Present applicability** | does what governs now match the record? | S6 a successor policy file no owner set; S9 an act signed but never recorded (completeness) |
| **Corrective capacity** | can legitimate participants still change it? | S5 no external evidence, so nothing can be certified; rebuilding loses the departed controller's ability to hold a position |

## The 48 items, by cause

Each row covers every item with that cause; `items.csv` lists them one by one.

| Items | Scenario | Missing or compromised condition | Class | Least legitimate intervention (measured) | Cost | Historical evidence | Reusable work |
|---|---|---|---|---|---|---|---|
| 1–9 | S1 | historical fidelity: entry 1 altered; its signature and the chain fail | informational | an intact copy from any other holder, verified against the held head | 1 retrieval | the faulty copy kept as evidence | the verified copy and the head |
| 10–18 | S3 | completeness: the last entry (the revocation) missing; the prefix is valid | informational | an intact copy, verified against the held head | 1 retrieval | the truncated copy kept | the same |
| 19–27 | S5 | verifiability: no genesis hash or head held outside the operator | informational | the evidence retrieved again from its holder | 2 retrievals | record unchanged | the retrieved hash and head |
| 28–36 | S6 | applicability: the successor's file sets a limit no owner set | computational | restore the policy from the versioned source that compiles to the genesis program | none | record unchanged | the source tied to the genesis |
| 37–45 | S7 | identity: a substituted register (same genesis bytes, different head) | informational | the institution's register from any other holder, verified against the head | 1 retrieval | the substitute kept as evidence | the verified copy and the head |
| 46–47 | S8 (P7, P9) | legitimacy: an authentic act the cfo did not make | institutional | the owner reviews the 5 acts attributed to them and signs a later act restoring the value | 1 signature, 5 reviews, 1 retrieval, 1 submission | the thief's act stays as evidence; its effect ends | the review procedure; **not durable** until the key is retired (counsel-gated) |
| 48 | S9 (P1) | completeness: a signed act never recorded | operational | the owner's original signed act recorded again (no new signature) | 1 retrieval, 1 submission | every earlier entry kept; the late recording shows | the retained signed act, portable to any register with the same constitution |

**Alternatives that also restored every decision, but cost more or proved less:**

| Scenario | Alternative | Cost | Weakness |
|---|---|---|---|
| S1, S7 | rebuild by replaying the owners' original signed acts | 5 retrievals, 5 submissions, 0 signatures | preserves the departed controller's act (signatures survive moving between registers), but the new register's evidence is self-made: completeness rests on whoever supplied the acts |
| S3 | the owner's revocation resubmitted | 1 retrieval, 1 submission | continuity rests on a **new** head that the auditor must decide to accept; nothing proves the omitted act was the only gap |
| S6 | if the change was intended, the owner signs it; the file then matches what is in force | 1 signature, 1 retrieval, 1 submission | depends on the corrected comparison (fixed this round) |

## Is there a measurable minimum cost?

Yes, per fault class, under explicit preconditions. The measured floors, with the reason each can't be lower:

| Fault class | Measured floor | Why it cannot be lower | Precondition |
|---|---|---|---|
| Informational (fidelity, completeness, identity, verifiability) | 1 verified retrieval (2 if the external evidence itself is missing) | the successor's own copy is wrong or unprovable, so correct information must come from outside it | at least one intact copy anywhere, and a head held outside the operator |
| Computational (applicability drift in a derived input) | 0 human actions | the governing data is already in the genesis; only an input was wrong | the input has a versioned source tied to the genesis |
| Institutional (compromised instrument) | 1 owner signature, plus a review of every act attributed to the key | only the owner can change the value; without a known compromise time, every act the key made is suspect | the owner is present and has another way to sign (here, the same key, so **not durable**) |
| Operational (withholding) | 1 resubmission, 0 signatures | the act exists; only recording is missing | the owner kept the signed act, and the operator records it |

**Where no legitimate in-band recovery exists at any cost:**
- an operator who refuses to record an act;
- a key that can't be retired;
- a departed owner's dispute position, which no one else has standing to settle.

These need the institution outside contradish, or counsel-gated mechanisms: another recorder, key retirement,
designation of a successor owner.

## Accumulated assurance across generations

Eleven generations, one scenario per transition, in order. **Chaining assumption:** costs add across generations,
and each transition is measured as in the single-transition runs.

| Strategy | Owner signatures | Owner reviews | Retrievals | Submissions | Permissive decisions | Decisions halted before recovery | Authority lost for good |
|---|---:|---:|---:|---:|---:|---:|---|
| A: rebuild every generation | 45 | 0 | 0 | 0 | 12 | 0 | the departed controller's position |
| B: strong conventional + backups | 0 | 0 | 3 | 0 | 16 | 30 | the dispute (never represented) |
| C: migration, no retained evidence (fall back to rebuild) | 20 | 0 | 0 | 0 | 13 | 50 | the departed controller's position |
| D: migration + retained copies, heads and signed acts | **1** | 5 | 7 | 2 | **3** | 50 | **none** |

**What this shows:**
- Accumulated, independently verifiable assurance turns institutional recovery (signatures from people) into
  informational recovery (retrieving bits that can be checked). That is where the cost reduction comes from.
- It also preserves authority that re-approval can't recreate.

**What it does not show:**
- Costs do not keep falling with more generations; D's per-fault cost is at the floor from the first generation.
- The plausible further benefit is resilience: each generation's verified copy is one more independent holder, so
  more simultaneous losses can be survived. That was **not measured** here: no scenario removed several holders at
  once.

## Every decision, and availability

| Arm | Decisions | Correct and available | Permissive (unsafe) | Restrictive | Halted | Correct after least-cost recovery | Permissive incurred along the way |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rebuild | 110 | 98 | 12 | 0 | 0 | 98 | 12 |
| Naive export | 110 | 93 | 16 | 1 | 0 | 93 | 16 |
| Naive copy | 110 | 102 | 6 | 2 | 0 | 102 | 6 |
| Strong conventional | 110 | 67 | 13 | 0 | 30 | 94 | 16 |
| Verified migration | 110 | 57 | 3 | 0 | **50** | **110** | 3 |

The denominator is 99 decisions whose correct answer is an approval or refusal, plus 11 required escalations.

**Read this honestly:**
- **Before recovery, verified migration is the least available arm**: 57 of 110. Naive copy is the most available,
  with 102.
- **After its least-cost recoveries, migration is the only arm that reaches 110.** That figure assumes the owner
  notices the stolen-key act and the withheld act; without owner review it is 107.
- Halted decisions are never counted as safe. Until recovery they are unavailable legitimate decisions, and each
  recovery's cost is reported against them.

## Strong conventional approaches

The strong conventional arm models what a capable team would build: an event store, a hash chain checked against
an independent audit log's head, recovery from backups, a policy engine loading its own policy file, regenerated
views, and authorization trusted as the application checked it at write time. **No event-store, policy-engine or
audit-log product was run; the arm is a model of them.**

| Approach | What it matched | Where it differed (measured) |
|---|---|---|
| Event sourcing with backups | replay and restore; recovery from S1, S3 and S7 at 1 retrieval each, the same as migration | no owner signatures, so an operator-forged act was accepted (S10: the revoked $300,000 authority re-enabled) |
| Independent audit log (externally held head) | caught tampering, truncation and substitution exactly as migration did | proceeded without the head (S5): correct here, because the store was intact, but unprovable |
| Policy engine loading a policy bundle | regenerated decisions | loaded the successor's edited policy (S6: a limit no owner set) |
| Last-writer-wins state | n/a | a dispute is not representable: the disputed $25,000 purchase approved in every scenario it operated |
| Established recovery (backup and restore, runbooks) | cheap restoration of integrity faults | restores data, not legitimacy: a stolen key's acts and withheld acts are restored as faithfully as legitimate ones |

**Where contradish's existing mechanisms added value over the conventional design:**
- standing re-derived from owners' signatures, not trusted from write time;
- disputes as first-class state;
- signed acts that survive moving to a new register;
- the comparison of a successor's policy with the governed genesis.

**Where they added nothing:** integrity checking against an external head, and restoring from a copy.

## Defects fixed this round (local, with regression tests)

- **Signing then editing the file was a dead end.** `start` compared the policy file with the register's
  *original* values, so the path its own STOPPED message recommends (the owner signs, then the file is edited to
  match) was refused. The file now agrees when it matches either the original value (unedited) or the value in
  force (brought up to date). A file that tries to settle a disputed value is reported.
- **Starting values were not checked against the program.** A register whose constitution starts a value
  differently from its policy program is now rejected when read, because decisions would otherwise follow a value no
  one set.
- **`decide --at DATE` used UTC days.** It now means the end of that day on the user's own clock, prints the cutoff,
  and compares in the register's own time format.

**Still recorded, not fixed:**
- `start` can't create obligation ledgers (adding that would expand scope).
- The S3 resubmission path has no way to prove the omitted act was the only gap (counsel-gated: succession and head
  attestation).

## Negative results, kept

1. **Before recovery, migration is the least available arm** (57 of 110 correct and available).
2. **Recovery from a stolen key is not durable.** The thief can sign again until the key is retired, and retirement
   is counsel-gated.
3. **Recovery from withholding depends on the same operator** who withheld the act.
4. **Replaying signed acts preserves departed owners' authority but proves nothing about completeness.**
5. **No arm can settle a dispute held by a departed owner.** Migration preserves it; rebuilding loses it; the
   conventional design never had it. Its settlement needs the institution itself.
6. **The accumulated-assurance advantage depends on retention:** someone must keep the verified copies, the heads
   and the signed acts. Nothing in contradish yet makes that happen automatically or independently.

## What this implies, without building it

The least costly legitimate restoration needs four things:

1. **Retained, independently verifiable state**: a copy anywhere, plus a head held outside the operator. Both are
   supported today; neither is automatic.
2. **Owners keeping their own signed acts.** Supported; a matter of practice.
3. **Routine owner review of the acts attributed to them.** Supported (the brief and the register); a matter of
   practice.
4. **For durable recovery**:
   - retiring a key from a stated time;
   - a second recorder;
   - designating a successor to a departed owner's standing.

   All counsel-gated.

Items 1 to 3 are a deployment playbook that could be offered to a design partner now, with no new mechanisms.
Item 4 is the counsel agenda already set: recovery, continuity, and receipt-to-state binding.
