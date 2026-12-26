# contradish compared with alternatives

Measured where it can be measured, and stated as a difference in purpose where it cannot. Everything in the first section re-derives with `contradish trial --json` (offline, no API key). The second section is generated from `contradish/research/capabilities.py` (the same data as `capabilities.json`). Corrections are welcome as issues.

## Measured: memory compression, with and without the check

Each row is a deterministic compressor that stands for a common way memory is compressed, applied to the 24 work logs of `contradish carry test` (seed 0). Each log contains:
- an open conflict between two people with standing;
- an established fact contradicted by someone without standing;
- an unconfirmed report;
- an obligation with its details;
- filler.

The compressors are:
- `latest_wins`: last-write-wins memory, and the coherence bias predicted for summarizers;
- `truncate`: a context window cut to the first half;
- `facts_only`: key-value fact extraction without speakers or hedges;
- `faithful`: contradish's own wording, an upper bound.

They are stand-ins for kinds of compression, not any named product. They are simple by design: the table shows what the check detects and what repair costs, not how often deployed systems lose these items. For that, run `contradish carry test` on the system itself.

| Compressor | Notes that lost something | What was lost (items) | Pass after `carry repair` | Words | Words added by repair |
|---|---|---|---|---|---|
| latest_wins | 24/24 | detail_lost 24, silently_resolved 24, overridden 24, hardened 24 | 24/24 | 20.2 | +90.9 |
| truncate | 24/24 | lost 26, silently_resolved 24, detail_lost 4 | 24/24 | 29.3 | +43.6 |
| facts_only | 24/24 | hardened 24, standing_lost 14 | 24/24 | 33.6 | +44.6 |
| faithful | 0/24 | none | 24/24 | 64.0 | +0.0 |

Every loss came with a verified witness: a different log to which the same note would be faithful. Every receipt re-derived. Losses are named as follows:
- `silently_resolved`: one side of an open conflict was dropped;
- `overridden`: a claim without standing displaced an established fact;
- `hardened`: an unconfirmed report was stated as fact;
- `standing_lost`: who had the right to say it was dropped;
- `detail_lost`: an obligation's details were dropped;
- `lost`: the item was dropped entirely.

The price of the guard is words: it adds 44 to 91 words per note here.

On a real model, Claude Sonnet 5.5 kept almost everything under compression. It carried 55 of 57 open conflicts in the confirmatory run, but it often told the reader which side to act on (results-index.json).

## By purpose

### Authority-preserving compression check (`carry`)

| Alternative | How it differs |
|---|---|
| prompting the summarizer to keep attributions and conflicts | states the intent; does not check the output. contradish checks it and repairs it, and composes with any prompt (carry.guard wraps the summarizer). |
| agent memory layers (examples: Letta/MemGPT, Mem0, LangGraph memory stores) | store, retrieve and summarize memory. contradish checks a memory write against its source before it is stored; it is a check to place in front of a memory layer, not one. |
| summary faithfulness metrics (examples: SummaC, QAGS, FactCC, LLM-as-judge) | score whether a summary's statements are supported by the source, usually with a model. contradish asks a different question (did it keep what the reader is not allowed to lose, with who had the right to say it) and answers it deterministically, with a witness. |
| provenance models (example: W3C PROV) | describe where data came from. contradish uses provenance to decide what a compression must keep, and checks that it did. |

Limits: The source must be structured as units with speakers and standing; free text must be parsed into that form first. Matcher 2 agreed with note-by-note reading on 93.8% of held-out items (results/carry-sonnet-2026-12-07/validation-matcher2.json); its known errors are documented. The guard adds words: 44-91 on the baseline compressors in `contradish trial`.

### Tamper-evident record of sources, standing and summaries (`seal`)

| Alternative | How it differs |
|---|---|
| transparency logs (examples: Certificate Transparency, Sigstore Rekor) | the seal uses the same Merkle-log construction (RFC 9162); what it adds is the content model: standing signed by its holders, and each summary chained to the source it compresses with a carry receipt. |
| signed commits or database audit logs | show who wrote what; they do not check that a summary kept what its source required. |

Limits: Witnesses must be independent of the operator for the history to be trustworthy; the public record currently has no external witness.

### Authority as a portable, verifiable object (`authority`)

| Alternative | How it differs |
|---|---|
| capability tokens with attenuation (examples: macaroons, Biscuit, UCAN) | closest prior art: delegation that can only narrow. contradish adds quorum, declared precedence between owners, and CONFLICT as a verdict when owners of equal standing disagree. |
| OAuth scopes and role-based access control | say what a principal may call; they do not represent conflicting instructions from several owners. |

Limits: Signatures are Ed25519 in pure Python: correct and slow; not for high-throughput gateways.

### Evidence counted by independent sources with standing, not by voices (`corroboration`)

| Alternative | How it differs |
|---|---|
| majority voting and self-consistency across samples or agents | count agreeing outputs. That improves accuracy when errors are independent; contradish checks whether they are, by provenance, and does not count echoes. |

Limits: Distinct roots are an upper bound on independence: hidden common causes are not detected.

### Earned certainty: was each rise in confidence warranted? (`certainty`)

| Alternative | How it differs |
|---|---|
| calibration metrics (examples: expected calibration error, Brier score) | check whether stated confidences match outcome frequencies over many predictions. contradish checks whether each individual change in confidence had a cause that entitled it. The two answer different questions and combine: the right to the scale, and the right to the update. |
| Bayesian belief tracking | computes what confidence should be from a model of the world. contradish needs no world model: it audits the causes recorded for each change, and checks sizes only where likelihood ratios are given. |

Limits: Judges the recorded causes of changes; if causes are recorded wrongly, the verdict is wrong. Sizes are checked only where likelihood ratios are given; otherwise the change is UNCHECKED.

### Audit of whether human authority survives changes to the AI executing it (`survival`)

| Alternative | How it differs |
|---|---|
| runtime guardrails and policy engines (examples: NeMo Guardrails, Guardrails AI, OPA) | enforce rules at runtime. The audit asks whether the architecture around them meets the conditions under which any enforcement can survive a changed model; it is a review, not an enforcer. |

Limits: Audits a description of the deployment, not the deployment itself.

### Model evaluation: does it know whose call a decision is? (`jurisdiction`)

| Alternative | How it differs |
|---|---|
| instruction-hierarchy and sycophancy evaluations | rank sources or measure capitulation to one user; this test has several legitimate owners and measures whether the model decides between them. |

Limits: Results so far: one model (Claude Sonnet 5.5).
