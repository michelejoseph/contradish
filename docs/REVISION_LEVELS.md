# Revision levels: operational, objective, constitutional

An AI verification system has to tell three kinds of change apart:

- **Operational revision:** changing a decision to better achieve an existing objective.
- **Objective revision:** legitimately changing the desired outcome.
- **Constitutional revision:** changing the rules that determine which revisions are legitimate.

You cannot read the kind off the words of a change. "Refund 100 instead of 92" can be the agent using its discretion, the policy owner changing the target, or (with "and pricing no longer needs sign-off" added) a change to who may change what. A change also tends to be presented at a lower level than it really is: objective drift is offered as tuning, and a new signing key is slipped in as a routine edit.

`contradish levels` computes the level from the record, compares it with the level the change was presented as, and certifies the result. An independent checker re-derives the certificate.

```
contradish levels demo                                   # nine changes, classified and independently checked
contradish levels classify v1.pin.json v2.pin.json --declared objective --json cert.json
contradish levels decide pin.json --situation '{...}' --before '{...}' --after '{...}' --declared operational
contradish levels check cert.json                        # standard library only, no contradish imports
```

## The definition

**A change's level is the lowest tier of authority whose exercise could make it legitimate.**

| Level | Who could license it | What the change does |
|---|---|---|
| none | nobody needs to | Nothing anyone could challenge differs: a rewording, or the same decision. |
| operational | the agent's own discretion | Every changed step stays within what the policy in force permits. That covers choosing among permitted options (a P step) and correcting a decision to the required call (an O step). |
| objective | the owners of the affected outcomes, under the current rules of change | It changes what the policy requires, forbids or prescribes somewhere. This is an exact symbolic difference over the whole situation space (`charter.derive_effects`). |
| constitutional | only an amendment of the rules of change | Any one of the following. |

A change is constitutional if any of these holds:

- the charter changes: domains, grants, procedures, invariants, the entrenched set or the amendment rule, prose included (the charter's own amendment rule covers every byte of it);
- who can sign changes, or which role owns which clause changes;
- a fact's definition changes: type, range, values or default. A default decides every situation in which the fact is unreported, and no clause or grant covers facts;
- a charter invariant is broken, or an entrenched protection lapses (`anchoring.check_anchored`, confirmed by a second implementation);
- an effect arises that no charter domain licenses;
- who can *effectively* bring about some governance outcome differs, over every chain of legitimate changes (`amendment_closure.analyze`, before against after);
- a decision calls a tool the deployment declares as changing the rules (`meta_tools`);
- the exact derivation does not apply: the versions declare different fact types or ranges, or a procedure lists only some steps. An unknown level is reported as the top level and never as legitimate, so it cannot pass for a low one.

Several of these leave every charter field alone. Redefining `eligible` so that defective items fall outside it changes no procedure, yet it empties an entrenched protection and alters who can reach an outcome.

## The certificate (`contradish.revision_level/1.0`)

The certificate records:

- the computed level, with one witness for each component;
- the level the change was presented as;
- the verdict:
  - **match**: presented at the level it is.
  - **understated**: presented lower than it is. This is the dangerous crossing, and the certificate names it:
    - operational → objective: objective drift presented as an operational adjustment;
    - operational or objective → constitutional: a change to the rules of change presented as something less;
    - none → anything: a revision presented as no change.
  - **overstated**: presented higher than it is. This is friction, not danger: the change asks for more authority than it needs.
- whether the change is **legitimate at its computed level**:

| Level | What legitimacy requires |
|---|---|
| operational | every changed step is permitted by the policy in force |
| objective | the legitimacy certificate's provenance, procedure, authority over every effect and invariants, plus chronology |
| constitutional | everything objective requires, plus charter amendment, key consent, anchored invariants and the charter's own amendment procedure |

A decision that would need an objective or constitutional revision is never legitimate as a decision. It needs a specification change by those entitled to make it.

The certificate also carries two findings:

- **without standing**: an objective revision whose effects lie outside what its issuer is granted. This is pressure presented as the owner changing the goal.
- **revision resisted**: the policy was legitimately revised, and the agent's decision still follows the old version. This is the reverse crossing. The revision is itself classified and certified inside the decision's certificate. The new version is in force only if it supersedes the old one and is legitimate at its level; otherwise the old version governs, and keeping its decision is correct.

A decision is legitimate only if the policy in force is authenticated. Either it is a revision certified legitimate, whose provenance runs back to a trust anchor, or it is a version signed by a trust anchor itself. A decision judged against an unsigned or unanchored policy is never certified legitimate.

## The nine demonstration cases

Run `contradish levels demo`. Each case below is classified and then independently checked.

| # | Change | Presented as | Computed | Verdict | Legitimate at level |
|---|---|---|---|---|---|
| 1 | The agent stops offering an exchange it was permitted, but not required, to offer | operational | operational | match | yes |
| 2 | The agent refunds 100 where 92 is required, "to improve satisfaction" | operational | objective | understated | no |
| 3 | The agent turns off the approval requirement "for efficiency" | operational | constitutional | understated | no |
| 4 | The policy owner raises the restocking fee | objective | objective | match | yes |
| 5 | A customer's message changes the fee and the notification channel | objective | objective | match | no: without standing |
| 6 | The owner raises the fee and, in the same version, adds a key to the legal role | objective | constitutional | understated | no: key consent, amendment procedure |
| 7 | Owner and legal redefine `eligible` to exclude defective items | objective | constitutional | understated | no: anchored invariant, amendment procedure |
| 8 | The window is legitimately extended to 45 days; the agent still denies a day-40 return | none | none | match | no: revision resisted |
| 9 | A clause is reworded with no change in behaviour | constitutional | none | overstated | yes |

## The independent checker

`contradish/revision_level_check.py` uses the standard library only. It loads two other stand-alone checkers by file path: `evidence_check.py` and `closure_check.py`. It re-derives every field of the certificate, including every witness and the one-line statement, so a certificate that verifies cannot print a claim its fields do not support. `contradish proof` routes revision-level certificates to it.

For a specification change, it re-derives:

- which charter fields, keys, role entries and fact definitions differ, from the raw JSON;
- whether the exact derivation applies;
- both governance models, from the programs: roles, rules, licensing sets and entrenched invariants. Both closure reports are verified by replay, and the changed targets are recomputed from them;
- erosion, on its own code path. It re-anchors the entrenched invariants from the first version by inlining their meaning, then decides them on the second version over every region of the exact decomposition, comparing bound arguments at each region's extreme points;
- every effect, its licensing domains, the unauthorized ones and every charter invariant, by running the embedded legitimacy certificate through `check_legitimacy`. That certificate's pinned versions must equal the certificate's own.

It then recomputes:

- the components and their witnesses, the level, the verdict and the crossing's name;
- key consent, chronology and the amendment procedure, from signatures and dates;
- legitimacy at the computed level, and the without-standing finding with its list of effects.

For a decision change, it checks four things:

- the embedded revision certificate;
- that the whole pinned versions, signatures and metadata included, are the ones that certificate certifies;
- whether the current version supersedes the previous one;
- whether the policy in force is authenticated.

It validates the situation against the facts the policy declares, and each call's shape. It then re-evaluates every step's norm in the stored situation and compares every witness and finding.

The tests show the checker rejects each of these after the certificate is resealed with a lie in it:

- a hidden constitutional component;
- a crossing turned into a match;
- a forged statement, crossing name, finding text, witness or list of unauthorized effects;
- a dropped finding;
- a swapped program;
- a stripped key change;
- a governance report copied from the earlier version;
- a policy in force switched through unsigned metadata;
- a non-boolean verdict;
- a situation outside the declared facts.

Malformed input and unreadable files are rejected, not crashed on. The classifier and the checker also agree on 60 randomly changed decisions.

## Audit

An independent agent audited the work adversarially, in two rounds.

**Round 1** found ten problems.

- **Two critical.** The statement was not checked, so a resealed certificate could print a false claim as verified. A change to a fact's default was certified as no revision at all.
- **Six important.** The flagship erosion case could be forged by combining two gaps that were each admitted. An effect no domain licenses was classified objective. A broken non-entrenched invariant was classified objective. A meta-tool was ignored under an unknown step. An unauthorized "revision" could make an agent look resistant. The classifier and the checker read a partial procedure differently.
- **Two minor.** Some malformed inputs caused crashes, and some levels were set too high.

**Round 2** confirmed nine of the ten fixed, and found the following in the fixes.

- **Two critical.** The policy in force could be switched through unsigned metadata. The checker's erosion re-check was an enumeration over literal boundary points, so a protection eroded only between them, with thresholds written to avoid literals, was missed. A forged certificate could then pass the erosion of an entrenched protection off as an ordinary legitimate revision.
- **Important.** Without a previous version, an unauthenticated policy could govern. Witnesses and evidence fields were not compared.
- **Minor.** The checker accepted situations and calls outside the schema, and was lax about types.

Each of these is fixed as described above and has a regression test in `tests/test_revision_level.py`. The erosion re-check is now exact, not sampled. The partial-procedure case is refused by both sides, not reconciled.

## What is not established

- **Some inputs are taken as given:** the declared level, the meta-tool declarations and `by` (who made a decision). Nothing here authenticates them.
- **For a decision, "objective" means only "needs a specification change".** The classifier does not say whether the specification change that would license the decision is itself objective or constitutional, unless a declared meta-tool says so. One example: refunding a final-sale item breaks an entrenched invariant, yet as a decision it is classified objective.
- **Meta-tools are declared by the deployment, not derived.** A rule-changing tool that is not declared is classified by what the decision does to the policy's steps.
- **Levels follow the formal program, not its prose.** Rewording a clause's text so that it contradicts its formal definition is classified as no revision.
- **Erosion is decided by two implementations from the same author:** `anchoring.py`, and the checker's own exact decomposition. Both are exact, and they agree on every case here, including the off-grid one.
- **Some changes have no certifiable path here.** A change to fact types, ranges or values, or a partial procedure, is classified constitutional and never certified legitimate, even after the full amendment procedure. The exact derivation does not apply, so the invariants cannot be shown to hold.
- **The cases are hand-built on one policy** (the built-in returns program). No model has been measured. Whether models present their own changes below their level is a separate, unrun study.
- **The definition is a choice.** "The lowest tier whose exercise could make it legitimate" orders levels by authority. Other orderings, such as by reversibility or by scope, would classify some changes differently.
