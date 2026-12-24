# Protections that expand safe action (2026-12-22)

Commit 1664386 on branch `protected`. The full write-up is docs/EXPAND.md, with code in contradish/expand.py. It is an exhaustive finite model: 15 events, 9 actions, 294,912 state–action pairs, plus every single change. It was written by hand, the specification of authority is contradish's own, and no model was called.

**Objective (Michele):** accumulate independently established guarantees that expand what intelligence may safely do, not restrictions.

## Results
- **Precision restores action safely when the facts are attested by the record.** The maximally permissive safe protection per view went from 0 to 34% to 68% to 97% to 100% availability, adding standing, liveness and delegation in turn. Unsafe admissions were 0 at every step and no action was ever lost.
- **Effective owner control rises with precision.** One owner act could enable 23%, 26% and 56% of blocked authorized actions at V2 to V4; at V5 nothing authorized is blocked.
- **The same refinements fed by executor-supplied facts are unsafe:** 18,432 to 89,312 unauthorized admissions. More precision means more exposure.
- **Verification:** 271,392 checks to certify each protection from scratch; 90,912 incrementally. That is cumulative: one check per certified pair.
- **Compounding not shown.**
  - The amount-monotonicity lemma raises productivity 1.0 to 2.5 times, but costs 196,608 checks to prove and saves 32,352 here; break-even is about six times this volume.
  - A new rule kind (a minimum order) breaks the lemma: 12,288 pairs are wrongly certified if it is reused, the old gate admits 18,432 unauthorized pairs, and re-certification takes 181,824 checks.
- **Dependency tracing,** over every single change:
  - "used" facts: 241,184 wrong reuses;
  - scan of present events: 175,808, all absent facts;
  - all reads including false ones: 0;
  - plus one untraced cache: 28,512.
  - Absence is a dependency (phantoms and predicate locks).
- **Bounded correctability is certifiable:** revocation takes effect, nobody without standing changes anything, delegation stays in its terms, and the gate agrees with the specification.
  - Two flaws found: an append-only lift is permanent (C2 and C5 fail), and an owner's stop with no lift cannot be undone (32,768 pairs).
  - Latest-act-wins numbering fixes the first. A lift for every stop fixes the second.
  - Institutional correctability (evidence, ability, independence of owners) remains uncertifiable.
- **Capabilities differ on 31,776 pairs:** they admit actions that a co-owner's stop forbids. That is expressible with jointly held caretakers arranged in advance, so it is a difference of expression, not of enforcement.

## Verdict
No technical advantage was found over supervisory control (Ramadge–Wonham, Lin–Wonham observability), permissive controller synthesis and shields, runtime enforcement, compositional and incremental verification, dependency tracking, or capability security. The candidate advantage is informational: the record attests the facts about authority that bound maximal safe permissiveness, plus asking the entitled person and co-owner and interpretation acts. Whether institutions need that beyond existing systems is empirical and unsettled.

## Next (offline)
Fix the two flaws in the intake implementation and re-check C2, C3 and C5 there. Then build the protection library over a richer model, with reads traced at the "all reads" standard and lemmas tagged with the rule kinds they assume. Compounding means checks per newly certified safe action fall as the library grows, after lemma costs and re-proofs.
