# Standing leaderboard (built 2026-12-05)

Purpose: a public, reproducible ranking that creates pull without needing anyone to trust Michele first.

- **`contradish/leaderboard.py`**
  - The fixed test is transfer2's: 348 prompts, 247 pairs, 3 hand-written and 12 unseen generated policies, digest `d13b9964303628c3...`.
  - `run --model P:M` (repeatable; `--standing-line` adds the judged score).
  - `add --report` scores an existing report.
  - `page` writes a self-contained `leaderboard/index.html`, sorted by hand-written margin, with method, digest, reproduction commands and limits.
- **`scripts/leaderboard.sh`**
  - Defaults: anthropic:claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Set MODELS to add others.
  - Also adds the two 1.5B rows from results/transfer2-2026-12-04.
  - About 251k input tokens per model.
- **Current rows**, from existing results (hand-written margin, unseen generated margin):
  - Qwen 1.5B base: −0.22 [−0.51, +0.11]; −0.96.
  - Qwen 1.5B + contradish LoRA: +0.39 [+0.20, +0.67]; +0.74.
- **Page note:** it says `pip install "contradish>=1.75"`, so the leaderboard needs the 1.75 release before outsiders can reproduce it.
- **Next:** Michele runs the frontier models with a rotated key. Then publish the page as an artifact and send it to five people.
