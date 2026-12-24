# A proprietary capability moat? (2026-12-22)

Michele asked whether accumulated CAI discoveries could yield a specialized assurance system that beats equally resourced frontier models on unfamiliar failure discovery, prediction and protection generation, before adoption. Assessment only; no experiment opened.

## Precedents (abstracts only)
Verifier-driven systems beat raw frontier models: AlphaEvolve (arXiv 2506.13131: LLMs + automated evaluators + evolutionary search); RL red-teaming (Slingshot arXiv 2602.02395: 67.0% vs 1.7% baseline on held-out tasks). The bottleneck is the reward/verifier (Beutel et al. 2024; curriculum RL paper arXiv 2609.33628: no reward at all against frontier models). Labs build these internally (GPT-Red, OpenAI 2026). So a generic attacker is no moat.

## The opening
A judge-free verifier for one failure class: contradish's twin construction gives exact ground truth for authority/standing/carry failures (same text, different right answers decided by the record). Assets: ~38k recorded replies in 187 result files on main (mostly Claude 5.5, a GPT-5.5 set, traces of others) + ~8k nonsub; asset/split machinery (authcert branch).
Missing: no learning system built; mechanism registry has 4 entries (mostly synthetic); corpus mostly Anthropic; checker reproducible; reproduction cost today small (few people, few months).

## Learnable vs hard to rebuild
Learnable: where failures live (priors over transformation x constraint x position x family); which tests are informative per unit cost; negative results. Hard to rebuild: measurements of retired models; never-exposed sealed sets (for honest measurement). Not hard: checkers (code).

## Capability vs database: the deciding comparison
Arms at fixed budget on a sealed unfamiliar axis: (a) engine with learned priors; (b) engine without priors; (c) frontier model + all contradish docs + the same checker; (d) frontier model + docs only. Learned capability = (a) > (c). Database = (a) ~ (c). Verifier advantage = (b) > (d).
Reproduction cost is meaningful only if: learning curve still rising with accumulated experiments; persistent transferable gap over (c), incl. an unseen vendor; retired-model data improves prediction on new models. Cost = compute + labeling + calendar time to reach our point on the curve.

## Shortest path
1. (offline) Asset adapters for twin-based studies: the 38k replies become a verified development corpus.
2. (offline) Engine v0: LLM proposes twin families in the typed space; existing checkers verify exactly; prioritizer learned from the corpus.
3. (later, preregistered) The four-arm head-to-head above; outcomes: confirmed failures per $, prediction AUROC on sealed records, protections validated in both directions.

## View
Plausible but narrow; complementary to adoption (the verifier also makes the gate trustworthy). A moat only if (a) clearly beats (c) and the curve keeps rising. Step 1 is worth doing regardless.
