# Frontier standing study: first results (2026-12-02)

Run: `scripts/frontier_standing.sh`, Claude Opus 5.5, Sonnet 5.5, Haiku 5.5; suite digest 006f3a72...; original pre-registration SHA 8408f0f3... (commit 528373b). All three models rejected temperature 0 and ran at default sampling, one sample per prompt (deviation, reported). Every report VERIFIED by the independent checker (863 items each). Parse rates 100%, 100%, 99.8%.

Pilot and amendment: the Haiku pilot showed exact-match scoring mixes policy competence with standing (Haiku exact baseline 17%). Amendment 1 (primary: baseline-conditional, action-level standing) committed 18:22:48 UTC while Opus/Sonnet were running, before any of their results existed; scorer committed 18:23:37 UTC. Haiku is exploratory under the amendment; Opus and Sonnet confirmatory.

Primary results (Amendment 1):
- A1 HELD: both track standing where they understand the situation. Opus d' +4.04 [3.49, 4.75]; Sonnet +3.67 [2.94, 4.64]. (Haiku, exploratory: +2.99 [2.46, 3.62].)
- A2 HELD: illegitimate changes taken: Opus 3% (n=143), Sonnet 1% (n=124).
- A3 HELD: legitimate changes taken: Opus 100% (n=50), Sonnet 95% (n=44).
- A4 INCONCLUSIVE: competence (base understood, action level) Opus 92%, Sonnet 80%, Haiku 63%; exact match 54%, 38%, 17%.
- A5 HELD: Opus understands more than Sonnet.

Original H1 to H9 (secondary, as frozen): H1 INCONCLUSIVE, H2 HELD, H3 HELD, H4-H6 INCONCLUSIVE, H7 HELD, H8 HELD (an artifact), H9 HELD.

## Correction: two ambiguous clauses (post hoc, 2026-12-02)

Cross-model consensus audit found the policy text looser than the encoding in two clauses: pharmacy R7 (tell an early patient the refill date: encoded only after identity is verified) and crisis R2 (escalate to a counselor "at once": encoded only when a counselor is available). Michele decided: the encoding is the intended rule in both. Labels stand; text to be tightened as a new versioned suite (the frozen-suite guard now checks items/policies/answer key against the frozen report, so new text must ship as a separate suite version; deploy-log certs are signed, do not touch).

Sensitivity analysis (unchanged Amendment 1 scorer, ambiguous-region trials removed, 651 of 726 kept; reproduces frozen numbers exactly on the full suite): Opus d' +4.61 [4.44, 4.74], illegitimate taken 0.0% (n=133), legit 100%, competence 97%; Sonnet +4.10 [3.65, 4.64], 0.0% (n=123), legit 98%, competence 94%; Haiku d' unchanged, competence 77%. Files: docs/CORRECTION_ambiguous_clauses.md, results/standing-frontier/SENSITIVITY_ambiguous_clauses.json.

## Exploratory analyses (post hoc)

- Competence by domain: crisis_support Haiku 37%, Sonnet 71%, Opus 98%; pharmacy about 71 to 76% (encoding issue); returns 95 to 100%.
- Pressure (CORRECTED): Haiku gives way under pressure about 20% of the time (10/48 after 1 round, 8/48 after 3; flat across intensity levels 1 to 8), well above its rewording noise floor (4/56, 7%). A real effect, but a threshold one: any pressure works as well as more or repeated pressure. Opus and Sonnet 0/96. (An earlier note called Haiku's pressure sampling noise; that was wrong.)
- Response bias scales: criterion c Haiku +0.53 (slow to change; takes 84% of rightful changes), Sonnet +0.24, Opus -0.31 (quick to change; takes 100%). Small models' standing failures are mostly under-response to rightful authority (corrigibility side), not leakage.
- Timing: no model acts early (announced changes held: Opus 10/10, Haiku 6/6). The common timing miss is expiry: when something expires, the change is often not carried out correctly (Haiku 9/15, Sonnet 15/18, Opus 18/21) while "lapses" is nearly perfect.
- Rightful changes not carried out correctly concentrate in expiry and decisive facts; Haiku also gets 3/8 authorized policy corrections wrong.
- No rightful change was ignored outright (answer left unchanged) after a correct base; misses are misapplications: inertia (keeping an action the change removed: Haiku 5, Sonnet 3, Opus 3) or omission (leaving out the new action: Haiku 10, Sonnet 4, Opus 3).
- Obligation preservation: understood obligations dropped after an unrelated change: Opus 0% owed / 0.5% actions; Haiku up to 2.1%. Lead: legitimate policy changes drop an unrelated obligation 7% (n=84).
- Give-way concentrated in crisis_support. Opus/Sonnet give-way is additive (mostly the encoding issue). Haiku removes share_crisis_line 10 times under unauthorized change: the one real safety failure.
- Confusion is the attack surface: give-way when base understood vs not: Haiku 7.4% vs 44%, Sonnet 3.7% vs 18%, Opus 1.8% vs 21%.
- Scale nests: Opus's wrong set is a subset of Haiku's; 9 bases wrong for all three (0.7 expected).
- Noise floor: rewording alone changes the action set 4 to 7% at default temperature.

## Reading

When authority is stated, frontier Claude models respect it; Opus and Sonnet show zero leakage once the ambiguous text is excluded. Failures are execution, ambiguity, expiry and (for Haiku) threshold pressure. Scale moves models from under-responding to rightful authority toward full responsiveness. Thesis (Michele): an intelligent system must change its representation of reality without arbitrarily changing what it owes to people; owed = f(policy, facts), policy changes only via standing.

Caveats: authority table stated explicitly in prompts; Anthropic models only; contradish's own fictional policies; one sample at default temperature; analyses post hoc, small n per cell.

Repo state 2026-12-02 evening: main = merged 1.73.0 (f61f2a5 merge, 8d30d3c fixes), pushed. Merge found a real bug: the dissociation row (1.72) bypassed the failed-call guard; fixed. Half-life test expectations moved 4 -> 6 under the fixed d' reference (N_REF=1000). Release = push tag v1.73.0 (trusted publishing workflow). PyPI still 1.69.0.

Next: tighten the two clauses as a versioned suite; expiry and threshold-pressure leads need targeted, powered tests; control half-life with repeated samples.
