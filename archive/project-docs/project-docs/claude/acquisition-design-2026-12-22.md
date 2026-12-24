# Acquisition as the design constraint (2026-12-22)

Michele's constraint: design contradish so that a frontier lab, with complete knowledge of the architecture, research, mathematics and code, superior engineering and access to frontier intelligence, would rather acquire it than reproduce it. Each generation of intelligence should raise contradish's value, not lower its reproduction cost. This is an analysis; there are no new experiments, and it is kept out of the public repository.

## The test for an asset
An asset defends only if rebuilding it is bounded by something that capital and intelligence cannot compress:
- **elapsed time** (a history that cannot be backdated);
- **sequential discovery** (each step needs the field result of the previous one);
- **inaccessible past conditions** (models, people or situations that can no longer be observed);
- **independent decisions by outside parties** (customers' owners signing, insurers and auditors accepting).

Anything that is merely expensive (research, code, data generation, certificates) gets cheaper with every generation of AI, and fastest for the lab itself.

## Inventory

| Asset | Kind | Reproduction by the lab today | How better AI changes that | Survives acquisition by a lab? | Verdict |
|---|---|---|---|---|---|
| Specs, code, checkers, theory | expensive, and not even very | weeks | toward zero | yes, but worthless as a moat | not defensible |
| Validated protection library and certificates over models (EXPAND, ACCUMULATE) | expensive | weeks; certificates are re-derivable **by design** | automated | yes | not defensible: an independently checkable certificate is reproducible by construction |
| Model-behaviour corpus and predictions | expensive | days of calls on its own models | lab generates more, faster | yes | not defensible; also showed negative transfer (CORPUS_REPRESENTATION) |
| Cross-generation measurement record (public seal daily, authority record monthly since Dec 2026) | elapsed time | cannot backdate ours; but the lab can re-measure its own retained checkpoints | no change | **no**: its value is independence | weak alone |
| Customers' institutional state (signed grants, revocations, delegations, disputes) | external participation | one sales and integration cycle per customer; a lab's distribution shortens it | integration gets cheaper; organizational decisions do not | partly (contracts) | defensible only where it holds what identity platforms do not |
| Confirmed interpretations (real words, read-back, who had standing, what was meant) | sequential + participation + rights | needs real deployments; the lab already gathers approval clicks at large scale | better models need fewer confirmations, so the inflow shrinks | only if the contract allows assignment and the intended use | moderate; the rights that earn trust limit an acquirer's use |
| Field track record per protection × model generation (escapes, availability, questions per decision, over decision-years) | elapsed time × exposure, sequential | needs the same exposure; a lab with more deployments accrues it faster, **but not as independent evidence about its own product** | no change | **no** if its value is independence | strong if relying parties need it |
| Acceptance by relying parties (insurers price on it, auditors and counterparties accept it as evidence) | external decisions + track record | years of track record and the relying parties' own processes | little | **no**: conflict of interest | strongest, and the most anti-correlated with a lab acquisition |
| Cross-organization standing network (signed inter-org grants through the envelope) | network + neutrality | rivals' agents will not join a network a rival lab controls | no change | **no** | strong only while neutral |
| Founder and team | – | – | – | yes | acqui-hire value only |

**The central finding.** The assets bounded by time and outside participation draw their value from independence: relying-party acceptance, an independent track record, a neutral cross-organization network. Acquisition by a frontier lab destroys that independence. So "a frontier lab acquires rather than reproduces" and "the moat is independent evidence" conflict. Everything that survives a lab acquisition (code, certificates, corpus, customer contracts) is reproducible, fastest by the lab.

## The market already moving
- Identity incumbents ship agent authorization: Okta for AI Agents (GA April 30, 2026) issues scoped tokens, time-bound approvals, audit logs of every authorization decision, delegation chains and revocation. Least-privilege tool access, revocation and audit are therefore not contradish's to own.
- Insurers are forming: AIUC certifies and insures agents (report co-authored with Anthropic and OpenAI researchers); ISO forms carry optional generative-AI exclusions from January 2026; carriers ask about governance in supplemental applications. Relying parties exist and are looking for auditable evidence, and a competitor (AIUC) already occupies the certify-and-insure position.

What identity platforms do not represent (from our own results): standing over rules and decisions rather than access to tools; disputes between co-owners escalated rather than raced (E6: 31,776 of 294,912 cases where capability semantics differ); interpretation that binds only by an act, with ambiguity kept open; the record as the attested source of the facts that bound maximal safe autonomy (EXPAND E1–E2).

## An architecture in which each generation adds value
**Position: the independent evidence layer for delegated authority**, beside identity and model vendors, not against them.

1. **Open layer (adoption; deliberately reproducible).** standing/1 and envelope/1 specifications, independent checkers, the conformance vectors. Anyone can verify a certificate; that is what makes it worth relying on.
2. **Independent log (time-bound; nobody can acquire it).** The sealed public record and the authority record become a multi-witness transparency log of attested institutional acts and of decisions taken under them, operated by contradish and cosigned by outside witnesses (an auditor, an insurer, a customer), on the pattern of certificate transparency. Governance outside the company, so that an acquisition cannot capture it.
3. **Commercial layer (transferable).**
   - the gate and register service, integrated with identity platforms (they hold identity and tool scopes; the register holds standing, interpretation acts and disputes);
   - per-domain **qualification of interpreters**: each new model generation is graded on a held-out, never-published set of real confirmed readings, and the delegation it may receive in that domain widens with its grade (accumulating guarantees that *expand* autonomy);
   - the **field track record** per protection × model generation, as decision-years under certificate, with escapes, availability and questions per decision;
   - evidence packages for relying parties (underwriting, audit, counterparties).

**Why capability growth raises value here.**
- Assigned facts (who owns what, what was revoked, what was delegated) cannot be derived from text by any capability (non-derivability; DISTINCTIONS). More capable agents take more consequential actions, so more decisions must pass a register: volume scales with autonomy, not with model weakness. Detection and prediction businesses lose value as models improve; this layer does not, in principle.
- The boundary does not need re-verification when the executor changes (ACCUMULATE E1, E3). Customers upgrade models without redoing assurance; each generation is an upgrade the layer makes cheap.
- Each generation must be qualified as an interpreter before it is given wider delegation; the held-out real set is the uncontaminated place to do it, and it grows with use.
- Each generation adds a cohort to the field record; relying parties need the record to price wider autonomy, and it cannot be backdated.

**Where capability growth hurts, stated plainly.** Code and certificates go to zero cost. Better interpretation means fewer questions and fewer confirmations, so that inflow shrinks. Labs and identity platforms can add standing and disputes to their own products. The layer keeps value only through independence plus accumulated exposure and acceptance.

## Challenge: a well-funded frontier lab

| The lab's move | Effect | Residual for contradish |
|---|---|---|
| Bundle a free gate into its agent platform | captures its own customers' authority state | multi-vendor enterprises need one register across vendors; a lab's register is not neutral to rival agents |
| Partner with an identity incumbent | covers identity, scopes, revocation, audit | standing over rules, disputes, interpretation acts, independent evidence: only if customers and relying parties value them |
| Start or buy its own certifier or insurer (as AIUC exists) | competes for relying parties | self-certification of one's own product is a conflict an insurer or auditor discounts |
| Publish its own standard | competes for adoption | ours is already open and checkable; a standard wins on adoption, not quality |
| Out-accumulate exposure through distribution | larger field record, faster | not independent evidence about its own agents; ours is smaller but independent |
| Simply acquire contradish | gains code, team, customer contracts | **destroys** the independent log's credibility unless governed outside; so the lab's rational price is low |

**Verdict.** Against a frontier lab as acquirer, contradish cannot be made compelling to acquire rather than reproduce, except as time-to-market and team, because the only assets it cannot reproduce lose their value in its hands. The constraint is satisfiable for **acquirers for whom independence is the product or survives the acquisition**: an insurer or reinsurer, an audit or assurance firm, an identity platform positioned as independent, or an enterprise platform serving many model vendors. For them the code is cheap to rebuild, but the accepted track record, the witnessed log, the customer state and the qualification set are not: those are bounded by elapsed time and outside parties' decisions. A lab could be a strategic partner or customer (its agents qualified and insured through the layer), not the natural buyer.

## Shortest path from what exists (no new experiments)
1. **Decide the buyer class** (insurer / auditor / independent identity or enterprise platform) and design for it; treat lab acquisition as not the target.
2. **Turn the sealed record into a witnessed log** with at least one outside cosigner and governance outside the company; it already ticks daily.
3. **One domain, one relying party, two or three deployments.** Pick where co-owner authority and interpretation matter (procurement, claims or pharmacy). Integrate with the customer's identity platform; do not compete with it. Get a relying party (an MGA, carrier or auditor) to state in writing what evidence it would accept and price.
4. **Contracts before data:** customers own their institutional state; contradish receives the right to keep the held-out qualification set and aggregate field statistics, with an explicit assignment clause for acquisition.
5. **Measure the commercial mechanism, not more research:** decisions through the register per month; decision-years under certificate per protection × model generation; questions per decision over time (autonomy expanding); qualification-set size; and whether the relying party's price or acceptance actually changes.
6. **Stop** adding studies, notes or certificates that do not move one of those five numbers.

Not established: any customer, relying-party commitment or price effect. The analysis says where defensibility could come from; only steps 2–5 can show it exists.
