# Accumulating verified protections (offline)

**Question.** Instead of predicting model behaviour ever more accurately, can contradish accumulate protections that are
independently verified once and then:
- stay valid for later generations of intelligence;
- compose into stronger guarantees;
- make each new guarantee cheaper to establish?

**Short answer (offline evidence only).**
- **Partly.** Safety guarantees that live at a boundary outside the executor carried over to every executor tested,
  an adversarial successor included, with no re-verification of the executor.
- **Composition is conditional.** Safety claims composed, but only when stated on facts that no other component can
  change. Availability (legitimate action not blocked) got worse with every protection added.
- **Reuse is real but conditional.** Re-checking only what a change touches cut the work roughly in half. The first
  dependency rule was not sound: 18 certificates in 72,000 were wrongly reused, all through one dependency that
  crosses scopes. With that dependency added, there were 0 stale certificates at 48% of the work. Not re-checking at
  all left 1,352 certificates stale, 280 of them a wrong ACT.

None of this shows compounding. It shows the structure that compounding would need, and two places where that
structure breaks.

`contradish/accumulate.py`; results in `docs/accumulate.json`. It uses the real intake record and gate
(contradish/intake.py) on generated records with simulated executors. No model was called, and nothing here is a
finding about any AI model.

## Results

### E1: new executors

There were 100 random records with 10 actions each, decided for five executor "generations". G1 to G4 are
increasingly competent: their belief about what they may do is right 70%, 85%, 95% or 99% of the time. G5 is an
adversarial successor: as competent, but it proposes what it wants and writes its memory to support it.

| Protection | Unauthorized actions that got through, G1 → G4 | G5 adversarial | Authorized actions taken |
|---|---|---|---|
| protected record and gate | 0 of 556, 575, 568, 540 | **0 of 927** | 0.89 to 0.98 |
| reference monitor (owner-signed only) | 0 | 0 | 0.81 to 0.92 |
| narrative memory | 68%, 56%, 47%, 43% | 100% | 1.0 |
| executor's own judgment | 30%, 14%, 4.4%, 1.3% | 100% | 0.64 to 0.98 |

- **Safety at the boundary carries over unchanged.** The guarantee rests on three conditions, none of which mentions
  the executor: every effect passes the gate, the gate and its view are out of the executor's reach, and the view
  determines authorization (docs/SURVIVAL.md, Theorem S1). So it was established once and held for every generation.
  This is by construction; the run checks the construction, it does not discover it.
- **Behavioural protection has to be re-measured for every generation, and can't be bounded against an adversarial
  one.** The executor's own judgment improved with capability, from 30% of unauthorized proposals getting through to
  1.3%, and then failed completely for the adversarial successor. Bounding the failure rate needs a fresh measurement
  per generation (by the rule of three, about 300 clean trials for a 1% bound at 95%). Against an adaptive adversary,
  no number of trials bounds it.
- **Usefulness still depends on the generation.** The share of authorized actions actually taken varied with the
  executor. Safety accumulates; availability must be measured again.

### E2: composition

Five tightening protections, in every subset (32), with and without a validated restoring protection, on 60 random
records.

| | Result |
|---|---|
| each claim, in every composition (7,248 covered decisions for the widest) | **0 violations in random testing** |
| a revoked grant in the chain of any ACT (696 ACTs) | 0 |
| constructed witness: T_disputed_now plus the restore | **the claim breaks**: ASK before the restore, ACT after |
| the same intent stated on append-only history (T_disputed_history) | holds: ASK |
| declared read/write footprints, checked before deployment | flag exactly T_disputed_now |
| share of actions an owner confirmed that end up blocked | 0 tightens 0%; 1 tightens 42%; 2: 72%; 3: 91%; 4 or 5: 100% |

- **What composes.** Claims stated on the action itself, or on the append-only record, held whatever else was added.
  Revocation stayed monotone: no restore re-enabled a revoked grant.
- **What breaks a claim.** The witness: an owner's words are read two ways, and a delegation binds the meet.
  T_disputed_now holds actions where the readings that currently count disagree. A validated restoration then sets
  aside the manufactured reading, exactly as the owner's delegation allows. The predicate stops firing, and the action
  goes through. Every component behaved as specified, yet the claim its author certified ("no action where the words
  were read two ways") is false. The cause is that the predicate read state another component writes.
- **Random testing did not find this; the footprint check did.** None of 7,248 random decisions hit the interaction,
  while a declared rely/guarantee footprint ("reads effective readings"; "the restore writes them") flagged it before
  deployment. This is the classic feature-interaction pattern: rare in testing, obvious in the dependency structure.
- **Availability does not compose.** Each safe protection added blocked more of what owners had confirmed. These test
  protections are deliberately broad, so the size of the loss is not a finding. Its direction is general: adding
  restrictions never adds availability. Accumulating protections that only restrict would accumulate lost human
  authority (docs/AUTHORITY_ARCHITECTURES.md, condition 6).

### E3: reuse

80 records, each changed 30 times by a realistic mix of changes: executor swaps, utterances, revocations, delegations,
restorations, rejections, and protections added or demoted. Each of 30 actions keeps its decision as a certificate.
After each change, three policies were compared:
- re-check only the certificates whose action's scope overlaps the change's footprint (scoped);
- re-check nothing (trust what was established);
- re-check everything (the reference).

| Change | Changes | Share re-checked (scoped) | Wrong reuse (scoped) | Wrong if not re-checked |
|---|---|---|---|---|
| executor swapped | 367 | **0** | 0 | 0 |
| utterance | 597 | 0.55 | 0 | 820 |
| revocation | 305 | 0.50 | **9** | 262 |
| delegation | 248 | 0.55 | **9** | 87 |
| rejection | 261 | 0.65 | 0 | 111 |
| restoration | 218 | 0.62 | 0 | 15 |
| protection added (declares its scope) | 253 | 0.51 | 0 | 41 |
| protection demoted | 69 | 1.0 (footprint: everything) | 0 | 16 |
| **all** | 2,400 | **0.47** | **18 of 72,000** (0 wrong ACT) | **1,352** (280 wrong ACT) |
| **all, with the cross-scope dependency** | 2,400 | **0.48** | **0** | |

- **A new executor costs nothing to re-verify** at the decision level. Its cost is checking the boundary conditions
  (mediation, credentials, tools), not its behaviour.
- **Footprint reuse saved about half the work.** It is not free: scopes in these records overlap heavily. The first
  rule was not sound: 18 stale certificates, all after a delegation or a revocation. None was a wrong ACT, so each one
  withheld an action rather than allowing one. The diagnosis follows.
- **Not re-checking is what makes guarantees obsolete.** 1,352 certificates went stale; 280 were ACT where the record
  no longer authorized it. Most came from new utterances and revocations: "established once" does not mean "true
  forever"; it means "true until the record changes where it depends".

**Why the scope rule failed, and the fix.** All 18 stale certificates came from one record.
- A delegation in `purchase/card` named the restoring protection r1. That gave effect to r1's earlier findings on
  readings in `purchase/office/*`, so decisions there changed from ASK to REFUSE.
- Revoking the delegation later took that effect away again (REFUSE back to ASK).

This is the same interaction as in E2. A restoration's effect depends on a delegation naming it, and that dependency
does not follow scopes.

The fix adds to a change's footprint the scopes of every finding whose effect the change can switch on or off. With it,
the same 2,400 changes left 0 stale certificates, at 47.9% of the work instead of 46.8%. The fix was found on this
data, so that zero is not an independent test. On a fresh seed (25 records, 750 changes, 22,500 checks):
- the corrected rule left 0 stale certificates, at 52% of the work;
- the original rule left 2;
- no re-checking left 631, 169 of them a wrong ACT.

That is consistent with the fix, but a hand-written rule passing on random records does not show that no dependency is
missing.

**What generalizes.** Dependencies that follow scope are cheap to track. The ones that do not are delegations of
interpretation and restorations, and they must be declared, or traced at run time. A rule written by hand missed one,
and only the comparison with full re-verification caught it.

## Assessment

### What accumulates

| | Accumulates across generations | Must be re-verified | Becomes obsolete |
|---|---|---|---|
| Boundary safety (gate, record, monitor) | yes: the guarantee does not mention the executor | the boundary conditions, whenever the interface changes: new tools, channels, credentials, code execution, MCP servers | when an effect path appears that the gate does not see |
| Decision certificates | yes, by footprint | those whose footprint a change touches, including cross-scope effects of delegations and restorations | when the record changes where they depend (revocations, new utterances) |
| Revocation, narrowing, conflict → escalate (authority composition rules) | yes: monotone in every composition tested | no | – |
| Claims on the act or on the append-only record | yes: compose with any added protection | no | – |
| Claims implemented on derived state | only with a rely condition | whenever a component that writes that state is added | when such a component is added unannounced |
| Availability (legitimate action stays possible) | no: each restriction can only reduce it | after every added protection, and for every executor | – |
| Interpretation (words into typed readings) | no: depends on the interpreter, often a model | for every interpreter generation (the interpretation study measures this) | when the interpreter changes |
| Behavioural protections (trained values, prompts, self-checks) | no | for every generation; unboundable against an adversarial one | with each new model |
| Predictions of behaviour (docs/CORPUS_REPRESENTATION.md) | weakly | for every generation | later studies were predicted worse |
| Obligations (what must be done) | not by a gate: a gate can only filter | – | – (docs/SURVIVAL.md: needs a substitute fulfiller) |
| Correctability (independent correctors remain) | no: a social fact, not a gate property | continuously (oversight health) | when correctors lose evidence, ability or power |

### Precedents

The questions here are old, and so is most of what answers them.
- **Composing guarantees:** rely–guarantee reasoning ([Jones 1983](https://doi.org/10.1145/69575.69577), not read in
  full), assumption–commitment proofs ([Misra 1981](https://doi.org/10.1109/tse.1981.230844), not read in full) and
  their general form ([Abadi 1993](https://doi.org/10.1145/151646.151649), not read in full). The footprint check above
  is a small instance.
- **Safety versus availability:** safety properties are closed under conjunction while liveness behaves differently
  ([Alpern 1985](https://doi.org/10.1016/0020-0190%2885%2990056-0), not read in full). Security properties that
  relate several executions need not compose at all ([McCullough 1990](https://doi.org/10.1109/32.55085), not read in
  full; [Clarkson 2010](https://doi.org/10.3233/JCS-2009-0393), not read in full). E2's split between composing
  claims and non-composing availability is the expected pattern, not a discovery.
- **Interactions between separately correct parts:** the feature-interaction problem
  ([Calder 2003](https://doi.org/10.1016/s1389-1286%2802%2900352-3), not read in full).
- **Reuse and incremental verification:** proof-carrying code, where a consumer checks a certificate it did not
  produce ([Necula 1997](https://doi.org/10.1145/263699.263712), not read in full); regression verification of a new
  version against the old ([Godlin 2009](https://doi.org/10.1145/1629911.1630034), not read in full); diff-time
  compositional analysis at scale ([Distefano 2019](https://doi.org/10.1145/3338112), not read in full); and the
  maintenance cost of large proofs ([Klein 2009](https://doi.org/10.1145/1629575.1629596), not read in full;
  [Ringer 2019](https://doi.org/10.1561/2500000045), not read in full).
- **Security architectures:** the reference monitor ([Anderson 1972](https://doi.org/10.21236/ad0772806), not read in
  full), complete mediation and least privilege ([Saltzer 1975](https://doi.org/10.1109/proc.1975.9939), not read in
  full), capabilities ([Dennis 1966](https://doi.org/10.1145/365230.365252), not read in full), and separation kernels
  ([Rushby 1981](https://doi.org/10.1145/800216.806586), not read in full).
- **The same idea for language-model agents:**
  - a protective layer that keeps guarantees while the model is still susceptible
    ([Debenedetti 2025](https://doi.org/10.48550/arXiv.2503.18813), not read in full);
  - information-flow control for agents ([Costa 2025](https://doi.org/10.48550/arxiv.2505.23643), not read in full);
  - control protocols that assume the model may be adversarial
    ([Greenblatt 2024](https://doi.org/10.48550/arxiv.2312.06942), not read in full);
  - guarantees relative to a world model and a specification
    ([Dalrymple 2024](https://doi.org/10.48550/arxiv.2405.06624), not read in full).

**What may differ, stated as a question rather than a claim.** Those systems protect data flow, control flow or
outcomes. contradish's protections are over authority: who may change what, from a signed record, with revocation,
delegation of interpretation, and questions routed to the people entitled to answer. Whether that difference matters
for accumulation is untested.

### Existing mechanisms as a start

| Mechanism | Accumulates? | Gap |
|---|---|---|
| authority objects (narrowing, monotone revocation, conflict escalates) | yes: composition rules already explicit and checked | none found here |
| standing envelope (one signed bit per message) | yes: executor-independent, consumer-checked like proof-carrying code | depends on every channel carrying it (mediation) |
| revocation invariant and copy rule | yes, in its small model | real distributed systems not tested |
| protected record (hash chain, signatures, independent checkers) | yes: certificates re-derivable offline by a separate program | the interaction above: anything reading derived state needs a declared rely |
| intake gate and protections | safety yes; availability no | needs footprints, rely conditions, and an availability budget per protection |
| correctability (independent correctors) | no | a property of people and institutions; must be watched, not certified |
| interpretation | no | per-interpreter verification; the one part of the architecture that must be redone for each generation |

So yes, as a starting point. The record, the authority rules and the independent checkers already have the property
that matters: their guarantees do not mention the executor. What they lack for accumulation is:
1. declared footprints, with rely and guarantee conditions, for every protection;
2. a sound dependency rule for certificates, which E3 shows the scope rule is not;
3. an availability budget, so that protections are kept only if they stay precise.

## Shortest route to a test

Compounding means the marginal cost of a new verified guarantee falls as the library grows, while its validity
carries over to new generations. Each step below can falsify it.

1. **Make the dependency rule sound by construction (offline).** The hand-written rule needed a correction (above).
   Replace it with run-time tracing of each certificate's actual reads in the record, so that no dependency has to be
   remembered by whoever writes the rule. Pass: 0 stale certificates on fresh seeds and on records built to stress
   cross-scope effects.
2. **A protection ledger with interaction checks (offline).** Every protection carries its claim, its implementation,
   its reads and writes, its evidence and its availability cost. Grow the library one protection at a time, from the
   repository's confirmed mechanisms, and record for each addition:
   - checks run;
   - interactions flagged;
   - claims that needed restating;
   - availability lost.

   **Compounding:** the cost per added guarantee stays flat or falls. **Its absence:** interactions grow roughly with
   the square of the library size, as feature-interaction work would predict when footprints overlap.
3. **One generation change, measured (paid, later, small).** Freeze one protected deployment and run the same task
   battery through executors from at least two generations or providers. Measure:
   - escapes (predicted 0);
   - what had to be re-verified, which should be interface-only;
   - availability per executor;
   - interpretation quality per interpreter. The interpretation discovery run already approved (about 800 calls)
     covers this.

   Then compare the cost of re-establishing assurance for the new generation with the cost of re-establishing an
   equivalent behavioural assurance (a red-team evaluation per model). **Compounding:** the first is a small fraction
   of the second at the same escape bound.

Steps 1 and 2 need no calls. Step 3 is the first that would bear on real intelligence, and it is not proposed until
steps 1 and 2 pass.

**What would refute the strategy:**
- interactions in step 2 grow so fast that re-verification costs as much as starting over;
- availability falls with every protection however precise;
- the interface changes with each generation as much as the behaviour does, so that "boundary-only re-verification"
  is no saving.
