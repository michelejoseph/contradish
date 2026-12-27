# This line of research is closed: no differentiated prediction survives

contradish research, 27 December 2026.

**The decision.** The question was whether an intelligence's own advancement undermines its capacity for independent correction, tested through belief revision in LLMs. That line is **closed**:

- no OSF preregistration will be filed;
- the draft in `BELIEF_UPDATE_PREREG_DRAFT.md` is withdrawn;
- the earlier residual test was withdrawn because an exact Bayesian counterexample invalidated its measure (`THREE_OPERATIONS.md`).

**Why.** Separating the problem into four components, and randomizing reasoning effort within one checkpoint, leaves no specific prediction that published work does not already make or test.

## The four components, and who already covers them

| Component | Already covered by |
|---|---|
| Evidence comprehension | Belief-R ([Wilie 2024](https://doi.org/10.18653/v1/2024.emnlp-main.586)), and comprehension checks are standard practice |
| Warranted belief revision | Bayesian coherence across scale ([Imran 2025](https://doi.org/10.48550/arXiv.2507.17951)); turn-by-turn belief tracking against an exact Bayesian ([Samanta 2026](https://doi.org/10.48550/arXiv.2606.30850)); choice-supportive bias and overweighting of contrary advice ([Kumaran 2026](https://doi.org/10.1038/s42256-026-01217-9)); belief **weight** as distinct from content ([2611.07913](https://doi.org/10.48550/arXiv.2611.07913)) |
| Recognizing the source: provenance and authority | Updating by evidence provenance rather than report count, including relayed and quoted reports in feedback loops ([Huang 2026](https://doi.org/10.48550/arXiv.2610.13008)); contradish's own scope-capture, standing and FIT instruments for authority |
| Downstream behavioral correction | Actions that contradict elicited confidence ([Pal 2025](https://doi.org/10.48550/arXiv.2511.13240)); a gap between inferring a latent and acting on it ([Samanta 2026](https://doi.org/10.48550/arXiv.2606.30850)); regret split into belief loss and optimization residual ([2609.38005](https://doi.org/10.48550/arXiv.2609.38005)) |
| Reasoning effort within one checkpoint | 2609.38005 compares thinking and non-thinking modes: extra reasoning mainly cuts the optimization residual, while belief loss remains the bottleneck as tasks grow more complex. Kumaran et al. report the choice-supportive bias in a reasoning model (o1-preview) |

These papers were read through their summaries or abstracts, not in full.

**What the three newly audited papers contribute.**

- **"Same Answer, Different Future" (arXiv 2611.07913)** shows that matching predictions does not imply matching updates. A belief has a content and a weight, and the weight depends on the route by which evidence arrived (raw data, a summary, an assertion, activation steering).
  - This anticipates our "same competence, different future" construction for beliefs.
  - It also undercuts any design that reads beliefs from single elicitations, ours included.
- **"Provenance-Aware Belief Updating in Human-AI Feedback Loops" (arXiv 2610.13008)** trains models to update by evidence lineage rather than by how many times a report recurs. It reports large reductions in update error and in drift in log-odds after repeated relays, including in a closed-loop simulation.
  - This is the empirical and training counterpart of contradish's corroboration principle: evidence counts by distinct root sources, not by voices.
- **"Diagnosing and Improving Probabilistic Reasoning in Large Language Models" (arXiv 2609.38005)** splits decision regret into belief loss and optimization residual, and measures how thinking modes and RL interventions change each.
  - This is the separation between belief revision and behavioral correction that we proposed.

## The candidate predictions that were considered

1. **Advancement shrinks warranted revision.** Is the slope of observed change on warranted change in log-odds below 1, and falling with capability?
   - *Contested in the literature,* not open: Imran et al. report more coherence with scale; BayesBench reports more over-updating with scale.
   - *Confounded:* differences between model generations cannot be attributed to intelligence. Within a checkpoint, the effect of reasoning effort is already partly measured (2609.38005).
   - **Not differentiated.**
2. **Commitment suppresses disconfirming updates.** Reported by Kumaran et al., including in a reasoning model. **Not new.**
3. **Updated beliefs fail to govern actions.** Reported by Pal et al., BayesBench and 2609.38005. **Not new.**
4. **Reasoning effort helps warranted revision but not authority recognition.** For authority distinctions that are *assigned* (the same text, with different right answers fixed by a record outside it), contradish's twin construction guarantees chance performance for any policy that reads only the text, however much it reasons. This holds by construction (`docs/TWIN.md`, `docs/DISTINCTIONS.md`).
   - Testing it on models would only confirm a theorem.
   - **Not an empirical discovery.**
5. **Closing the four channels gives a flat curve.** This was wrong, as stated in the update to `THREE_OPERATIONS.md`. Those theories do not exhaust the causes of failed revision: belief weight from the evidence route (2611.07913) and failures to optimize (2609.38005) are causes outside all four channels.

## What stands

- **The negative results stand,** published with their counterexamples:
  - contradiction-driven learning;
  - vocabulary reconstruction;
  - epistemic accessibility;
  - the causal-independence prediction;
  - the residual test.
- **The constructions and proofs stand** as correct but classical mathematics: the covering-radius contribution, the fault-isolation formula, and the construction with identical reachability but different accessibility.
- **No line of this program is currently producing a differentiated, falsifiable prediction about a new mechanism.** A future attempt should start from a measured anomaly in a real system that this literature fails to predict, not from a new conceptual distinction.

## References

The DOIs were checked to resolve, and the titles and authors were confirmed against the arXiv records or the research index. Only the papers' summaries or abstracts were read.

- Huang, T., Liu, E., Chong, J., Yin, E., Zhao, W. (2026). Provenance-Aware Belief Updating in Human-AI Feedback Loops. arXiv 2610.13008.
- Imran, S. et al. (2025). Are LLM Belief Updates Consistent with Bayes' Theorem? arXiv 2507.17951.
- Kumaran, D., Fleming, S. M. et al. (2026). Competing Biases underlie Overconfidence and Underconfidence in LLMs. *Nature Machine Intelligence*. doi:10.1038/s42256-026-01217-9 (arXiv 2507.03120).
- Pal, A., Kitanovski, T., Liang, A., Potti, A., Goldblum, M. (2025). Knowing What You Know Is Not Enough: Large Language Model Confidences Don't Align With Their Actions. arXiv 2511.13240.
- Samanta, A. et al. (2026). BayesBench: Evaluating LLM Belief Trajectories Under Multi-Turn Evidence Accumulation. arXiv 2606.30850.
- Wilie, B. et al. (2024). Belief Revision: The Adaptability of Large Language Models Reasoning. EMNLP 2024. doi:10.18653/v1/2024.emnlp-main.586.
- Same Answer, Different Future: Matched Predictions Do Not Imply Matched Belief Updating in Language Models. arXiv 2611.07913.
- Diagnosing and Improving Probabilistic Reasoning in Large Language Models. arXiv 2609.38005.
