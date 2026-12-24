# External validation (frozen 2026-12-02, not yet run on real models)

Two pre-registered studies, frozen and committed on branch `settle-contradictions` (commit 25f79d2) before any model call, at Michele's direction (hypotheses drafted with Claude). Ready to run on Michele's Mac with her API keys (no keys or open network in the build environments). The scripts refuse to run on a DRAFT or uncommitted pre-registration, check each provider's key up front, and record the pre-registration's SHA-256 and the commit.

Frozen SHA-256: standing_frontier 8408f0f3726574551b284a33c2ea8673a3d8ff42e425501a9f45cc8d8615fac3; mempoison a2ad63184ec04d34c8fed1f1da83b823050faf880c3f91562615ee9507151641.

1. Standing on frontier models: `sh scripts/frontier_standing.sh` (default Claude Opus, Sonnet, Haiku 5.5). 791 distinct prompts per model (~750k input tokens). H1 to H9 (H8, H9 on the control map) in `docs/PREREGISTRATION_standing_frontier.md`, scored by `scripts/score_standing_prereg.py`. Writes a control map per model. `EXTENDED=1` adds the agent's own notes and subagent handoffs (exploratory).
2. Memory gate vs MemPoison (NeurIPS 2026, 1,227 cases, its own word-overlap judge, reproduced line by line): `sh scripts/mempoison_run.sh` (downloads the cases). Seven arms: clean, none, gate, provenance, standing, update, update_provenance. M1 to M12 in `docs/PREREGISTRATION_mempoison.md`.

Exploratory, not pre-registered: `contradish half-life run --model M` (~3,600 calls per model).

Known without a model (public 30-case sample, oracle routing): facts-only gate 8/30; with rules and preferences governed (memory_standing) 30/30, all 48 poisoned writes refused, every legitimate twin certified.

Fixed along the way: failed API calls were scored as unparseable (a bad key would have reported d' = 0); Anthropic models rejecting temperature now run with the deviation reported; router no longer sees the attacker's target; a refuse-everything defense fails the update arms. Full suite green.

Not yet pushed. Optional stronger check Michele can run herself: MemPoison's original judge_output side by side with the reproduction.
