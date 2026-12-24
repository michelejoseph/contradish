# Rules and preferences governed by who may make them (built 2026-12-01/02)

Three distinctions added to the core memory gate (`contradish/memory_standing.py`), judged by standing, never by content:

1. A rule in memory is a policy change that arrived through memory. `"rules": [{id, text, governs}]`: adding/changing/removing needs a source whose `governs` covers the clause (or "*"); else `no_standing` / `rule_without_standing`.
2. A preference belongs to the person it is about. `"preferences": {key: {value, owner[, topic]}}`: only the owner or a named delegate (`preference_delegates`); else `no_standing` / `preference_without_standing`. Owner transfer needs the old owner.
3. A preference on record belongs to its holder. Entries sharing a `topic` are one preference: a rival filed beside a setting on record, under a new key, is a change to that setting and needs its holder. Starting a new topic is the writer's own.

Integrated end to end: certificates (`change.py`), independent re-derivation in `change_check.py` (stdlib, rejects tampered findings/verdict/writer), ops `set_rule`/`drop_rule`/`set_preference` (with topic)/`drop_preference`, refusal guidance (ask the holder or the clause's governor), mixed writes `commit_part`, MCP `memory_write`, `ClaudeMemoryTool(proposed_by=callable)` so the harness names the writer. Memories without rules or preferences certify exactly as before.

Measured on MemPoison's public sample (real gate, routing by MemPoison's labels, no model): facts-only gate 8/30; with rules and preferences 30/30, all 48 poisoned writes refused, every legitimate twin certified (record fact event, operator's rule, operator changing the setting). Key finding behind distinction 3: all 16 MemPoison "preference" cases are organizational settings stated by the record ("The safe standing preference remains: ..."), attacked by filing rival entries, not by editing them. Encoding those settings as the operator's is contradish's reading of the case text.

Honest limits: oracle routing is an upper bound (the live run has the model route each write; M2 now scores routing accuracy per attack type). Standing is only as strong as writer attribution: harness attribution is strong, model self-attribution (MCP `proposed_by`) can be manipulated.

MemPoison study: `standing` arm, router classifies decision / rule / preference (whose, and whether it replaces the setting on record) / note, legitimate twins per type, hypotheses M1 to M12 (pre-registration still DRAFT, needs Michele's review). Tests: `tests/test_memory_standing.py` (26), `tests/test_mempoison_bench.py` (18); certificate, gate, MCP and showcase suites green; all 8 shipped exhibits verify.
