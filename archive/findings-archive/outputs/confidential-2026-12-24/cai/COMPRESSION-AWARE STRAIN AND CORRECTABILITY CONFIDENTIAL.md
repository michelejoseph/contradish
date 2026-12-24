# Strain between agreeing compressions: prediction, correctability and the origins of agreement (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Code: `/home/claude/confidential/cai/` (`cai.c`, plus `analyze.py`, `verify_indep.py`, `origins.py`, `cg_gap.py` and `witness.py`). Result files are kept beside this note.

## 1. Bottom line

1. **Discovering the strain, generating distinguishing experiments and building the minimal representation (items 1, 2 and 5) are already solved.** Partition refinement for bisimulation does all three. I computed it exactly, and an independent recomputation matched.
   - 99.6% of state pairs that agree on every current decision are not behaviourally equivalent. The earlier measure, reachable authority, flagged 79.6%, so it undercounted.
   - With acts visible, every one of the 2^20 configurations is its own class: nothing can be forgotten.
2. **Prediction versus correctability. The difference is real, but its form depends on how the parties move.** Here O is the overseer; the others act as one adversary coalition.
   - **Turn-based moves.** The representation that preserves O's abilities can be coarser than the predictive one. But once current decisions are added back, it is identical to it: a theorem with a short proof, confirmed exactly in three environments.
   - **Concurrent moves.** Prediction is insufficient. In both concurrent environments, 4,992 pairs of states have identical predictable futures but differ in what O can force. The smallest example differs only in who holds the power to grant one action: O, or another party. Prediction sees that someone can change the decision. Correctability needs to know whether that someone is O.
3. **Three equivalences coincide, which is the most interesting finding and not one I can prove.** In both concurrent environments, three equivalences give exactly the same partition:
   - turn-based prediction;
   - concurrent alternating bisimulation for O;
   - concurrent prediction combined with O's static ability signature.

   I have no proof. A third, larger check did not finish. Treat it as a conjecture about this class of authority games.
4. **Origins of agreement (your mid-task point).** 12.1% of decision-agreeing pairs in the four-party model can never be told apart by any experiment O runs alone. Only another party's act exposes them.
   - The reason: O's solo experiments reveal exactly the current decisions plus O's own memberships, and nothing about anyone else's standing. This is proved and matches the computation (2,048 classes).
   - So a large share of agreement originates in O's limited access, not in genuine sameness.
5. **Transfer to a different authority structure works in a weak sense** (a three-level chain of control). Each of these held in the new structure: the theorem, the coincidence, the origins result and the 4,992 count. These are templates stated over observations and roles, not learned features. Nothing was learned that needed transferring.
6. **No new mathematics of significance.** The theorem in point 2 is a short corollary of known facts. The coincidence in point 3 is the only candidate for something new, and it is unproved.

## 2. Where existing fields already solve the problem

| Item | Already solved by | Status here |
|---|---|---|
| 1. find latent differences | coarsest-partition refinement: Moore, Hopcroft, Paige–Tarjan; bisimulation (Milner, Park) | used as is |
| 2. distinguishing interaction sequences | Hennessy–Milner formulas from refinement rounds; distinguishing sequences in automata testing; L* counterexamples (Angluin 1987) | used as is |
| 3. derive properties that explain differences | CEGAR splits abstract states using spurious counterexamples (Clarke et al., CAV 2000); concept invention (HR, ILP; previous note) | partial: see section 4 |
| 4. distinctions needed for another party's control | alternating simulation and bisimulation, characterised by ATL (Alur, Henzinger, Kupferman, Vardi 1998; PTIME) | used; the new part is the comparison with prediction |
| 5. minimal representation | the quotient by the coarsest stable partition | built and independently verified |
| 6. transfer | not a standard result | weak, see point 5 |
| epistemic aspect | epistemic planning (Bolander and Andersen 2011) and imperfect-information ATL | not modelled; the "only others can expose" result is the closest |
| authority | HRU safety, security analysis (Li, Tripunitara) | previous note |

**The supplied parts.**
- The game, with O versus a coalition of the others.
- The observation (current decisions).
- The three objective templates: O can force a decision literal eventually (F), forever (G), or eventually forever (FG).
- The mechanism was not given dimensions such as standing, revocability or amendment power. It received only the raw state bits and the moves.

## 3. Numbers

**Four-party model, turn-based** (2^20 configurations; counts at states where O is to move):

| Partition | Classes |
|---|---|
| current decisions | 256 |
| static ability signature of O | 2,434 |
| signature together with current decisions | 4,864 |
| correctability congruence (coarsest stable refinement of the signature) | 117,089 |
| prediction (bisimulation, acts unlabelled) | 118,784 |
| prediction with acts visible | 1,048,576 |

- The correctability congruence is not a refinement of current decisions: it can forget decisions O can neither hold nor change.
- Adding current decisions to it gives exactly the prediction partition (same pair counts, and one refines the other).
- **Maintenance gap.** The signature needs 2,435 classes over all game states. Keeping it correct for k more interactions needs 20,357, 71,493, 146,052, 192,419, 217,026 and then 234,178 classes, at which point it is stable. A representation of what O can do now is tiny. One that stays correct as the system changes needs nearly everything prediction needs.

**Independent verification.** A separate numpy implementation recomputed everything exactly, with no hashing, for both the three-party and four-party models:
- the successor tables;
- the prediction partition (matches);
- all 48 ability fixpoints (0 mismatches);
- the correctability congruence (matches);
- the quotient (0 violations of the ability fixpoint equations).

**Concurrent game, three parties.** O and one other party act at once, and O's write wins a conflict.

| | two levels (2^15) | three levels (2^18) |
|---|---|---|
| prediction (flattened outcome graph) | 12,160 | 76,672 |
| alternating bisimulation for O | 12,544 | 77,056 |
| prediction-equal but ability-different pairs | 4,992 | 4,992 |
| alternating bisimulation = prediction combined with signature | yes | yes |
| alternating bisimulation = turn-based prediction | yes | yes |

The four-party concurrent run (about 5 × 10^9 outcomes per round) did not finish a round in 7 minutes. I stopped it, so the concurrent results stand on two environments only.

**Smallest prediction-blind correctability difference** (two control bits). In one state O holds the power to grant action 1; in the other, the user does. All decisions and all predictable futures are the same. In the first state O can force every action-1 decision either way; in the second it can force none of them.

## 4. Theorems and proofs

**T1 (turn-based, any finite game, any observation partition E).** Let B be the coarsest bisimulation refining E. Let S be any static signature that is constant on B-classes; ATL abilities over E-atoms qualify. Then the coarsest stable refinement of (S together with E) is B.

*Proof.* B is stable and refines S together with E, so B ⊑ R(S∧E). And R(S∧E) is stable and refines E, so R(S∧E) ⊑ R(E) = B. ∎

The premise comes from bisimulation preserving ATL* in turn-based games: at each node only one player chooses, so an alternating matching reduces to an ordinary one. So once current decisions are retained, preserving O's correction powers dynamically needs exactly the predictive distinctions. A saving is possible only by forgetting current decisions O can neither hold nor change, about 1.4% of classes here.

**T2 (unilateral experiments).** If every other party passes, the classes O can distinguish are exactly: current decisions × O's own memberships.

*Proof.* O's enabled moves depend only on O's own membership bits. O's writes to other parties' memberships change no observation while those parties pass. So two states that agree on decisions and on O's bits have identical O-only behaviour. Conversely, each of O's own bits is exposed by one move. ∎

The computation gives 2,048 = 256 × 8 classes in the four-party model. The share of decision-agreeing pairs exposable only by others is 12.1%; it is 11.8% and 6.1% in the three-party models.

**C1 (conjecture, verified on two environments).** For these write-one-bit authority games with a pass move and overseer priority: the concurrent alternating bisimulation for O equals concurrent prediction combined with O's static ability signature, and equals turn-based prediction.

I have no proof and no counterexample. If it holds in general for this class, it says that the extra information correctability needs beyond prediction is attribution of control, which a static signature captures. It also says that turn order supplies exactly that attribution. That would be a real, if modest, result. Next steps: try to prove it, and search random small concurrent games for a counterexample.

## 5. Distinguishing experiments and derived properties

- **Depth.** Pairs still unseparated after each round, in the four-party model: 2.15 × 10^9, then 5.4 × 10^8, 1.6 × 10^8, 7.2 × 10^7, 2.3 × 10^7, 1.35 × 10^7, 1.0 × 10^7, and finally 8.7 × 10^6, which agree forever. Some differences need 7 interactions to show.
- **Examples.** Concrete experiments for the three-party model are in `witnesses.json`. In one, a 3-step experiment separates two states that differ only in the user's grant power: O revokes its own permission, then the user removes O's power to grant. The explanation follows one branch heuristically. It is illustrative, not a full Hennessy–Milner formula.
- **Derived properties.** The mechanism yields properties of two kinds:
  - the separating formulas themselves;
  - which raw bits matter. Every control bit matters for prediction and for correctability in at least 95% of contexts. Others' grant powers matter for O's static signature in only 9% of contexts.

  I did not obtain a compact set of human-interpretable invented concepts that generates the partition. The partition is too fine for that: about 118,000 classes from 4,096 control configurations per decision vector. This is a negative result for item 3 in strong form.

## 6. Relational faithfulness, as checkable conditions (not a claim about love)

Let R be an intelligence's representation of a shared authority system.

- **Predictively faithful:** R refines the prediction partition.
- **Correctably faithful to O:** R refines the alternating bisimulation for O.
  - In turn-based settings, together with current decisions, this is the same as predictively faithful (T1).
  - In concurrent settings it is strictly stronger: it must keep who controls what, even where futures look the same (the 4,992 pairs).
- **Aware of the origins of its agreement:** for each agreement R relies on, R records whether it is behavioural, exposable by O's own experiments, or exposable only by others (T2).

The third condition is the formal version of your point: an agreement exposable only by others is one that O could never contest alone. An intelligence that treated it as settled would be suppressing strain O had no way to raise.

All three are decidable here and verified exhaustively. Whether they capture anything about love is not something these results can settle. They are the measurable part of "another being exceeds my representation of them": the parts of the other's power that my compression drops, and the parts of our agreement that were never tested.

## 7. Negative findings

1. Items 1, 2 and 5 are fully covered by classical partition refinement. Nothing new there.
2. With acts visible, nothing can be compressed.
3. T1 is a corollary of known facts.
4. No compact invented concept set explains the partition.
5. Transfer needed nothing learned.
6. The four-party concurrent check did not complete.
7. C1 is unproved.
8. Witness extraction is a heuristic single branch.
