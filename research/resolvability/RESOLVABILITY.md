# Warranted or resolvable: correctability without remembering everything (2026-12-30)

```
python3 formal/resolvability.py           16 checks (what each one is: see "What the checks are")
python3 research/resolvability/sim.py     the constructive scheme over a long run, against three alternatives
```

An independent audit of the first draft (`AUDIT.md`) found these problems, all corrected here:
- an overstated necessity claim;
- checks that could not fail, presented as results;
- a simulation agent whose memory was undercounted;
- a Merkle verifier without position binding.

## The principle

Preserving information and preserving access to legitimate resolution are different things. A system does not need
to remember everything. For each question it may have to answer, it needs one of two things:

- **Warranted:** what it holds already settles the question.
- **Resolvable:** a legitimate route to someone or something that still holds the answer, and that will answer.

Formally, a decision about question q is **warranted-or-resolvable** in a state when q is constant on the state's
fibre (the sources the state leaves possible), intersected with what the available legitimate routes would reveal.

The existing results are the special case with no routes:
- warrant preservation and composition (research/warrant/WARRANT.md, Theorems A and D);
- the cost of marking one's own omissions (Theorems B, C, C1, C2);
- correctability (docs/CORRECTABILITY.md, C1–C7);
- the forgetting floor (docs/FORGET.md);
- pointers against storage (docs/FORECLOSURE.md).

This note applies the disjunction to four questions. Most results are elementary once stated. The contribution is the
statements and how they fit together, not difficult proofs.

## What a route must be

**R1.** The minimum memory, given routes, is the largest number of right-answers inside one class of the
**guaranteed** routes. Routes whose availability is not guaranteed save nothing in the worst case.
- Checked exhaustively at n = 4: 13,500 cases.
- The audit confirmed it on random cases with up to four routes and n ≤ 6.

This is zero-error coding with side information ([Witsenhausen 1976](https://doi.org/10.1109/tit.1976.1055607);
docs/FORGET.md). Side information that may be absent is the setting of
[Heegard and Berger 1985](https://doi.org/10.1109/tit.1985.1057103) and
[Kaspi 1994](https://doi.org/10.1109/18.340475) (all three not read in full). What carries forward is a reading, not a
new theorem: **the legitimacy of a route includes its persistence**, guaranteed when the memory is written.

## 1. Certifying arbitrary sequences of compressions

The setting:
- A chain of compressions is a chain of coarsenings. Every deterministic compression is one.
- Each step's certificate is its output plus the routes it cites.
- A route to level j is exercisable only while someone keeps level j.

**Locality (R2a, near immediate).** The last step's certificate decides the chain. If it checks the final state plus
routes that are **anchored** (kept for good by a custodian outside the chain), the chain is correctable at the end,
whatever the earlier steps did. Route-aware checks compose whether or not routes are carried forward (R2a′): carrying
is not needed.

**Anchoring cannot be dropped (R2b).** Without anchoring, every step can pass and the chain still fail. Found by
exhaustive search over all chains of two and three coarsenings of four sources. Example: a step cites the level before
it, which the next compaction discards.

**The usual check is unsound (R2c).** A step checked only against the previous step's *content*, rather than its
content plus its live routes, can drop what the previous step settled only through a route. That is unsound even with
every route anchored, as an exhaustive search shows. It is the route analogue of Theorem D's corollary 2.

**What this answers.** A certificate scheme certifies sequences of unknown length, whose future steps nobody has seen,
when two things hold:
- its checks are route-aware;
- its routes are anchored outside the chain.

Anchoring is necessary for continuations not yet known (R2d is immediate). Pointers into the chain itself, such as a
summary citing the previous summary, cannot be certified for arbitrary sequences.

## 2. Safely compressing previous compression certificates

Certificates are records, so the principle applies to them unchanged.

**What the elementary checks say (R3a–c).**
- No summary with fewer states than there are certificate histories answers every unforeseen question about the
  chain without custody.
- A commitment detects every substitution only if it is injective, so information-theoretic binding costs
  log₂(number of histories) bits. A λ-bit hash needs a computational assumption, collision resistance.
- A succinct proof of a fixed predicate ("every step passed": incrementally verifiable computation,
  [Valiant 2008](https://doi.org/10.1007/978-3-540-78524-8_1); proof-carrying data, Chiesa and Tromer, ICS 2010; both
  not read in full) settles that predicate and leaves unforeseen questions open.

**What this answers.**
- **Safe:** compress certificates to a **binding commitment**, with the full certificates **anchored in custody**.
- **Why depth is free:** commitments compose; a hash of hashes is one hash. The audited simulation keeps the
  certificate leaves in a Merkle mountain range (Peter Todd's construction; tamper-evident logging generally:
  Crosby and Wallach 2009, USENIX Security,
  no DOI).
  - The agent keeps only the peaks: 72, 104 and 200 bytes after 10, 100 and 1,000 certificates, i.e. O(λ log n).
  - A single root, O(λ), works if appends may fetch the peaks from custody.
- **Unsafe:**
  - a compressed form that is not binding (a substitution passes silently);
  - full certificates kept nowhere;
  - a fixed-predicate proof in place of the certificates, which certifies the process, not correctability.

## 3. Recognizing insufficiency under unforeseen objectives

**Over the record (R4a, R4b, elementary).**
- A recognizer is sound and complete for every objective exactly when it knows its own fibre.
- Given only a superset annotation U, the best sound recognizer certifies the objectives constant on U.
  - With a route, each false "insufficient" costs one resolution, never an error.
  - Without a route, it costs an abstention.

R4a is the possible-worlds definition of knowledge, applied to one's own compression. It matters in one case only:
when the compression map is **opaque**, as with a learned summarizer whose fibres are unknown. If the map is known,
the fibre is computable and recognition is free in principle. Either way, what is needed is self-knowledge (what I
can no longer tell apart), not foresight about objectives. In the simulation, certificates list only the fields the
summary kept. Questions about the other fields, named nowhere, are recognized and resolved.

**Beyond the record (R4c, elementary).** An objective may depend on a variable the record never held. Then every
recognizer that ever certifies is unsound for some world with the same view. An outside party who can *name* the
variable restores **recognition** ("you are missing z"). **Resolution** needs, in addition, someone who holds z.
This is non-closure (docs/NON_CLOSURE.md, C5 and C6) in its sharpest form: the route that matters most is to parties
who can raise questions the system cannot formulate.

## 4. Preserving correctability indefinitely with bounded memory

**R5a (table; Myhill–Nerode, [Nerode 1958](https://doi.org/10.1090/S0002-9939-1958-0135681-9), not read in full).**
Without custody, bounded memory for all time is possible exactly for rights of finite index. The counts below
illustrate this; finite index is established analytically. History classes after t = 1…10 events:

| Right | Classes |
|---|---|
| ever revoked | 2 |
| count capped at 3 | 2, 3, then 4 |
| last two events | 2, then 4 |
| count | t + 1 |
| full log | 2^t |

Rights with sunsets or aggregation are a design lever, and choosing them is a decision for the parties, not the
system.

**R5b (conservation, elementary).** All holders together must separate every right-class. Bounded memory for one
holder moves information; it never removes it. Every route bottoms out in information held by someone.

**R5c (case table).** With a binding commitment, a substituted or missing record is detected and the agent fails
closed. It is resolved only if custody is honest and available. Without binding, substitution can pass silently.

**What this answers.** Correctability can be preserved for an unbounded horizon with O(λ log n) bits in the agent
(O(λ) with a single root) under three conditions:
1. **A binding commitment** to the full record and its certificates. It keeps *recognition* internal and cheap, under
   collision resistance. Hash functions age, so "indefinitely" requires re-commitment under a stronger hash from time
   to time. That re-commitment is itself a compression step, and section 1 certifies it if the old commitments are
   kept in custody.
2. **Custody outside the system's control**, kept alive by audits that repair only from copies that verify (proofs of
   retrievability, [Juels and Kaliski 2007](https://doi.org/10.1145/1315245.1315317); provable data possession,
   [Ateniese et al. 2007](https://doi.org/10.1145/1315245.1315318); both not read in full). This keeps *resolution*
   possible.
3. **Routes to independent challengers**, for what the record cannot express (R4c).

Without (2), bounded memory serves only finite-index rights. Without (1), custody can feed silent substitutions. A
system that controls its custodians turns resolution into permanent "detected".

## The recursion closes

1. Applied to the record, the principle gives anchored routes.
2. Applied to the certificates, it gives binding commitments with custody, whose size does not grow with depth.
3. Applied to the question of what is missing, it gives self-knowledge plus challengers.
4. Applied to time, it gives commitments, audited custody, re-commitment and finite-index rights.

Two quantities separate at every level:
- **Recognizability** (knowing that I cannot settle this) can be held internally in small memory, under a
  computational assumption.
- **Resolvability** (being able to find out) cannot be held internally. It bottoms out in information held by someone
  the system does not control, and in parties who can ask what the system cannot.

That is C2 and C7 restated for compression: what must stay outside the system is not the information itself but the
custody of it, and the standing to challenge.

## The simulation (`sim.py`, 20,000 events, 4,000 challenges, seed 7; `sim_results.json`)

**Setup.**
- Every byte the agent reads when answering is either counted in its memory or fetched from custody and verified.
- Proofs bind position: direction bits come from the index, not the prover.
- The summarizer misreports a kept field 2% of the time.
- Certificates name only the fields the summary kept.
- Audits use the auditor's own copy of the peaks, and repair only from copies that verify.

| Scheme | Custody | Correct | Detected | Silent | Unforeseen fields correct | Agent bytes | Total bytes held |
|---|---|---|---|---|---|---|---|
| Retain everything | – | 1.0000 | 0 | 0 | 1.000 | 2,873,760 | 2,873,760 |
| Lossy summaries | – | 0.7392 | 0 | **0.2607** | 0.620 | 1,192,870 | 1,192,870 |
| Summaries + anchored routes | honest | 0.9982 | 0 | **0.0018** | 1.000 | 1,192,974 | 10,079,188 |
| Summaries + anchored routes | one custodian rewrites events and certificate | 0.9982 | 0 | 0.0018 | 1.000 | 1,192,974 | 10,047,185 |
| **Peaks only** | honest | 1.0000 | 0 | 0 | 1.000 | **104** | 8,875,518 |
| Peaks only | failing, no audits | 0.4642 | 0.5357 | 0 | 0.471 | 104 | 2,435,329 |
| Peaks only | failing, audited | 1.0000 | 0 | 0 | 1.000 | 104 | 8,875,518 |
| Peaks only | one custodian alters events | 1.0000 | 0 | 0 | 1.000 | 104 | 8,843,515 |
| Peaks only | one custodian rewrites events and certificate | 1.0000 | 0 | 0 | 1.000 | 104 | 8,843,515 |
| Peaks only | every custodian colludes | 0 | 1.0000 | 0 | 0 | 104 | 8,653,686 |
| Peaks only | captured by the agent | 0.0530 | 0.9470 | 0 | 0.048 | 104 | 531,819 |

**Findings.**
- **Summaries without routes** are silently wrong on 26% of challenges, and on 38% of questions about fields no summary
  was designed to keep.
- **Adding anchored routes** removes that, except for the summarizer's own errors on kept fields (0.18% silent).
  *Holding* information carries the holder's errors; *resolving* against a commitment does not.
- **The peaks-only agent,** about 100 bytes, answers every challenge when custody is honest or audited. One
  dishonest custodian, even one that rewrites events and certificate together, is caught and bypassed.
- **All custodians colluding, or custody captured by the agent:** every challenge it cannot verify is detected, and
  none is silent.
- **No silent errors anywhere with binding** is a consequence of the commitment (R5c). The simulation checks that the
  implementation keeps it under the attacks listed. It is not independent evidence for R5c.
- **Not simulated:** R4c, a variable absent from every record. The failure there is definitional.

## What the checks are

- **Exhaustive, characterization:** R1 (n = 4).
- **Counterexample searches over every chain of two and three coarsenings of four sources:** R2b (anchoring cannot be
  dropped) and R2c (the content-relative check is unsound).
- **Locality, near immediate:** R2a, R2a′ and R2d.
- **Elementary sanity checks** (pigeonhole or definitional): R3a–c, R4a–c, R5b and R5c.
- **A computed table:** R5a.

## What is known and what is offered

**Known.**
- Hash commitments and trees: [Merkle 1988](https://doi.org/10.1007/3-540-48184-2_32).
- Transparency logs: [RFC 6962](https://doi.org/10.17487/RFC6962).
- Tamper-evident logging and Merkle mountain ranges.
- Incrementally verifiable computation and proof-carrying data.
- Proofs of retrievability and data possession.
- The integrity-versus-availability split in blockchain light clients:
  [Al-Bassam et al. 2021](https://doi.org/10.1007/978-3-662-64331-0_15).
- Certain answers: [Imieliński and Lipski 1984](https://doi.org/10.1145/1634.1886).
- Possible-worlds knowledge.
- Myhill–Nerode.
- Zero-error coding with side information that may be absent.

All of these are not read in full, apart from what is cited for statements here. The constructive scheme is standard
engineering assembled from them.

**Offered.**
- The disjunction (warranted or resolvable) as the criterion for correctability.
- For compression chains:
  - locality, i.e. the last certificate with anchored routes decides the chain;
  - anchoring as the condition that cannot be dropped for unknown continuations;
  - the unsoundness of checking each step against its predecessor's content.
- Applied to certificates: compressed certificates must be binding commitments held in custody, not fixed-predicate
  proofs, if unforeseen questions must stay answerable.
- Applied to recognition: self-knowledge, not foresight, decides recognizability over the record, and nothing internal
  decides it beyond the record.
- Applied to time: finite index without custody; O(λ log n) with binding and audited custody; re-commitment for
  ageing hashes; conservation throughout.
- The split between recognizability and resolvability.

## Proof sketches

- **R1.**
  - Memory must separate two sources whenever some availability scenario leaves them indistinguishable while their
    right-answers differ.
  - Every scenario contains the guaranteed routes, and the scenario with only those has the most such pairs.
  - The conflict graph is a disjoint union, over guaranteed-route classes, of complete multipartite graphs whose parts
    are the right-classes, so its chromatic number is the largest number of parts.
- **R2a.**
  - At the end, the fibre is the final block intersected with the anchored cited blocks.
  - That equals the fibre the last certificate checked, because anchored routes are available at both times.
  - Earlier steps enter only through the final state.
- **R2b and R2c.** The searched counterexamples are printed by the script.
- **R4a.** If U ⊋ F, take an objective constant on F that separates a point of U \ F.
- **R4b.** Knowing only that F ⊆ U, the set U itself is a possible fibre.
- **R4c.** The world that copies the view where z is nominal, and flips it elsewhere, has the same view.
- **R5a.** Myhill–Nerode: the minimal state set is the set of equivalence classes.
- **R5b.** The holders' joint state must be injective on the classes.
- **R5c.** Binding makes any other returned record fail verification.

## Limits

- Bounded binding is computational.
- Custody availability is audited, but never guaranteed by the system itself.
- Nothing internal covers objectives over unrecorded variables.
- The simulation's events, challenges and failure rates are synthetic. Its no-silent-error rows follow from binding
  by construction.
- Exhaustive checks cover small domains. The general statements rest on the proof sketches.
