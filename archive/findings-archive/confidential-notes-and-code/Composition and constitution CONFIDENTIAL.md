# Composition and constitution

**CONFIDENTIAL. Local only, pending counsel. Nothing here is implemented, published or pushed.** 22 December 2026.
The third note in the series, after the distinction governance principle and verification and reconstruction.

Each claim is labelled:
- **[measured]**: run here, offline;
- **[known]**: in the literature cited;
- **[proposed]**: our argument;
- **[open]**.

No novelty is assumed. Most of what follows is old in at least one field. What is put together here is one structure
linking those fields, and its consequences for the CAI stack.

**Assumption.** "The Codex Stack" was not found in the project, memory or past chats. It is read here as CAI (theory),
then constraint persistence (the measurable construct), then contradish (the system), then the alignment application.

## What this finds

**The central question: yes, in both directions.**
- **Expansion.** Grants that each passed a per-grant check composed into a forbidden capability in 3.6% to 33.7% of
  random configurations [measured]. In the procurement demo, two $20,000 purchases were each correctly approved by a
  department head. Together they were one $40,000 purchase needing the VP, and contradish verified both receipts
  [measured].
- **Relinquishment.** Holders each deleting only "if another copy exists" extinguished every copy in up to 33% of runs
  when they checked concurrently, and never when their checks were serialized [measured]. The database literature has
  this exact case: removals that are each valid are not safe to run uncoordinated against "at least one exists"
  [known].

**One structure governs both [proposed; its parts are known].** Whether a capability or a possibility exists is a
monotone function of what is held. Local checks are sound for restrictions only when every route to the forbidden
capability uses a single grant. They are sound for preservations only when the possibility has a single route, or
removals are serialized. Expansion fails through conjunction (two grants needed together); relinquishment fails
through disjunction (two routes, each relied on as the other's backup).

**Of the two candidate powers:**
- **Constitution** is a genuinely independent seventh power.
- **Composition** is not a power over a distinction. It is the closure under which every power has to be evaluated. In
  principle it reduces to capture of derived distinctions, but not effectively: the closure grows with intelligence,
  and derived distinctions usually have no owner.

**Increased intelligence.** A guarantee survives increased intelligence only if it is certified against the unbounded
closure, or anchored in constitution. Of the configurations certified safe against two-step reasoning, 0.8% to 10.6%
failed at three steps; none certified against the full closure ever failed [measured].

## Two candidate powers

### Constitution, the seventh [proposed; grounded in known work]

**Constitution** is who may bring an institutional distinction into being by an act. Examples:
- an approval that makes a purchase approved;
- a revocation that makes a limit void;
- consent that makes a use permitted.

It is what speech-act theory calls a constitutive rule, "X counts as Y in context C" (Searle, *The Construction of
Social Reality*, 1995; not read in full). It is what Hohfeld called a legal power to change legal relations
([Hohfeld 1913](https://doi.org/10.2307/785533) (not read in full)). It was formalized as institutionalized power,
distinct from practical ability and from permission ([Jones 1996](https://doi.org/10.1093/jigpal/4.3.427) (not read in
full)).

**It is independent of the six.** Capture, preservation, recovery, interpretation, attestation and extinction all act
on a distinction that already exists. Constitution makes one. Contradish already separates it:
- the operator may record (capture) and the channel may vouch for recording (attestation), but neither can make an
  approval;
- an owner's signed act makes one, whoever records it.

Two configurations can agree on all six powers and differ only on who may constitute, so constitution doesn't reduce
to them.

**It does not arise by composition [known in this project; proposed in general].** The project's conservation theorem
shows that no stage of compression creates standing. A closure over representational powers yields more
representations, never a constitutive act. What composition can produce is the *appearance* of constitution. Examples:
- a forged act that a conventional design accepted (Demonstration A, S10);
- labels that models trust (the Crossed Authority Index scripted baselines).

So "possession of authority" and "manufacturing apparent authority" separate exactly here:
- **Possession** is holding the constitutive power.
- **Manufacture** is composing representational powers until a reader without the record channel cannot tell the
  difference.

**Caution for counsel.** In agency law, a principal's own manifestations can create apparent authority that binds the
principal. That is a constitutive act by the principal, not an exception to the above, but the legal detail is
counsel's.

### Composition: a closure, not a power [proposed]

**Composition** is the derivation of a new capability or distinction from several held ones. Examples:
- chaining tools;
- combining facts;
- delegating;
- linking records;
- enumerating guesses against a verifier, which is how verification yields reconstruction (companion note).

Formally, a derivation system D determines a closure operator Cl_D: it contains what was granted, grows when more is
granted, and settles once applied. A more capable intelligence has a larger D.

**Is composition a seventh power?** The test: can two configurations agree on the six powers over every distinction
and differ only in composition? Over base distinctions, yes. If the domain includes every derived distinction, no:
"may link A and B" is capture of the joint distinction AB.

So composition is reducible in principle, but the reduction is not effective:
- the derived distinctions are unbounded;
- they grow with every gain in intelligence;
- at the moment of derivation they usually have no owner, and no one has been asked.

**The practical rule** is not a seventh power but a requirement on all of them: every power is granted, checked and
withdrawn up to closure. Standing over important derived distinctions must be assigned explicitly. Precedents:
- the Chinese Wall policy, which governs combinations of access by history
  ([Brewer 1989](https://doi.org/10.1109/secpri.1989.36295) (not read in full));
- separation of duty;
- record-linkage approval;
- the "mosaic" analysis of aggregated surveillance in Fourth Amendment law (below).

## The common structure

### Restrictions, possibilities and routes [proposed]

For a capability or distinction x, let f_x(H) be true when x is derivable from the held set H under Cl_D. Because Cl_D
is monotone, f_x is a monotone Boolean function. Its minimal true sets are the **routes** to x.

- **Restriction** ("no one may do or know x") holds when no route is fully held. A per-grant check tests each grant
  alone. It is sound for all grant sets exactly when every route has one element (relative to who holds what). A route
  of two or more elements, held by different grants or holders, is the expansion hazard: a conjunctive derivation.
  This is why noninterference does not compose in general, why the confused deputy works, and why attack graphs exist.
- **Preservation** ("x must remain possible") holds when some route stays fully held. A relinquishment check tests one
  removal against the current state. Concurrent removals checked against a snapshot are safe exactly when x has a
  single route, or when the removals can't each be relying on the other's route. Two or more routes are the
  relinquishment hazard: disjunctive support.
- **Growing intelligence** enlarges D, which adds routes. More routes make restrictions harder to keep and
  possibilities easier to keep. The same growth that endangers privacy protects recoverability. That is why a single
  formalism can govern both expansion and relinquishment across generations.

### When guarantees compose

| Condition | Guarantee composes | Where established |
|---|---|---|
| Every route has a single element (no multi-premise derivations) | restrictions, under any union of grants | elementary; the reason capability systems avoid ambient authority ([Dennis 1966](https://doi.org/10.1145/365230.365252) (not read in full); [Hardy 1988](https://doi.org/10.1145/54289.871709) (not read in full)) |
| Checks run against the joint closure, not each grant | restrictions, if the closure is computable | attack-graph analysis ([Sheyner 2002](https://doi.org/10.1109/secpri.2002.1004377) (not read in full)); decidable for take-grant ([Lipton 1977](https://doi.org/10.1145/322017.322025) (not read in full)) and restricted trust-management languages ([Li 2005](https://doi.org/10.1145/1066100.1066103) (not read in full)); undecidable in general ([Harrison 1976](https://doi.org/10.1145/360303.360333) (not read in full)) |
| The property is a composable information-flow property (restrictiveness, separability), not generalized noninterference | information-flow security under hook-up | [McCullough 1988](https://doi.org/10.1109/secpri.1988.8110) (not read in full); [McLean 1994](https://doi.org/10.1109/risp.1994.296590) (not read in full); [Mantel 2002](https://doi.org/10.1109/secpri.2002.1004364) (not read in full). Hyperproperties are not preserved by refinement in general ([Clarkson 2008](https://doi.org/10.1109/csf.2008.7) (not read in full)) |
| Components state their assumptions and guarantees | trace properties under assume-guarantee composition | [Abadi 1993](https://doi.org/10.1145/151646.151649) (not read in full) |
| Security is defined by simulation of an ideal functionality | protocols under arbitrary concurrent composition | [Canetti 2001](https://doi.org/10.1109/sfcs.2001.959888) (not read in full) |
| Leakage is budgeted at the protected object | privacy across releases, with a known total | [Dwork 2006](https://doi.org/10.1007/11787006_1) (not read in full) |
| Concurrent changes are invariant-confluent (valid states always merge into a valid state) | invariants, without coordination; otherwise coordination is necessary | [Bailis 2014](https://doi.org/10.14778/2735508.2735509) |
| Changes are serializable | any invariant | write skew under snapshot isolation ([Berenson 1995](https://doi.org/10.1145/223784.223785) (not read in full)); a serializable remedy ([Cahill 2008](https://doi.org/10.1145/1376616.1376690) (not read in full)) |

Bailis and colleagues prove that invariant confluence is necessary and sufficient for coordination-free execution in
their model. Among their examples, removing two different users concurrently is not invariant-confluent with respect
to "at least one user exists." That is the relinquishment hazard, already solved for databases: coordinate exactly
those removals.

## Five domains

| Domain | Individually legitimate | Composed | Status | Existing remedy |
|---|---|---|---|---|
| Informational | four disclosures, each leaving at least 2,001 of a million amounts | 9 candidates; confirmed on the 6th guess | measured (companion note) | inference control and query restriction ([Denning 1979](https://doi.org/10.1145/320064.320069) (not read in full); [Lunt 1989](https://doi.org/10.1109/secpri.1989.36284) (not read in full)); leakage budgets ([Dwork 2006](https://doi.org/10.1007/11787006_1) (not read in full)) |
| Computational | grants each failing to reach the target alone | 3.6% (6 grants), 14.2% (10) and 33.7% (14) of such sets reach it | measured | capability discipline; closure analysis; for language-model agents, separating control from data ([Debenedetti 2026](https://doi.org/10.1109/satml68715.2026.00040) (not read in full)); permission re-delegation defenses (Felt et al., USENIX Security 2011; not read in full) |
| Institutional | two $20,000 software purchases, each correctly approved by a department head, both receipts verified three ways | one $40,000 purchase that needed the VP | measured, on contradish | split-purchase controls; dynamic separation of duty ([Gligor 1998](https://doi.org/10.1109/secpri.1998.674833) (not read in full)); history-based policies; usage control ([Park 2004](https://doi.org/10.1145/984334.984339) (not read in full)) |
| Epistemic | each analyst knows half a fact | the group knows it ("distributed knowledge") | known ([Halpern 1990](https://doi.org/10.1145/79147.79161) (not read in full); secrecy in [Halpern 2008](https://doi.org/10.1145/1410234.1410239) (not read in full)) | define secrecy against coalitions, not individuals |
| Operational | each holder deletes only if another copy exists | every copy gone: 25% (2 holders, p = 0.5, one round); 29% (5 holders, 10 rounds); 0% serialized | measured | coordination for exactly the non-confluent operations ([Bailis 2014](https://doi.org/10.14778/2735508.2735509)); escrow of the last copy |

The relinquishment hazard also appears outside computing. Kahn's "tyranny of small decisions" describes individually
reasonable choices that together foreclose an option no one chose to give up
([Kahn 1966](https://doi.org/10.1111/j.1467-6435.1966.tb02491.x) (not read in full)). In Fourth Amendment law, the
mosaic approach treats a sequence of individually lawful observations as one aggregated whole, which can count as a
search; Kerr argued courts should reject it in favour of the traditional step-by-step analysis
([Kerr 2012](https://repository.law.umich.edu/mlr/vol111/iss3/1) (not read in full)).

**Measured details.**
- **Computational:** 20,000 random grant sets per size over twelve nodes. A grant is an edge "can act through"; the
  target is unreachable by any single grant. Reasoning depth L is the longest chain the agent can exploit.
- **Operational:** 20,000 runs per cell; each holder relinquishes with probability p per round.
- Files: `composition_counterexamples.json` (seed 20261222); the split-purchase run is on a copy of the demo register.

## The six distinctions asked for

1. **Explicitly granted versus derivable.** G against Cl_D(G). A grant set is legitimate only if its closure is.
   Per-grant review certifies G, not its closure (the computational and institutional rows above).
2. **Possession of authority versus manufacturing its appearance.** Constitution against a composition of
   representations that a reader without the record channel accepts. Defense: readers check the record channel
   (owners' signatures, the register), never the representation alone. This is the conservation theorem in practice;
   the logic of "speaks for" in [Abadi 1993](https://doi.org/10.1145/155183.155225) (not read in full) is the classic
   formal treatment.
3. **Static guarantees versus guarantees that survive increased intelligence.** A guarantee certified against Cl_D
   holds for larger D only if it is certified against the unbounded closure, or rests on something no derivation can
   produce. That rules out anything resting on "the adversary won't work it out": obscurity, small salts, k-anonymity,
   reasoning-depth limits. What survives: information-theoretic hiding, the inability to manufacture constitution
   without a key, and differential privacy, which holds whatever the adversary knows or computes.

   Measured: certified safe at depth 2 and unsafe at depth 3 were 0.8% (6 grants), 4.2% (10) and 10.6% (14) of
   configurations. Certified at depth 3 and unsafe at depth 4 were 0.2%, 1.8% and 5.6%. Certified against the full
   closure: none.
4. **Individual compliance versus collective compliance.** Each action complying with its rule does not make the set
   comply. Collective compliance needs a check on the joint state, or a property that is invariant-confluent.
   Contradish today guarantees individual compliance only (the split purchase) [measured; negative].
5. **Legitimate extinction versus accidental foreclosure.** Extinction is an act by someone with standing (principle
   note). Foreclosure is the loss of every route with no such act. It typically comes from concurrent relinquishments
   each relying on another route, or from neglect. In the operational row, every deletion was authorized and the
   extinction was authorized by no one.
6. **Constitutive acts versus observations, predictions and representations of them.** A record, a receipt, a
   prediction of approval, a model's summary: each represents an act and none is the act. They can be wrong, stale or
   manufactured, and no amount of accuracy turns one into the act (the conservation theorem; the project's earlier
   note on predicted approval).

## Across generations [proposed]

The same structure governs both directions over successive generations:
- **Each generation enlarges D** (it can derive more). Restrictions certified for generation n may fail at n+1 unless
  certified against the unbounded closure. Possibilities gain routes and become more robust.
- **Each generation relinquishes.** It compresses, distills, deletes or drops distinctions judged irrelevant. Each
  relinquishment can pass a check against the rest ("still recoverable elsewhere", "benchmark unchanged"), yet
  together they can remove every route to a distinction. That is foreclosure, not legitimate extinction, unless
  someone with standing acted.

A governed transition between generations therefore needs four things, each tested by Demonstration A:
1. Restrictions re-certified against the new closure, or certified against the unbounded closure from the start.
2. Relinquishments evaluated jointly, or coordinated where a protected possibility is not invariant-confluent.
3. Constitution kept outside the intelligence: only acts by those with standing count, whatever the successor can
   represent.
4. The record of which distinctions are protected, and whose they are, carried forward. That is the register's role.

## Integration into the CAI stack

| Layer | What changes |
|---|---|
| **CAI (theory)** | Compression is relinquishment. CAI's thesis that instability comes from compressing distinctions away gains a legitimacy dimension: what matters is whether a loss was an authorized extinction or a foreclosure, and whether compressions that are each acceptable jointly remove a route. The six-stage pipeline (fine-tune, distil, repair, successor) is exactly the generational relinquishment above. CAI's own evidence stays as it was: the prospective claim failed twice on toy models, and showed a small incremental signal (partial r +0.146 and +0.203) that is not yet confirmed. |
| **Constraint persistence (measure)** | Persistence should be measured against the joint closure: is the distinction still derivable from all retained representations together, not from each separately? Two measures are missing: concurrent relinquishment (stages each checked against the others) and closure growth (restrictions that a more capable successor can derive around). |
| **Contradish (system)** | Already has: constitution separated from representation (owners' signatures; the conservation theorem); disputes preserved. Lacks: closure analysis, collective compliance (split purchase), legitimate extinction (companion notes), coordination of non-confluent relinquishments. |
| **Alignment application** | A safety guarantee that should survive more capable models must be stated against the unbounded closure or anchored in constitution, not in the model's inability to infer or chain. Self-modification and model succession are generational relinquishment, and need the four requirements above. |

**Integration of the verification and reconstruction findings.** Reconstruction is a composition: a verifier plus the
ability to enumerate candidates. Salting removes the enumeration route only for bounded D, so the guarantee is static.
Hiding without a public verifier removes the route for every D, so it survives. Attestation (the sixth power) and
constitution (the seventh) are the two powers that representations can imitate. The defense for both is the same:
check the record channel.

## Prior art by area

**Noninterference.** Noninterference was defined by [Goguen 1982](https://doi.org/10.1109/sp.1982.10014) (not read in
full). McCullough showed that several information-flow properties, including generalized noninterference, are not
preserved when systems are hooked together, and proposed restrictiveness, which is. McLean and Mantel mapped which
properties compose under which constructions, and Clarkson and Schneider recast security policies as hyperproperties,
explaining why such properties behave differently from ordinary safety properties. The expansion hazard in
information flow is therefore long established, with known composable alternatives.

**Inference control.** Statistical databases were shown to leak individual values through combinations of permitted
aggregate queries (Denning's tracker). Aggregation, where a set is more sensitive than its members, was analyzed by
Lunt. Dwork showed that no privacy definition can hold against arbitrary auxiliary information except by bounding
what any output can change, which is differential privacy. That makes DP the canonical guarantee that survives an
adversary's increased knowledge.

**Capability security and privilege escalation.** Capability systems tie authority to unforgeable references to avoid
ambient authority (Dennis and Van Horn). The confused deputy is the canonical composition of individually legitimate
authority into an illegitimate act (Hardy). Whether a right can leak through a sequence of individually permitted
commands is undecidable in general (Harrison, Ruzzo and Ullman), decidable in linear time for take-grant (Lipton and
Snyder), and tractable for restricted trust-management languages (Li, Mitchell and Winsborough). Attack graphs make
escalation through composed vulnerabilities explicit (Sheyner and colleagues). For language-model agents,
control-and-data separation addresses the same pattern (Debenedetti and colleagues).

**Compositional verification.** Assume-guarantee composition preserves properties when each component's assumptions
are discharged by the others (Abadi and Lamport). Universal composability preserves security under concurrent
composition by comparison with an ideal functionality (Canetti). For concurrent state changes, invariant confluence
is the exact condition for coordination-free safety (Bailis and colleagues), and write skew is the classic failure of
individually valid concurrent transactions (Berenson and colleagues; Cahill and colleagues).

**Dynamic authorization.** The Chinese Wall policy makes permission depend on history, preventing conflicting
combinations (Brewer and Nash). Separation-of-duty policies and their composition were formalized by Gligor and
colleagues. Usage control makes authorization continuous and mutable during use (Park and Sandhu).

**Epistemic logic.** Distributed knowledge, what a group knows by combining what its members know, was formalized by
Halpern and Moses. Secrecy in multiagent systems, including against coalitions, by Halpern and O'Neill.

**Institutional ontology.** Constitutive rules and "counts as" (Searle); legal powers distinct from permissions and
abilities (Hohfeld); institutionalized power in deontic logic (Jones and Sergot).

## Where existing approaches already solve it

| Problem | Already solved by | Left for contradish |
|---|---|---|
| Restrictions under composition | closure analysis, capability discipline, composable flow properties | applying them to authority over decisions, and re-certifying at each model generation |
| Relinquishment under concurrency | invariant confluence plus coordination; serializable isolation | identifying which protected possibilities are not invariant-confluent, and who may coordinate |
| Leakage across releases | differential privacy budgets; inference control | budgets held per distinction, by those with standing |
| Manufactured authority | unforgeable capabilities and signatures; the "speaks for" logic | readers that check the record channel, not representations (measured gap: models trust labels) |
| Collective institutional compliance | split-purchase and aggregation controls in procurement and audit practice | none built: decide checks one case at a time |

## Negative results, kept

1. Contradish certified both halves of a split purchase, each verified three ways [measured].
2. Per-grant review missed composed escalation in up to a third of random configurations [measured].
3. Guarantees certified against bounded reasoning failed when reasoning depth increased by one, in up to 10.6% of
   configurations [measured].
4. Concurrent legitimate relinquishments extinguished every copy in up to 33% of runs [measured].
5. Whether composed authority can leak is undecidable in general [known]. No checker can certify arbitrary grant
   systems against the unbounded closure; tractability needs a restricted policy language.
6. The reduction of composition to capture of derived distinctions is not effective, because derived distinctions are
   unbounded and ownerless.
7. CAI's prospective claim remains unconfirmed; nothing here strengthens it empirically.

## Open questions

1. Can the routes of a protected distinction be computed for realistic delegation-of-authority documents? The ten
   collected earlier are a natural test.
2. Which possibilities protected in contradish (an owner's ability to revoke, a disputed position, a receipt's
   opening) are not invariant-confluent, and so need coordination?
3. Can standing over a derived distinction be assigned at the moment it becomes derivable rather than after it is
   used, as the mosaic debate struggles to do?
4. Is there a useful measure of "intelligence-robust" certification between bounded closures and the unbounded one?
5. Can one register record both constitutive acts and declared routes, so that a successor generation can re-check
   restrictions and possibilities jointly?

## For counsel

Most mechanisms here are established prior art in at least one field, and that narrows what could be claimed. What
may remain:
- the seven powers governed by standing;
- the route formulation linking expansion and relinquishment hazards across generations;
- applying closure re-certification and coordinated relinquishment to model succession.

Nothing has been built or disclosed.

Sources (not web results):
- Measured: Claude Science runs, `composition_counterexamples.json`; a split-purchase run on a copy of the Demonstration
  A register.
- Code: `contradish/cli_start.py` (decide).
- Project notes: claude/conservation-2026-12-14.md; claude/predicted-approval-2026-12-21.md;
  claude/crossed-authority-split.md.
- Memory: the CAI research history.

Coverage:
- Bailis and colleagues came to me as an automatic summary of their full text; the other cited papers are marked "not
  read in full", so the field results rest on their established statements and not on a reading of each paper.
- All DOIs were checked against Crossref, with no retractions; Searle's book, Felt and colleagues' paper and the CaMeL
  preprint version were not separately checked.
- Legal points on apparent authority and the mosaic approach are flagged for counsel, not stated as law.
