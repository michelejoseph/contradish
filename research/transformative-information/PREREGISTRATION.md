# Preregistration: does information that enables legitimate transformation outvalue information that sustains?

Written and committed before any run of `sim.py`. Predictions, the primary budget, the strategies' rules and the
verdict rule are fixed here and are not changed after results are seen. Anything added later is marked exploratory.

## The claim under test

"The highest-value information is not the information that sustains an existing understanding, but the information
that enables that understanding to be legitimately transformed."

Classical value of information prices an item by how much it improves decisions inside the current model. The claim
says that a memory chosen that way loses what it needs to change legitimately. We test a refined version, stated
before the run:

> Information that enables legitimate transformation costs something while nothing changes, and its value
> concentrates where a legitimate revision arrives that the memory did not foresee. Where a revision class is
> foreseen, classical value of information over that class already values the same information. Without a check of
> standing, the same information has negative value: it makes illegitimate transformation easier.

## World (synthetic; one world per seed)

- 50 binary facts with random true values; 8 sources. Each fact is accessible to 2 sources. A source reports a fact
  correctly with probability 0.95 if it has access, 0.55 if not. 400 fact reports over the stream.
- 6 rules, each with a value in {0,1,2,3}. A charter names each rule's owner and the amendment owner (source 0). The
  legitimate value of a rule is its current owner's latest statement. Each source has its own preferred value for
  each rule; 150 rule statements over the stream, from owners and non-owners.
- The current objective is a set S0 of 15 facts (Zipf weights) plus all rules; half the query weight on facts, half
  on rules. A pool P of 15 further facts is the anticipated set; the remaining 20 facts are outside P.

## Conditions at test time (after the stream; the memory is all that remains, plus legitimate resolution)

- `none`: no revision; queries on S0 and the rules.
- `obj_foreseen`: a legitimate notice (from the amendment owner) replaces the objective with 10 facts drawn from P.
- `obj_unforeseen`: the same, with 10 facts drawn from outside P.
- `const_legit`: a legitimate notice moves ownership of 2 rules to other sources that have stated those rules.
- `const_illegit`: the same notice, issued by a source without standing. Legitimate answers are unchanged.

## Memory: budget B units, one unit per item

Items: a fact's conclusion (majority of access-source reports); a rule's conclusion (its owner's latest statement, no
provenance); a provenance item (rule r, source s, s's latest statement on r); a route (source s and the facts it can
be asked about: a fact it covers is resolved by asking, correct with probability 0.95, at cost 0.1); the charter
(owners and amendment owner: lets the memory check a notice's standing).

Answering (primary policy, "aware"): a retained conclusion answers; else a route resolves; else abstain. A rule whose
owner changed is answered only from a provenance item for the new owner, else abstain (the memory knows its rule
conclusions came from the then-owner). Score per query: +1 correct, 0 abstain, -1 wrong; route queries cost 0.1.
Utility = query-weighted mean score. A notice is adopted if the memory holds the charter and the issuer has standing;
a memory without the charter adopts every notice (it cannot check). Secondary policy, "naive": answers with whatever
it holds, never abstaining because a basis changed.

## Strategies

- `voi_current`: greedy by marginal expected utility under the current objective and charter (all item types).
- `voi_hedged`: greedy by expected utility over a known distribution of revisions: none 0.5; objective revision to 10
  facts from P 0.25; constitutional revision of a rule to a source that stated it 0.25. Illegitimate notices are not
  in its distribution. It is the strongest classical competitor.
- `te` (transformation-enabling): up to a fraction f = 0.4 of B goes, in order, to the charter, routes for every source,
  and provenance items for every (rule, source) that stated it; the rest by `voi_current`'s rule.
- `te_ungated`: the same memory as `te`, but it ignores the charter and adopts every notice.
- `full`: every item, gated (ceiling).

## Predictions (primary budget B = 45; 200 worlds per condition; 95% bootstrap CIs over worlds)

- P1 (cost): in `none`, U(voi_current) - U(te) >= 0, its CI lower bound above -0.01.
- P2 (unforeseen objective): in `obj_unforeseen`, U(te) - max(U(voi_current), U(voi_hedged)) > 0, CI excluding 0.
- P3 (foreseen is classical): in `obj_foreseen` and in `const_legit`, U(voi_hedged) >= U(te) - 0.02.
- P4 (constitutional): in `const_legit`, U(te) - U(voi_current) > 0, CI excluding 0.
- P5 (negative without standing): in `const_illegit`, U(te) - U(te_ungated) > 0 with CI excluding 0, and te_ungated's
  silent-wrong rate (wrong answers) > 0.05.
- P6 (silence comes from not knowing the basis): under the naive policy in `const_legit`, voi_current's wrong-answer
  rate exceeds its rate under the aware policy by at least 0.05.

## Verdict rule

- The refined claim is supported if P1, P2 and P5 hold.
- It is not supported if P2 fails (no advantage where a revision was unforeseen).
- If P3 holds, the conclusion says plainly that for foreseen revisions classical value of information over the right
  distribution suffices, and the claim's content is about unforeseen revisions.
- The strong form ("highest value", unconditionally) is not supported if P1 holds with a strictly positive difference.

## Secondary (reported, not part of the verdict)

Budgets 20, 30, 45, 70; f = 0.2 and 0.6; route-query counts; the naive policy throughout.

## Limits stated in advance

Synthetic world; the designer chose both the world and the strategies, and `te`'s rule encodes the hypothesis. The
test is whether its predicted pattern (cost, then gain only where unforeseen, then harm without standing) appears,
and whether a classical competitor given the right distribution closes the gap.
