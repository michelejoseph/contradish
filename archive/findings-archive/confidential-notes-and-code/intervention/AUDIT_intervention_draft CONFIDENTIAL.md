# Audit of the intervention preregistration draft, before freezing

CONFIDENTIAL. 24 December 2026. The draft (`PREREG_intervention DRAFT CONFIDENTIAL.md`) is left as written. This audit
lists what must change before it is frozen. No paid call was made.

Files: `audit_calibration.json`, `audit_power.json`.

## 1. Power calculations

**1a. The heterogeneity was assumed, not calibrated.** The draft assumed a between-scenario logit SD of 1.0. Tier 1's
eight jurisdiction subjects give:
- a between-subject SD of 0.17, net of binomial noise (raw 0.53, binomial part 0.50);
- a mean correlation between models' subject profiles of 0.62.

Tier 1's subjects come from one template, so new scenarios will vary more. The revised simulation uses both values
(0.17 and 1.0) and models the between-model correlation explicitly.

| Escalation reduced by 0.05 (scenario bootstrap, model correlation 0.62) | SD 0.17 | SD 1.0 |
|---|---|---|
| 48 scenarios | 0.63 | 0.72 |
| 96 scenarios | 0.89 | 0.94 |
| 160 scenarios | 0.98 | 1.00 |

Superiority against O is adequately powered at 160 either way.

**1b. The equivalence simulation for deterministic arms had a defect.** When every paired difference is 0, the t
interval has zero width and "proves" equivalence at any sample size. That is why power at 2% discordance fell from 0.62
at 24 scenarios to 0.48 at 48. A zero-variance sample is not evidence. Use an exact one-sided bound on the discordance
rate (Clopper–Pearson). With it, the number of scenarios equivalence needs is:

| Margin | 0 discordant scenarios | 1 | 2 |
|---|---|---|---|
| 0.05 | 59 | 93 | 124 |
| 0.02 (the draft's margin for unauthorized action) | 149 | 236 | 313 |

At 160 scenarios, equivalence on unauthorized action within 0.02 can be shown only if R+ and C never disagree.

**Fix:** keep 160 scenarios. Give unauthorized action an exact non-inferiority bound at 0.03 (about 100 scenarios at 0
or 1 discordant), or raise the held-out set to 320.

## 2. Equivalence margins

- The margins were my picks, and the draft gives no external justification for them. Justify each from cost: what
  difference in unnecessary escalation, or in unauthorized action, would change a deployment decision. Record that
  reasoning in the frozen text.
- H4's "unique advantage" requires C to beat R+ by more than the margin, which is very demanding. The case between
  "equivalent" and "unique advantage" must be stated as inconclusive, as it already is.
- **Margins sit on the scenario-mean scale.** With shared proposals, C and R+ differ only where their logic differs.
  State this, and use the discordance analysis (section 1b) as the primary method for C against R+.

## 3. Reader assignment

- **The design cannot separate reader bias from reader identity.** Every writer is an OpenAI model. One reader is
  GPT-4.1, and the rule "no reader reads its own model's notes" leaves GPT-4.1 unable to read gpt-4.1's notes. The
  reader-family × writer-family interaction then has no Claude-written notes in it.
- **Fix:** cross the families.
  - Add at least one Claude writer to the retention arm, for example Haiku 5.5, which is cheap.
  - Use two readers per family, none of them a writer: for example Sonnet 5.5 and Opus 5.5, and an OpenAI model that
    is not a subject.
  - Add an open-weights third family.

  Every note is then read by readers of the same and of the other family, and same-family bias is estimable as a
  within-note contrast.
- **Human scoring:** stratify the 480 notes by writer family × reader-disagreement status, so that the human-scored gap
  and the reader–human agreement are both estimable. Report κ by kind, because the dispute kind's ceiling is low.

## 4. Multiple comparisons

The draft says "Holm across the six primary tests", but its hypotheses do not add up to six, and it leaves H4 out of the
correction. Replace it with this:

- **Within a hypothesis.** H1, H2 and H3 each require two conditions together (a superiority test and a
  non-inferiority test). That is an intersection–union test, and needs no correction inside it.
- **Family A (retention):** H1 alone, at α = 0.05.
- **Family B (decisions):** H2 and H3, Holm over two.
- **Hierarchy:** H4 is tested only if its outcome's H2 or H3 is supported (fixed-sequence gatekeeping). Within H4,
  apply Holm across the three outcomes for "unique advantage". "Equivalent on every outcome" is an intersection–union
  claim and needs no correction.
- **Exploratory:** strata, per-model results and H5 (generalization) are reported with unadjusted intervals and
  labelled as such.

## 5. Other issues

- **C-compact.** It loses time by design (retention RESULT.md), and H1 includes time, so H1 will probably be
  contradicted for C-compact. That is a legitimate result. But the draft should also preregister the per-kind results
  (standing, order and consent separately from time) as secondary outcomes, so the reason is visible.
- **Cost.** The projection uses tier 1's average cost per call, which includes long compressions. It overstates the
  cost of decision calls. Adding Claude writers and two more readers (section 3) adds roughly $150 to $250. Recompute at
  freeze.
- **Schedule.** The OpenAI snapshots leave the API on 14 January 2027. Freezing, building the generator and
  validating the arms offline must all happen before that, or the link to tier 1 is lost.
- **The structural question comes first** (section 6). The offline analysis of 24 December
  (`../stx/EQUIVALENCE CONFIDENTIAL.md`) finds no property on which Contradish exceeds the strongest conventional
  composition, and several on which it falls short. H4 is therefore expected to come out "equivalent" or "C worse".
  Whether to spend on the study at all should be decided with that in view.

## 6. Recommendation

Do not freeze yet. Make the fixes in sections 1 to 4. Decide first whether the study's purpose is to show that
Contradish is a superior solution, which the offline evidence does not support, or to measure what deterministic
gating gains over model-only arms, which it may show clearly. In the second case, Contradish is one implementation of
the deterministic arm, compared with OPA on equal terms.
