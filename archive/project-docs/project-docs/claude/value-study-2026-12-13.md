# Value study, 2026-12-13 (night)

Two code-health studies (12-12, 12-13) found the code sound. This one asks where value comes from, and what limits it.

## Adoption, measured
- **GitHub:** 15 stars, 3 forks. Unchanged since 12-08. Zero issues or pull requests from anyone outside.
- **Visitors:** 128 unique in 14 days (77 on 12-08). Referrers: github.com 2, Google 2, PyPI 1.
- **Clones:** 10,229 (721 unique sources), almost all automation.
- **PyPI:** 1,138 downloads last week. By operating system, all time: null 2,474 (mirrors and bots), Linux 534 (mostly CI, including contradish's own), macOS 86, Windows 2. Real outside users are close to zero.

## The finding
The value of contradish is now limited by evidence and users, not by code. The 12-08 studies said this and recommended:
- a cross-vendor measurement;
- design partners;
- a smaller core;
- an outside review of the semantics;
- one release a week.

Since then, about 20 PRs added features (felicity, the core, the register, serve, legibility, the live policy). Each is sound and tested, but none added outside evidence or a user.

## What limits value, most serious first
1. **No real-model evidence for the newest claims, and none can be gathered right now.**
   - The Anthropic account is out of credit (found 12-13).
   - The core's value claim, that a brief of what took effect fixes failures raw messages cause, is one 42-call experiment away: `contradish felicity test` raw versus `--briefed`.
   - The cross-vendor sprint is 11 studies, about 3,034 calls per model: about 4.6M input and 0.76M output tokens per model, at current provider prices.
2. **The paper is stale and unpublished.**
   - papers/standing/standing.tex was last changed 12-03, has 227 lines, and is not on arXiv.
   - It lacks the non-derivability theorem, felicity and apparent authority, the live policy and legibility.
   - A citable preprint is the main way researchers and labs find work, and it needs no API key.
3. **No design partner.** The live policy (`contradish start` to register to governed decisions) is the first thing a company could deploy. No one has tried it.
4. **Everything is validated by its author.** The independent checkers guard against coding bugs, not against wrong semantics. No outside review.
5. **Surface area keeps growing:** 393 modules, about 70 commands, 135 docs. Feature work keeps crowding out evidence.

## What would make it much more valuable
1. Add API credit. Run felicity raw versus briefed (42 calls) on Sonnet 5.5 first, then the sprint on three Claude models plus one GPT and one Gemini model, sealed: the Standing Index.
2. Rewrite the paper around the core: the theorem, scope capture, the specification gap, the live policy as the remedy, and the briefed result once it exists. Michele submits it to arXiv.
3. One design partner running the live policy on a real policy (pharmacy refills, claims, or support refunds).
4. A feature freeze until 1 to 3 exist.
