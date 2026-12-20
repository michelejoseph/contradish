# Preregistration (protocol): does an intelligence's influence on its environment constrain its own development?

Status: PROTOCOL. The instrument is not yet built. This text fixes the design, hypotheses and analysis before any data
are collected or any model is called, and counts as frozen only if a timestamp proof
docs/PREREGISTRATION_ecology.md.ots exists beside it, dated before the first result in results/ecology/. Changes before
data collection are recorded as dated amendments below the text, never by editing it.

## The question

The ecology claim (docs/LAWS.md, laws 13 and 14; `formal/regeneration.py`, G10-G13) needs three links:

1. an intelligence's influence lowers the rate at which its environment produces independently discoverable
   information;
2. that lower rate later constrains the intelligence's own development;
3. protecting independent generators prevents the decline.

Link 1 has causal evidence: Stack Overflow posting fell about 25% within six months of ChatGPT's release relative to
platforms where it was restricted, more for the most widely used languages (del Rio-Chanona, Laurentsyeva and Wachs,
PNAS Nexus 2024). Link 2 has never been measured outside the laboratory. This study tests link 2 and, through a dose
response, link 3, using the uneven decline of Stack Overflow as a natural experiment.

## Design

**Units.** Programming-language features (functions, parameters, behaviours) introduced in public library releases,
for the 40 most-used Stack Overflow tags that map to package ecosystems (PyPI, npm, crates.io, Maven Central,
CRAN, RubyGems, Go modules, NuGet).

**Two cohorts of features.** PRE: introduced between 2020-01-01 and 2022-06-30. POST: introduced between 2023-07-01
and 2025-06-30, when Stack Overflow activity had fallen.

**Questions with executable ground truth.** For each feature, a question generated from the release notes, answered
by code, checked by running the code against the exact library version in a sandbox, with tests written from the
release notes before any model is called. Target: 30 features per tag per cohort (2,400 in all), sampled at random
from release notes, excluding deprecations and security fixes.

**Models.** Every publicly documented model generation with a stated training cutoff, from at least three vendors.
For each model, only features released at least 6 months before its cutoff are scored, so every scored feature was in
principle available to it.

**Lag matching.** A feature's LAG for a model is the time from the feature's release to the model's cutoff. PRE and
POST features are compared only within the same lag band (6-12, 12-18, 18-24 months), so recency alone cannot explain a
difference.

**Dose: the decline in independent generation per tag.** From the Stack Exchange data dump (CC BY-SA): monthly
questions and answers per tag, 2018-2025. DECLINE = the tag's observed activity from 2023-07 to 2025-06 as a fraction
of its 2018-2022 trend extrapolated, estimated before any model is scored and frozen in results/ecology/decline.json.

**Other generators, measured as controls.** Per tag and cohort: GitHub repositories and commits using the feature,
official documentation length, package downloads, and the feature's diff size (a complexity proxy).

## Hypotheses

- **E1 (link 1, replication).** DECLINE is below 1 for most tags, and larger for the most widely used.
- **E2 (link 2).** Within lag bands, accuracy on POST features is lower than on PRE features, after the controls:
  POST minus PRE accuracy, pooled across models, interval below 0.
- **E3 (link 2, dose).** The POST minus PRE gap is larger in tags with larger declines: the interaction of cohort and
  DECLINE is negative, interval below 0. **E3 is the primary test.** A gap with no dose response could be a general
  trend; a gap that scales with the loss of independent generation is what the ecology claim predicts.
- **E4 (link 3).** In tags whose independent generation held up (DECLINE in the top quartile, nearest 1), the POST
  minus PRE gap is indistinguishable from 0 (interval includes 0 and lies within ±0.05).

Analysis: mixed-effects logistic regression of correctness on cohort × DECLINE, lag band, the controls, with random
effects for model, tag and feature; intervals by cluster bootstrap over tags (10,000 draws). The claim that
intelligence's development is constrained by the health of its epistemic ecology, in this domain, is supported if E2
and E3 hold. It is refuted, in this domain, if E3's interval excludes the predicted sign or the estimated interaction
is within ±0.01 with an interval that excludes −0.03.

## Threats, and how the design meets them

- **Features got harder.** Diff size and test complexity are controls. The dose response (E3) is the main protection:
  harder features would not be harder specifically in tags where independent Q&A fell most.
- **Vendors changed training mixtures.** Random effects by model; results reported per vendor.
- **Other generators replaced Stack Overflow.** GitHub activity and documentation are measured. If they fully
  compensate, E3 fails, which is itself evidence about which generators matter.
- **Reverse causation (tags where models were weak kept their Q&A).** DECLINE is measured from activity, not model
  accuracy. Sensitivity analysis: DECLINE instrumented by the tag's pre-2022 popularity, which predicted the decline
  in del Rio-Chanona et al.
- **Contamination by model-written answers on Stack Overflow.** Reported as a share of POST-period answers flagged by
  Stack Overflow's own policy, per tag.

## Limits

One domain (programming), one kind of generator (public Q&A), observational. A positive result would show the ecology
link in this domain, not its size elsewhere. Building it needs the Stack Exchange data dump, package registries and
sandboxed execution of library code; none of this is built yet.
