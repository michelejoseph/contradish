# Whole-tool study, 2026-12-13 (after release 1.82.0)

## Update, evening of 2026-12-13 (PR #96 merged)

**Root cause of problem 1, found by the new error printing.** Every Anthropic call fails with "400 Your credit balance is too low to access the Anthropic API" (invalid_request_error), seen on the CAI job's first run after the merge. The retired-model hypothesis was wrong.

Nothing that calls a model will produce evidence until credit is added: the CAI job, the weekly observe, the rate rounds and any real-model study. The CAI job runs on every push to main, so it also uses credit on every merge.

Also done in #96:
- **Model fallback.** When the provider says a pinned default model is gone, the call moves to its 5.5 successor and says so. This is harmless now that the cause is known.
- **observe.** Failed calls are asked again in two further passes, after 30 s and 90 s, and every failed attempt is kept.
- **Slow tests.** `policy_gen.usable` and `transfer2.test_suite` are cached per process: the slowest test files went from about 7 min to under 2.
- **README.** It now opens with one story plus an index of every other question (716 to about 540 lines), and AGENTS.md is aligned.

## Verified working
- **Documented commands.** Every command in README.md and AGENTS.md that needs no placeholder (about 58) runs. `rules census` needs a git repository, and `lint example` exits 1 by design.
- **Doc links.** No broken links or doc references across 134 docs, README, AGENTS, CHANGELOG and llms.txt.
- **Tests.** The full suite passes: 3,569 tests, 42 skipped, 26 min on 2 cores.
- **Speed.** `import contradish` takes 0.2 s; help, demos and the Claude Code edit hook each take 0.2 to 0.3 s.
- **Bitcoin anchoring.** The first record checkpoint (entry 18) is now in Bitcoin, claimed at block 979742. Checkpoint 20 is pending.

## Problems, most serious first

### 1. The live evidence pipeline is not producing evidence (cause: API credit, see update)
- **CAI consistency check.** It fails on every push to main, which puts a red X on main.
- **Weekly observe.** The last run (2026-12-11) failed 19, 11 and 24 of 24 calls for Haiku, Sonnet and Opus 5.5.
- **rate.yml** has never run.
- **The public record** has 20 entries and 0 cosignatures (no outside witnesses).

### 2. Real-model evidence is thin next to the claims
- The standing studies covered only Anthropic models.
- act, legible, felicity, the live policy and the training environment have only scripted results.

### 3. The story is fragmented (addressed in #96)

### 4. CI costs about an hour per PR
- The suite takes 26 min on 2 cores and is not parallelized.
- It runs on 5 Python versions.
- test.yml triggers on push to every branch AND on pull_request, so every PR runs it twice.

Changing the trigger needs Michele's approval, because the workflow guards merges.

### 5. Sprawl
393 modules. About 14 are orphaned, listed in architecture-study-2026-12-12. Removing them awaits Michele's decision.

### 6. Plain-text onboarding
`contradish start` on plain text always stops at step 1 and asks the user to hand-write the exact form before anything else works.

## Next
1. Add Anthropic API credit, and consider running the CAI job only weekly rather than on every push (a workflow change, so it needs approval).
2. With credit: the first sealed weekly observation, and the two real-model experiments (raw versus briefed felicity, and legibility with two Claude agents).
3. CI trigger change (approval needed).
4. Plain-text onboarding: a model-drafted exact form for review.
