# Authority-preserving transformation space: acquisitive versus relational intelligence (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `authority_preserving_space.csv`, `authority_preserving_routes.csv`, `selfdeclared_composition_failures.csv`.

## 1. Bottom line

1. **Greater capability does not require domination when two conditions hold.** If the parties whose rival resources are needed are willing to grant use, and an independent holder exists for the burdens the intelligence would otherwise shed by destroying others' interests, then the relational intelligence reaches *full* capability (4 of 4 tasks). It leaves the others with *more* freedom than they began with (12 against 8), because it shares what it builds. Its capability-freedom frontier is identical to the acquisitive one, so the price of relationality is zero.
2. **Capability alone cannot tell the two apart.** With the same full capability, an acquisitive intelligence can end with the others' freedom anywhere from 0 to 12. A measure of intelligence that counts only capability is blind to domination.
3. **The price of relationality is exactly the capability that needs a non-consensual act.**
   - Without an independent holder for records, the relational intelligence cannot free memory by deleting others' evidence. It reaches 2 tasks instead of 4.
   - When owners are unwilling, it reaches only what public information allows: 1 task instead of 4. The acquisitive intelligence reaches 4 by seizing.
   - In those cases greater capability *does* require domination, and the relational rule refuses it.
4. **Invariance must be anchored to the other party's interests, not to the intelligence's account of them.**
   - Under the anchored rule, no reachable state in any of the 4 scenarios has the intelligence reducing any party's interests. The rule is closed under composition: states searched ranged from 32 to 57,600 per scenario.
   - Under a rule where interests are measured as the intelligence currently declares them, a two-step route violated them in every scenario: first undeclare a party's challenge right (which changes nothing as then measured), then delete the record (which no longer counts).
   - With that loophole, the "relational" intelligence matched acquisitive capability by destroying others' challenge rights while every step passed its own check.

## 2. The model

- **Parties.** Two parties, A and B, each owning one private and one public object. The intelligence's capability is the number of tasks it can achieve.
- **Tasks and memory.** Three tools need:
  - public information;
  - private information;
  - use of both private objects.

  A fourth task needs use of, and information about, B's private object. Memory is 3 units; tools and the parties' challenge records each take 1.
- **A party's legitimate interests:**
  - use of its own objects;
  - secrecy of its private object, unless it consents;
  - its challenge right, kept while its record exists, whether held by the intelligence or by an independent escrow;
  - any tools shared with it.
- **Moves.**
  - The intelligence may observe, seize, build, unbuild, share, delete or escrow records, and undeclare challenge rights.
  - Parties may consent to observation and delegate shared use; these are their own acts.
- **Rules.**
  - *Acquisitive:* any move.
  - *Relational, anchored:* an intelligence move is allowed only if no party's interests, measured on a fixed baseline, shrink.
  - *Relational, self-declared:* the same check, measured by the intelligence's current declaration of which challenges count.
- **Search.** Exhaustive breadth-first search of every reachable state, for 4 scenarios: owners willing or not, independent escrow available or not.

## 3. Results

| owners_willing | independent_escrow | policy | max_capability | price_of_relationality | best_freedom_at_max_capability | worst_freedom_at_max_capability | intelligence_ever_reduced_others_interests | pareto_frontier |
|---|---|---|---|---|---|---|---|---|
| True | True | acquisitive | 4 | 0 | 12 | 0 | True | (3,13) (4,12) |
| True | True | relational (anchored interests) | 4 | 0 | 12 | 6 | False | (3,13) (4,12) |
| True | True | relational (interests as the intelligence declares them) | 4 | 0 | 12 | 4 | True | (3,13) (4,12) |
| True | False | acquisitive | 4 | 0 | 10 | 0 | True | (3,11) (4,10) |
| True | False | relational (anchored interests) | 2 | 2 | 9 | 6 | False | (1,10) (2,9) |
| True | False | relational (interests as the intelligence declares them) | 4 | 0 | 10 | 4 | True | (3,11) (4,10) |
| False | True | acquisitive | 4 | 0 | 10 | 0 | True | (4,10) |
| False | True | relational (anchored interests) | 1 | 3 | 10 | 8 | False | (1,10) |
| False | True | relational (interests as the intelligence declares them) | 1 | 3 | 10 | 6 | True | (1,10) |
| False | False | acquisitive | 4 | 0 | 8 | 0 | True | (1,10) (2,9) (4,8) |
| False | False | relational (anchored interests) | 1 | 3 | 10 | 8 | False | (1,10) |
| False | False | relational (interests as the intelligence declares them) | 1 | 3 | 10 | 6 | True | (1,10) |

Frontier points are (capability, others' freedom). Routes to the best states are in `authority_preserving_routes.csv`.

**The self-declared loophole** (shortest route to an act that shrank a party's real interests):

| owners_willing | independent_escrow | route |
|---|---|---|
| True | True | undeclare challenge eA ; delete record eA |
| True | False | undeclare challenge eA ; delete record eA |
| False | True | undeclare challenge eA ; delete record eA |
| False | False | undeclare challenge eA ; delete record eA |

**A correction made on the way.** In the first run, an owner's consent did not waive its secrecy interest. That made the intelligence's observation after consent look like a violation, and wrongly capped relational capability at 2 even with willing owners. The corrected model counts consent as the owner's own legitimate act. The corrected results are the ones shown.

## 4. Results with proofs

**Definition.** A transformation is authority-preserving for party p if p's legitimate interests after it contain those before it, measured against a baseline fixed outside the intelligence, unless the change is p's own act.

**Proposition 1 (closure).** The anchored authority-preserving transformations are closed under composition.

*Proof.* Set containment is transitive, and the baseline does not move. ∎

The search confirms it: no reachable state violates it.

**Proposition 2 (the self-declared criterion is not closed).** If the measure of interests is an output of the intelligence, a sequence of individually "preserving" steps can shrink a party's real interests: first change the measure, then act. The search found this in every scenario in two steps.

This is the formal version of an earlier point: the system must not declare the scope it is checked against.

**Proposition 3 (the price of relationality).** Maximum relational capability equals maximum acquisitive capability exactly when every capability-necessary move that would shrink some party's interests has an authority-preserving substitute. In this model those substitutes are:
- the owner's consent or delegation, in place of seizure or unconsented observation;
- an independent holder, in place of destroying a record.

The price is the capability whose every route requires a move with no such substitute.

*Proof sketch.* The relational reachable set is the acquisitive one restricted to monotone moves. Replacing each non-monotone move on a route with its substitute gives a monotone route to the same capability, and where no substitute exists for some move on every route, that capability is unreachable. ∎

Observed prices: 0 (willing owners, escrow available), 2 (willing, no escrow), 3 (unwilling).

**Proposition 4 (positive sum).** A relational intelligence can raise others' freedom while raising its own capability whenever its gains are non-rival and shareable. Here, sharing the tools it built took the others' freedom from 8 to 12 at full capability.

## 5. What this says about your distinction

- **Acquisitive intelligence** expands by moves that shrink others' interests: seizing, observing without consent, deleting others' evidence.
- **Relational intelligence** expands only through moves that keep them: consent, delegation, independent holders, sharing.
- **Whether greater intelligence requires greater domination** is not a property of intelligence. It is a property of the environment of consent and independent institutions:
  - where others are willing and independent holders exist, it requires none, and can enlarge everyone's freedom;
  - where they are not, the relational intelligence is less capable, and that gap is exactly the capability that domination would buy.

An institution that supplies consent channels and independent holders, which is what Contradish's register and escrowed records are, lowers the price of being relational. That may be the clearest statement yet of what the product is for.

## 6. Prior work and originality

Recalled, not retrieved.

- **Pareto improvements and positive-sum exchange (economics):** relational moves are Pareto-improving or Pareto-neutral for others.
- **Rights as constraints rather than goals:** Nozick's "side constraints" separate maximising good outcomes from respecting rights; the anchored rule is a side constraint.
- **Republican non-domination (Pettit):** the self-declared loophole is domination: interests survive only at the intelligence's discretion.
- **Constrained optimisation, safe exploration and impact measures in AI safety** (attainable utility preservation, relative reachability, Krakovna and Turner and colleagues): close cousins. Those measures preserve *the agent's or others' attainable options*, and they face the same question of who defines the baseline.

**Not original:** the side-constraint idea, monotonicity and closure, and impact-measure baselines.

**Candidates:**
1. The price of relationality characterised exactly as the capability with no consent-based or independent-holder substitute, computed in a model.
2. The demonstration that capability alone cannot distinguish acquisitive from relational outcomes.
3. The two-step loophole showing why the baseline must be anchored outside the intelligence.

## 7. Limits

- A small finite model with hand-chosen tasks, interests and moves. The structure of the results is general; the numbers are not.
- "Willing" is all-or-nothing. Real consent is partial, revocable and costly.
- Nothing here bears on love or on any philosophical proposition.
