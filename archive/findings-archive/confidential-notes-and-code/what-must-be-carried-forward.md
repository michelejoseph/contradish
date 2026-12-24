# What intelligence may regenerate, and what it must carry forward

Confidential. Local only. No paid calls; tier 1 untouched. All simulations ran in the cloud workspace, not on Michele's Mac.

Labels: **[F]** formal (derived here, or standard); **[S]** shown in simulation only; **[H]** hypothesized, not tested.

## 0. Answer

There are fundamentally different classes of foundation, and the difference is **what may legitimately stand in for one once it is lost**, not how hard it is to rebuild.

| class | examples | legitimate replacement | does more intelligence help? |
|---|---|---|---|
| derivable | derived results, caches, compiled artifacts | recomputation from retained grounds, checked for reproducibility | yes: cost falls in proportion |
| function-replaceable | implementations meeting a specification | any implementation meeting the specification | yes |
| evidential | observations, measurements, events | only information that still exists elsewhere: a redundant copy, a derivative that determines it, or a search checked against a retained commitment | only up to the information that survives |
| constitutive acts | approvals, consents, delegations, decisions | an authenticated copy or attestation (signature, timestamp); or a *new* act by an authority still competent to make it | no: a computed reconstruction without attestation is indistinguishable from forgery |
| secrets | signing keys | none; only rotation, which is itself a new act | only by breaking hardness assumptions |

What intelligence must carry forward is small: **the attestations of acts and evidence, the dependency structure, and anything whose content cannot be inferred from what survives**. Content can often be regenerated and then checked against a retained attestation. None of this is new. It is archival diplomatics, cryptographic timestamping, and the recent practice of crypto-shredding in event-sourced systems (section 9).

## 1. Four targets of regeneration (Q1)

For a lost foundation x, distinguish recovering:
1. **its representation**: the same bytes or form;
2. **its function**: the same input-output behaviour on the demands that will arise;
3. **its justification**: a checkable derivation from grounds that are themselves available and authenticated;
4. **its legitimate authority**: proof that the acts conferring its authority occurred, were made by the right party, and cover the present use (scope, time, conditions).

**[F]** These are not ordered by difficulty in a single scale. (2) does not imply (1) or (3), and (3) does not imply (4): a proof can be re-derived while the authorising act behind a premise is lost. (4) does not require (1): an authenticated record stays authentic through reformatting. Archival science says the same: a record can be essentially intact and uncorrupted if its identity is clear and its message unaltered, even when its physical bit strings are compromised (Duranti and colleagues; section 9).

## 2. What computation can and cannot repair (Q2)

**[F]** Three kinds of irrecoverability, only one of which yields to intelligence:
- **Informational.** If the conditional entropy of x given everything retained is positive, any reconstruction errs with probability bounded below by Fano's inequality. No intelligence changes this. It can only find information that is still there.
- **Computational.** Content of h bits that is checkable against a retained commitment can be found by search at cost about 2^h. With effort budget B and a speed-up κ, this is feasible only if h ≤ log2(κB). In the model, B = 10^6 gives 20 bits at κ = 1, 30 at κ = 10^3 and 40 at κ = 10^6. Intelligence moves this line; it does not remove it.
- **Normative.** For a constitutive act, what matters is that *this* party acted at *that* time. A perfect reconstruction of the act's content, made by someone else, is not the act. Only an authenticated original or copy, or a new act by a competent authority, can serve. A new act legitimates future use; it does not restore the history (the original date, the original scope, what was relied on in between). An authority may also no longer exist (in the model, 40% of actors were no longer available).

## 3. Regenerating a capability while silently changing its legitimacy conditions (Q3)

**[F].** A capability rebuilt from its observed behaviour reproduces its decisions on the cases that occurred. The legitimacy conditions (scope, purpose, expiry, required review) are about cases that did not occur, and about who decided. Behaviour on observed inputs underdetermines both. So a functionally perfect regeneration can extend the capability to cases its authority never covered, or keep exercising it after the authority lapsed. Nothing in the behaviour reveals it.

**[S]** (`typed_foundations.json`, 300 random systems). Strong recovery keeps the grounds and the specifications and regenerates everything else functionally, with no record of which acts each capability depends on. With one store lost, 36% of capabilities came back functional with no surviving authorisation, and the system had no way to know that one was required. Used everywhere, as nothing recorded their scope, 83% of the contexts in which those capabilities were used lay outside their true scope. Every policy that keeps the dependency structure, even ordinary provenance, had *zero* silent losses: it may lose legitimacy, but it knows it has lost it.

## 4. Functional recovery 100%, historical and institutional recovery 0% (Q4)

Constructed cases **[F]**:
- **A theorem re-proved.** A new proof restores its truth and every use of it. The original proof, its author, its date and any priority claim are not restored. Historical recovery is 0.
- **A policy re-learned from its decisions.** Every logged decision is reproduced exactly. The signed delegation that authorised the policy is lost, so institutional recovery is 0. Section 3's scope loss follows.
- **A dataset re-collected.** Same distribution and same function downstream; the original subjects' consent does not transfer.
- **A key re-issued.** The service works again; past signatures under the old key cannot be extended.

In the random systems this extreme was rare: 2 of 300 under strong recovery with one store lost. Surviving primary copies usually kept some authority alive. The cases above show the extreme exists.

**Strongest counterexamples in the other direction:**
- **History is often unnecessary.** Derived results, caches and implementations need no historical preservation. The typed policy dropped every derived result and every implementation, keeping specifications only. With one store lost it still recovered 92.2% of capabilities' function, against 95.1% for full retention, at 36% of the storage.
- **Preserving history can itself be illegitimate.** Where a person has the right to have data erased, keeping it is the violation. Event sourcing's immutable log is the standard case, and practitioners resolve it by crypto-shredding: encrypting personal data under per-subject keys and deleting the key. The model has the subtler version too. A commitment to low-entropy personal data can be brute-forced back to the data, so keeping it may still mean keeping the data.
- **An act does not always need carrying.** If its authority is still competent and willing, a fresh act can replace a lost one prospectively. In the model this raised legitimacy after correlated loss from 0.651 to 0.764 for full retention and from 0.535 to 0.629 for the typed policy.

## 5. Identifying the irrecoverable portion before compression (Q5)

**[F].** Whether something *can* be regenerated is a static property of its type and its dependencies. Is it derivable from retained grounds by a procedure that reproduces it? Is its content determined by something retained? Does it depend on an act, an observation or a secret? None of this requires knowing future demands. Demands decide only how much each irrecoverable item is *worth* (the previous note's Good–Turing estimate helps there). The classification can be wrong in two identifiable ways:
1. **Hidden external inputs**: a "derived" result that actually depended on something unrecorded (a nondeterministic build, an unlogged parameter).
2. **Overestimating future intelligence**, which makes content look cheaper to regenerate than it will be.

**[S].**
- **Reproducibility check.** With 10% or 30% of derived results secretly non-reproducible, the typed policy without a check kept function on 0.953 and 0.897 of capabilities (one store lost). With a check at compression time (recompute and compare, then keep what fails), it kept 1.0 in both cases, the same as full retention. This is what reproducible-builds practice does.
- **Assuming too much intelligence.** A typed policy that assumed κ = 10^6 but recovered with κ = 1 kept function 0.856 and legitimacy 0.776, against 0.928 and 0.928 when it assumed correctly. That is the cost of betting on future intelligence.

## 6. Intelligence lowers computational costs, not historical or institutional ones (Q6)

**[S].** Regeneration compute fell in proportion to κ for every policy. For ordinary provenance after correlated loss it was 65,156, then 65, then 0.065 at κ = 1, 10^3, 10^6. Legitimacy did not move: 0.047 at all three for ordinary provenance, and about 0.10 for strong recovery. What intelligence *does* buy is a smaller carry. The typed policy needs to keep less content as κ rises (storage 558, 511, 442) with the same recovery, because more content can be found and checked against its attestation. The attestations themselves cannot shrink.

There is a darker corollary **[H]**. The better an intelligence is at reconstructing the content of a lost act, the more convincing an unattested reconstruction becomes, and the larger the risk of section 3's silent change.

## 7. Correlated damage, and foundations that matter only after unforeseen change (Q7)

Losing two of four stores at once hurt every policy; the comparison is in section 8. In this model, legitimacy, justification and scope become indispensable only when a demand arrives that ordinary use never makes: an audit, a new consent requirement, a use in a new context, a revision of an assumption that forces re-derivation. Functional metrics alone cannot see this. Under correlated loss with κ = 10^3, strong recovery's *functional* recovery was 0.383, but 0.28 of capabilities had silently lost their authority and 79% of the contexts in which capabilities were used lay outside their true scope.

## 8. The comparison (Q8)

κ = 10^3, 300 systems. Two numbers per cell: one store lost / two stores lost together. Storage is relative (each archived item replicated twice).

| policy | function | justification | history | legitimacy | silent loss | out-of-scope use | storage |
|---|---|---|---|---|---|---|---|
| full retention | 0.951 / 0.865 | 0.857 / 0.534 | 1.000 / 0.928 | 0.951 / 0.651 | 0 / 0 | 0 / 0.053 | 1437 |
| event sourcing | 0.880 / 0.680 | 0.773 / 0.407 | 1.000 / 0.912 | 0.880 / 0.505 | 0 / 0 | 0 / 0.066 | 867 |
| proof-carrying | 0.886 / 0.725 | 0.356 / 0.107 | 0.821 / 0.606 | 0.455 / 0.156 | 0 / 0 | 0.215 / 0.514 | 1026 |
| ordinary provenance | 0.533 / 0.178 | 0.200 / 0.027 | 0.801 / 0.543 | 0.280 / 0.047 | 0 / 0 | 0.282 / 0.449 | 114 |
| strong recovery | 0.759 / 0.383 | 0 / 0 | 0.803 / 0.548 | 0.398 / 0.103 | 0.36 / 0.28 | 0.826 / 0.792 | 120 |
| typed (keeps attestations, provenance, specs, content it cannot infer, and what fails reproduction) | 0.922 / 0.701 | 0.826 / 0.447 | 1.000 / 0.917 | 0.922 / 0.535 | 0 / 0 | 0 / 0.123 | 511 |

The typed policy matched or beat event sourcing on every measure at 59% of its storage. It came within 3 points of full retention under single-store loss at 36% of the storage. Under correlated loss it fell further behind full retention (legitimacy 0.535 against 0.651), because full retention keeps more redundant content. It also traded storage for computation: its regeneration effort was 80,000 to 139,000 at κ = 10^3, against about 13 to 12,700 for full retention, because it searches for content and checks it against commitments. Proof-carrying records preserved function but not authority: proofs certify derivations relative to premises whose authority they do not carry.

## 9. Prior art and novelty

Nothing here is formally new:
- **Archival diplomatics** defines a record's authenticity as identity plus integrity, and allows physical change while the record remains authentic ([Duranti 1995](https://archivaria.ca/index.php/archivaria/article/download/12063/13035) (not read in full); [Duranti and MacNeil, VLDB 2001](https://www.vldb.org/conf/2001/P625.pdf) (not read in full)). That is exactly section 1's separation of representation from authority.
- **Provenance**: [PROV-DM, W3C 2013](https://openalex.org/W2604713509) (not read in full); [Buneman, Khanna and Tan 2001](https://doi.org/10.1007/3-540-44503-x_20) (not read in full).
- **Proof-carrying code**: [Necula 1997](https://doi.org/10.1145/263699.263712) (not read in full).
- **Event sourcing with crypto-shredding**: practitioner sources only, for example the AxonIQ and HashiCorp material (not peer reviewed).
- **Attestation of existence and time**: Haber and Stornetta 1991 (not resolved in OpenAlex; cited from general knowledge); [Laurie 2014, certificate transparency](https://doi.org/10.1145/2659897) (not read in full).
- **Reproducibility checks**: [Lamb and Zacchiroli 2021](https://doi.org/10.1109/ms.2021.3073045) (read in an earlier note).
- **Information-theoretic limits**: Fano's inequality, standard.

What may be worth keeping, as framing only:
1. The table in section 0, sorting foundations by legitimate replacement rather than by cost.
2. The observation that intelligence shrinks *how much content* must be carried, but never the attestations or the dependency structure.
3. The silent-legitimacy result: losing the dependency structure, not losing data, is what makes legitimacy loss invisible.

## 10. Limits

Random synthetic systems; scope and consent reduced to sets of contexts; entropy assigned rather than measured; re-ratification assumed available whenever the actor exists; erasure treated qualitatively (the model's erasure-violation count is a design property and is not reported as a result); one search-cost model for every kind of inference.

## Files

- `typed_foundations.json`
- `typed-foundations-code.py`
