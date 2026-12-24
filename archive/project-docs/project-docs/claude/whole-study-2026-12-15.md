# Whole study of contradish (2026-12-15)

## Size

| Measure | Count |
|---|---|
| Commits | 511 (322 since Nov 1) |
| Python modules | 418, about 145k lines |
| Test files | 245 |
| Docs | 145 |
| Subcommand names | 128 (front door shows 8 demos plus about 40 under --all) |
| Unreleased CHANGELOG sections since 1.82.0 | 10 |

The 10 unreleased sections cover boundary, learnability, explain, envelope, envelope-SDK, consensus, compact, channel and warrant.

## Works

- 57 documented offline commands in AGENTS.md: all run. The only 3 that exit non-zero need user files or an app (illustrative).
- 0 broken links across README, AGENTS and 145 docs.
- The public record ticks daily (index 23 on 2026-12-15).
- Tests are green on every merge.

## Problems found

1. **Stranded work.** PRs #38 to #43 merged into stacked branches and never reached main:
   - corroboration and the echo test;
   - survival of authority;
   - offline trial and manifest;
   - earned certainty and the certainty test;
   - facts by access, decisions by authority.
2. **Red CI.** Every push to main shows a red X from "CAI consistency check" (credit exhausted).
3. **PyPI is behind.** PyPI is 1.82.0; ten major additions are on main only.
4. **README has seven openings.** Five stacked bold headline paragraphs, each reading as the main idea.
5. **Evidence gap.** Every instrument built since Dec 13 is unrun on real models.
6. **Adoption.** 15 stars, 3 forks, 0 outside issues or PRs; 127 unique visitors and 791 unique cloners in 14 days.
7. **Breadth versus coherence.** 128 commands, plus about 14 orphan modules still undecided.

## Outcomes (2026-12-15)

1. **Stranded work landed:** PR #99 merged after 18/18 CI. The validator failure was `results/index.json` (not a leaderboard entry); it moved to `results-index.json` with every reference updated.
2. **1.83.0 prepared:** PR #109 merged (version bumped everywhere, CHANGELOG dated). Publishing waits on Michele pushing the tag `v1.83.0`.
3. **README rewritten:** PR #108 merged. One section, "One idea, everywhere AI compresses", with a table mapping where standing is lost (agents, memory, training, answers, law) to the instrument that carries it.
4. **CAI check weekly:** PR #107 is open with CI green. Auto mode blocked merging it because it changes a CI workflow; it waits on Michele.
5. Still open: credit for the preregistered studies; outreach (hearsay paper, MCP discussion, design partner); the orphan modules.
