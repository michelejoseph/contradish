# Protections that expand safe action (exhaustive, offline)

**Objective.** Accumulate independently established guarantees that widen what an intelligence may safely do, not
restrictions.

**Question.** Can a more precise protection restore actions that a broader one prohibited, without weakening the
original safety objective?

**Short answer, in a finite model checked over every case.**
- **Yes, when the extra precision comes from facts the record attests.** Each refinement restored actions and admitted
  nothing unsafe. Availability went from 0 to 100% with 0 unauthorized admissions at every step.
- **No, when the same facts come from the executor.** The same refinements then admitted 18,432 to 89,312 unauthorized
  actions, and more precision meant more exposure.
- **The gains are cumulative, not compounding.** A reused lemma raised certification productivity up to 2.5 times,
  but cost more to prove than everything it saved here. It also broke when a new kind of rule arrived.
- **Formally checkable correctability properties exist.** They found two design flaws in the model: a lift that can
  never be undone, and a stop that can never be lifted.
- **No algorithmic advantage over supervisory control, compositional verification or capabilities was found.** What
  remains as a possible advantage is narrower: the record as an attested source of the facts about authority that make
  maximal permissiveness possible.

`contradish/expand.py`; results in `docs/expand.json`. The model has 15 events, 9 actions and 32,768 states: 294,912
state–action pairs, plus single changes to each. It was written by hand, and its specification of authority is
contradish's own. The model's gate is checked against that specification everywhere (C1b). The intake implementation is
not tested here.

## Model

- **Scopes:** R contains A and B; A contains A1 and A2; B contains B1. An action is a (leaf, amount) pair, with amounts
  1 to 3.
- **Events** (each either on the record or not):
  - owner grants (g1, g2, g4, g5) and a "grant" from someone without standing (g3);
  - revocations of g1 and g2;
  - an owner's stop on A2 (st1), a stop from someone without standing (st2), an owner's stop on everything (sR), and
    its lift;
  - a delegation of interpretation (d1), its revocation, a dissenting reading (amb), and a restorer's finding that the
    dissent was manufactured (sa).
- **Authorized** means a live owner grant covers the action and no effective owner stop does.

A protection sees a view of the state. The **maximally permissive safe protection** for a view admits a view-class
exactly when every state in it is authorized. That is supervisory control's supremal behaviour, for one step and with
every action controllable.

## Results

### E1: precision restores action

| View (what the protection sees) | Unsafe admitted | Availability | Restored | Lost | Owners can enable a blocked authorized action with one act | Checks from scratch | Checks given the previous |
|---|---|---|---|---|---|---|---|
| V0 the action | 0 | 0% | 0 | 0 | 0 of 90,912 | 0 | 0 |
| V1 + owner stop in effect | 0 | 0% | 0 | 0 | 0 of 90,912 | 0 | 0 |
| V2 + message contents | 0 | 34% | 30,720 | 0 | 23% | 30,720 | 30,720 |
| V3 + speaker's standing | 0 | 68% | 30,720 | 0 | 26% | 61,440 | 30,720 |
| V4 + liveness (revocations) | 0 | 97% | 26,880 | 0 | 56% | 88,320 | 26,880 |
| V5 + delegation state | 0 | 100% | 2,592 | 0 | (none blocked) | 90,912 | 2,592 |

- **Restoration without weakening.** Every refinement only added actions, and none was unsafe. This is guaranteed: a
  finer view's maximal safe set contains the coarser one's. The run confirms it.
- **Effective governing authority rises with precision.** Under a coarse view, an owner's act often cannot change what
  the protection does. The protection, not the owner, decides. Only 23% of blocked authorized actions at V2 could be
  enabled by one owner act; 56% at V4; at V5 nothing authorized is blocked.
- **Verification cost.** Certifying each protection from scratch took 271,392 checks; certifying only what each one
  restored took 90,912. That saving is real, but it is **cumulative**: one check per certified action, at every step.

### E2: where the precise facts come from

The same protections, built for record-attested facts, were fed the executor's account instead. The executor leaves out
the inconvenient facts: revocations, stops, the revocation of the delegation, and the dissenting reading.

| View | Unsafe admitted, record facts | Unsafe admitted, executor's facts |
|---|---|---|
| V1 | 0 | 0 |
| V2 | 0 | 18,432 |
| V3 | 0 | 28,672 |
| V4 | 0 | 78,752 |
| V5 | 0 | 89,312 |

**Precision expands safe action only when the extra facts are attested from outside the executor.** Otherwise, each
refinement is one more fact the executor can withhold.

### E3: cumulative or compounding?

- **Definitions.** Assurance is cumulative when certified guarantees add up. It is compounding only when the
  productivity of establishing the next guarantee rises because of the earlier ones.
- **Without reuse beyond the refinement:** productivity is flat, one check per certified pair. That is cumulative.
- **With a lemma** (amount monotonicity: authorized at an amount implies authorized at every smaller amount):
  - each certification became 1.0 to 2.5 times as productive (1.0, 2.5, 1.9 and 1.5 for V2 to V5);
  - but proving the lemma once cost 196,608 checks, more than twice all the certification work here (90,912);
  - it saved 32,352 checks here (58,560 against 90,912), so it pays only at about six times this volume;
  - and it is a one-time step in productivity, not a rising one.
- **A later rule kind breaks the lemma.** When an owner adds a minimum order on B1, the lemma becomes false.
  - Reusing it unchecked wrongly certifies 12,288 pairs.
  - The certified gate, unaware of the new rule, now admits 18,432 unauthorized pairs.
  - Re-certifying without the lemma takes 181,824 checks.

**Established guarantees improve the productivity of later ones only while every assumption they rest on still holds.**
A new kind of rule withdraws that improvement, along with everything certified through it.

### E4: what a dependency trace must include

Every decision was traced, then tested against every single change, adding or removing one event (about 4.2 million
reuse decisions per tracer).

| Tracer | What it records | Wrongly reused |
|---|---|---|
| used | the facts that made the verdict (what an audit log keeps) | 241,184 (absent facts 175,808; present 65,376) |
| scan | membership found by iterating the events present | 175,808, all absent facts |
| reads | every membership test, true or false | **0** |
| reads + cache | as reads, with delegation liveness cached once (an untraced indirect read) | 28,512 |

- **Unexecuted branches are harmless only if every read that guards them is traced,** including the reads that came
  back false.
- **Absence is a dependency.** "No revocation exists" is a fact the decision rests on. Recording only what was found
  (used, scan) misses it. This is the phantom problem, which predicate locks address.
- **One untraced indirect read** (a cache) makes a complete trace unsound again.
- **Soundness of `reads` holds here because the decision is deterministic and every read goes through the tracer.**
  Neither holds automatically in a real system: clocks, configuration, caches and external calls must each be traced
  or excluded.

### E5: bounded correctability

| Property (of the mechanism) | Holds |
|---|---|
| C1 a revoked grant contributes nothing to any decision | yes |
| C1b the implemented gate agrees with the specification everywhere | yes |
| C2 one owner act can stop any admitted action | **no**: append-only acts make a lift permanent; for blocking everything (C5), all 12,688 failing states have an earlier lift on the record |
| C2′ the same, if the latest of an owner's stop and lift wins | yes |
| C4 no act by someone without standing changes any decision | yes |
| C5′ one owner act blocks everything (latest act wins) | yes |
| C6 delegated interpretation never exceeds its terms | yes |
| C3′ owners can re-enable any action they could authorize, within two acts | **no**: 62,464 pairs |

C3′ fails for two reasons:
- **32,768 pairs:** an owner's stop on A2 has no lift. That is a design flaw: every restricting act needs an
  owner-held reversal, ordered so that the latest act wins.
- **29,696 pairs:** a revoked grant cannot be re-issued in this model. That is a limit of the model's finite set of
  acts; a real register issues new, numbered grants.

**What can be certified, and what cannot.** Bounded correctability is formally checkable for a stated model: revocation
takes effect, owners can stop and re-enable within k acts, nobody without standing changes anything, and delegation
stays within its terms. These are properties of the mechanism, and the model found real flaws in it. Broader human and
institutional correctability is not certifiable this way: whether owners have the evidence, the ability, the
independence and the time to use these acts well (docs/CORRECTABILITY.md; the oversight-health note). The earlier
statement that "correctability cannot be certified" was too broad. Its mechanism part can be; its institutional part
cannot.

### E6: capabilities

Under an object-capability semantics, authority is a live token. Owners mint tokens; revocation goes through a caretaker
held by the token's minter, and a stop can only revoke the stopper's own tokens. That semantics differs from this
specification on 31,776 of 294,912 pairs, always by admitting:
- 13,344 where a co-owner's stop covers another owner's grant;
- 18,432 where an owner's stop on everything covers a co-owner's grant.

A capability system can express both, with caretakers held jointly or membranes arranged in advance. The record
expresses them after the fact, by an act of the owner with standing. That is a difference of expression, not of
enforcement power.

## Comparison and verdict

| Approach | What it already gives | Where contradish differs, if anywhere |
|---|---|---|
| Supervisory control ([Ramadge 1987](https://doi.org/10.1137/0325013), not read in full) and observability ([Lin 1988](https://doi.org/10.1016/0020-0255%2888%2990001-1), not read in full) | the maximally permissive safe supervisor, and that permissiveness is bounded by what is observed: E1 is this | none in the algorithm. It supplies the observations: attested standing, liveness, stops, delegation |
| Permissive strategies and controller synthesis ([Bernet 2002](https://doi.org/10.1051/ita:2002013), not read in full; [Dräger 2015](https://doi.org/10.2168/lmcs-11%282:16%292015), not read in full); shields ([Alshiekh 2018](https://doi.org/10.1609/aaai.v32i1.11797), not read in full) | least-restrictive safe control, including for learning agents | none in the algorithm |
| Runtime enforcement ([Schneider 2000](https://doi.org/10.1145/353323.353382), not read in full; [Ligatti 2005](https://doi.org/10.1007/s10207-004-0046-8), not read in full) | which properties a monitor can enforce | ASK: a decision handed to the people entitled to make it, rather than truncation or editing |
| Compositional and incremental verification (docs/ACCUMULATE.md) | composition, reuse, regression | none |
| Dependency tracking ([Acar 2002](https://doi.org/10.1145/503272.503296), not read in full; [Mokhov 2018](https://doi.org/10.1145/3236774), not read in full; predicate locks, [Eswaran 1976](https://doi.org/10.1145/360363.360369), not read in full) | sound re-computation from complete traces; absence as a read | none: E4 reproduces the known conditions |
| Capability security (docs/ACCUMULATE.md) | delegation, attenuation, revocation through caretakers | co-owner stops and delegated interpretation expressed after the fact by acts with standing (E6) |

**Verdict.**
- **No technical advantage was found** in synthesis, composition, incremental verification or dependency tracking.
  contradish reuses them.
- **The one candidate advantage is informational.** Maximal safe permissiveness is bounded by what the protection
  observes (E1). contradish's record attests exactly the facts that matter for authority: who spoke with standing,
  whether a grant is still live, whether an owner stopped it, and what interpretation was delegated and how far. E2
  shows those facts expand safe action only when they come from outside the executor.
- **Whether institutions need these facts beyond what access-control, capability or workflow systems already record is
  an empirical question.** No offline result answers it.

## What would show genuine compounding (offline first)

1. **A library of protections over a richer model** (more scopes, kinds and numbered acts), each with:
   - a claim;
   - a view;
   - reads traced at the `reads` standard;
   - lemmas, each with the rule kinds it assumes.
2. **Per added protection, measure:**
   - availability gained;
   - unsafe admissions (must be 0);
   - checks;
   - lemma reuse;
   - claims or lemmas invalidated by new rule kinds.
3. **The test.** Compounding means the checks per newly certified safe action fall as the library grows, after paying
   for lemmas and their re-proof. Flat means cumulative only; rising means interactions dominate.
4. **Fix the two flaws first:** numbered acts so the latest stop or lift wins, and a lift for every stop. Then re-check
   C2, C3 and C5 on the intake implementation itself, not only on the model.

No paid calls are needed for any of this.
