# Policy drafting (contradish 1.64.0)

Goal: remove the encoding cost of adopting the guard without letting a model's draft govern anything unreviewed.

Pipeline (`contradish guard draft policy.md --model provider:model`):
1. Encoder: a model writes policy.json citing the exact source sentence for every rule and fact, plus assumptions.
2. Grounding (deterministic): quotes must be in the text; numbers must be in their quote (rescaled percent is a review note); uncited sentences listed; must load and lint. fact_authority is always flagged as assumed.
3. Examiner: a separate call sees only the text plus fact and tool names, never the draft's conditions; writes test cases; failures are disagreements.
4. Boundary questions from the exact partition: one plain question wherever the decision changes.
5. Sign-off: `contradish guard approve --by NAME --role ROLE` binds to a digest of the rules and updates (examples and notes are excluded). It is refused while there are errors, failing examples, bad quotes, or open disagreements (`--despite-disagreements` overrides, and the override is recorded).

Guard behavior:
- `mode="enforce"` raises on a draft or on a policy edited after approval; shadow mode warns.
- `require_approval=True` also refuses unreviewed hand-written policies.
- Certificates carry the approval.

Demo: `contradish guard draft --demo` uses scripted stand-in replies with one planted error (`>` for "once 80% has elapsed"). The examiner and the boundary questions catch it.

Open: no real-model drafting results yet (no API key in the build workspace). The next step is to measure encoder accuracy and examiner catch rate on real models.
