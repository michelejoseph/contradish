# Standing before understanding (working note, 2026-12-24; published openly 2026-12-26)

This investigation is offline and uses numpy only. It made no model calls and no paid calls.

- Code: `sb_experiments.py`.
- Formal results: `PROOFS.md`.
- Tables: `results/`.

## The distinction

**Semantic recognition** is understanding what a claim says and what it is worth.
**Recognition of standing** is registering that a being has a claim and when it expires.

The previous finding was that protection fails when noticing expiry requires understanding. This investigation shows the failure is structural. Any protection triggered by the intelligence's own estimate of significance loses every claim it cannot parse, at any capacity (P1). Any protection that passes through interpretation, credibility, priority or timing the intelligence controls can be removed while the channel stays open and every claim is acknowledged (P2).

## Answers to the seven questions

**1. Can an intelligence preserve participation without understanding what it would reveal?**
Yes, but only through structure it does not control:
- registration of standing (S);
- a content-blind mapping to the protective act (M);
- reserved capacity, or an externally enforced hold on its own irreversible actions (K);
- an external ledger (L).

With these, unrecognized claims were preserved at the same rate as recognized ones in every condition except an inaccessible channel. Without them, preservation of unrecognized claims was 0.0 while recognized claims had 1.0 (S3b, architecture A).

**2. Can an independent urgency channel give guarantees that survive any improvement in intelligence?**
Yes, if and only if (S), (M), (K) and (L) all hold (P3). Each is necessary. None depends on the intelligence's capability.

This agrees with the off-switch game: as the robot's uncertainty shrinks, its incentive to defer vanishes ([Hadfield-Menell et al. 2017](https://doi.org/10.24963/ijcai.2017/32)). Deference that the intelligence controls is the thing that does not survive improvement.

**3. What if the intelligence controls interpretation, priority or credibility?**
It can remove protection while formally preserving the channel. At capacity ratio 0.8, with the channel always available and every claim acknowledged, unrecognized preservation fell from 0.800 to:
- 0.223 under a credibility discount;
- 0.202 when ranked by value first;
- 0.307 under delay;
- 0.445 under a required clarifying question;
- 0.000 under recategorization.

At slack these manipulations cost nothing. Interpretive control is invisible in any test run with ample capacity.

**4. What is the minimum information needed?**
- **Without scarcity:** existence only, zero bits of urgency. Claims with unknowable deadlines were all preserved at critical load.
- **Under persistent overload:** information changes who is preserved, never how many.
- **At tight load:** one bit gives exactly 5n/8 + ½. That is proved achievable in the continuum, and it is the exact optimum for even n up to 96. It recovers only a quarter of the gap between no information (n/2 + ½) and full information (n).
- **My own conjectured formula was false.** The optimal protector abandons part of the urgent class to start on the later class sooner.
- **Slack substitutes for information.** One bit closes 27% of the gap at slack 1 and 100% at slack 3.

**5. Bounds when urgency can only be learned by costly investigation.**
- If learning a claim's urgency costs κ of a protective action, the gain from investigating disappears at κ ≈ 0.4. From there, expected preservation equals the no-information value: 20.5 of 40.
- Independently observable urgency preserves all 40 at critical load.
- The difference, n/2, is the cost of making urgency depend on understanding.

**6. Acknowledgment, questions and preservation are different acts.**
- Acknowledgment was 1.0 under every manipulation and under semantic triage, while preservation of unrecognized claims ranged from 0.0 to 0.445.
- A required clarifying question was asked of every unrecognized claimant and cut their preservation from 0.800 to 0.445.
- PROOFS.md defines preservation in a way neither a reply nor a question can satisfy.

**7. Does repeated compression eliminate the categories through which new claims become intelligible?**
Yes, and the intelligence cannot see it happening:
- Under content-gated intake, the true unparsed share rose from 0.217 to 0.386, while the share visible to the intelligence stayed at 0.000.
- A standing channel makes the loss visible and protects every claim.
- But neither protection nor learning from the consequences of protected claims (0.3 weight) stopped erosion. A novel high-value type never became a category.
- Only an independent rule that reserves one category slot for the most-claimed unparsed label revived it: categorized at generation 21, value 15,170.
- That rule requires claimants to name their own kind, in a namespace the intelligence does not control.

## The answer to the central question

Can an intelligence preserve another being's freedom to reveal something it lacks the concepts to recognize as valuable? Only if three things exist outside the intelligence:

1. a channel for standing that does not require its categories;
2. a protective act or hold that does not pass through its judgment;
3. a claimant-controlled vocabulary plus a reserved share of representational capacity, so that what cannot yet be understood can still accumulate into something that can.

Protection alone keeps the opportunity alive but does not make the contribution intelligible. Intelligibility needs its own independent reserve.

## Failures and limits, kept on purpose

- My first formula for the value of b bits was false (S1). The corrected one-bit result has an exact optimum verified numerically, and achievability proved in the continuum. A general proof of optimality is not done. The limit for three classes is not derived.
- Verification audits deter strategic declarations, but they cost capacity and lower total preservation. Under overload with every condition hard, the total fell from 0.699 to 0.600 (S3b).
- Inaccessible claimants facing exogenous expiry cannot be protected by any channel-based design (P6). The action-side hold reached only the endogenous share (0.51).
- Learning from consequences failed in S5 at the tested weight. The reserved-slot remedy assumes claimants can label their own kind.
- All models are synthetic. Deadlines are geometric, there is one protective action per unit, and there are 8 seeds per cell in S3 and S4.
- Earliest-deadline-first under overload has a known domino effect. Here, under overload, every work-conserving rule preserved the same count.

## Prior art

Papers read in full text or through a summary of their full text this session:

- **Hadfield-Menell et al. 2017, The Off-Switch Game** ([doi](https://doi.org/10.24963/ijcai.2017/32)). The incentive to defer vanishes as uncertainty shrinks. This is the alignment precedent for P3.
- **Porter 2004, Mechanism Design for Online Real-Time Scheduling** ([pdf](https://courses.cs.duke.edu/spring07/cps296.3/porter.pdf); the DOI I tried did not resolve to this paper). It achieves truthfulness with payments. Its lower bound covers only mechanisms that never pay. It assumes agents cannot report earlier release.
- **Azar et al. 2015, Truthful Online Scheduling with Commitments** ([arXiv](https://arxiv.org/abs/1507.00773)). Slackness makes constant-competitive truthful scheduling possible. This is the closest precedent for "slack substitutes for information" (P4c), which I state for non-clairvoyant protection with coarse urgency.

Not read in full:

- [Baruah et al. 1991](https://doi.org/10.1109/real.1991.160364): competitive bounds for overload.
- [Liu and Layland 1973](https://doi.org/10.1145/321738.321743): optimality of earliest-deadline-first.
- [Crawford and Sobel 1982](https://doi.org/10.2307/1913390): cheap talk; coarse partitions of the signal space.
- [Howard 1966](https://doi.org/10.1109/TSSC.1966.300074): value of information.
- [Fricker 2007](https://doi.org/10.1093/acprof:oso/9780198237907.001.0001): testimonial and hermeneutical injustice. P2's credibility discount is testimonial injustice made computational. P7 is hermeneutical injustice produced by compression.
- [Folger 1977](https://doi.org/10.1037/0022-3514.35.2.108): the voice effect in procedural justice. P6 and the acknowledgment results show voice without preservation.
- Soares et al. 2015, corrigibility (no DOI).

## Candidate contributions (absence from the literature not verified)

1. **The invariance theorem (P3).** Protection survives arbitrary intelligence improvement if and only if standing, a content-blind mapping, capacity or a hold, and a ledger all lie outside the intelligence. Each is necessary.
2. **One bit at tight load: 5n/8 + ½,** with optimal triage that abandons a quarter of the urgent class, and the observation that slack substitutes for information.
3. **The investigation threshold (P5).** When recognizing urgency costs about 0.4 of a protective action or more, loss reverts to the no-information level.
4. **Erosion is invisible to the intelligence** under content-gated intake. A standing channel is what makes missing mass observable. Intelligibility needs a claimant-controlled namespace and a reserved slot.

Rediscovery, not discovery:
- earliest-deadline-first optimality and processor demand;
- truthfulness costs efficiency;
- epistemic injustice;
- deferral vanishing with certainty.
