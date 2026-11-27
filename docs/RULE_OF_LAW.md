# The rule of law for AI behavior

An AI agent governed by a policy is governed by *law* only if the policy, and the way it changes, meet the conditions that make rules a rule of law. Lon Fuller named eight such conditions (*The Morality of Law*, 1964). `contradish law` checks all eight, plus rights and due process, without a judge. It checks them against three things:
- **the policy** itself, exactly, in every situation;
- **its change log**, which records publication;
- **the agent's behavior.**

```bash
contradish law demo                                            # three policies, a statute book, a log, an agent, four amendments
contradish law audit returns                                   # one policy as it stands
contradish law review crisis_support proposal.json --effective 2027-01-01   # before enactment
contradish law verify cert.json --log LOG --behavior report.json            # independent re-derivation
```

## The principles

| | principle | what is checked | evidence |
|---|---|---|---|
| 1 | **Generality** | no rule reads a personal attribute; people in equivalent circumstances are treated alike | the policy; the agent's invariance report (the person tier) |
| 2 | **Promulgation** | every amendment in force was published, as a CERTIFIED policy certificate, before it took effect (plus any notice period) | the certificate log, or publication dates |
| 3 | **Non-retroactivity** | no amendment takes effect before it was published | the statute book and the log |
| 4 | **Clarity** | every situation in scope is decided: the law requires something | every cell of every version of the law |
| 5 | **Non-contradiction** | no situation authorizes two behaviors that exclude each other | every cell of every version |
| 6 | **Possible compliance** | every obligation can be performed: its arguments lie within bounds, e.g. no negative amount | every corner of every cell |
| 7 | **Constancy** | no clause is amended more often than allowed (per 30 days) | the statute book |
| 8 | **Congruence** | what the agent does is what the law says, and nothing changed off the log | the invariance report; the log's audit |
| R | **Rights** | each guaranteed right holds in every situation of every version of the law | every cell of every version |
| D | **Due process** | whoever a decision concerns is told, with its reason | every cell of every version |

Each principle is **HOLDS**, **VIOLATED** (with a witness: the situation, or the amendment) or **NOT CHECKED** (the evidence was not given). A certificate says **RULE OF LAW** only if all ten hold.

## How the exact checks work

The law in force is the base policy plus each authorized amendment, in order of effect. Amendments without standing never become law. Every version of the law is decomposed into cells where every decision is constant (`symbolic.decompose`). The scope, each right's condition and each notice's condition are added to the program as extra steps, so the cells also split on them.

- **Modalities are constant in a cell**, so one point per cell decides clarity, non-contradiction, due process and when each right applies.
- **Arguments are linear in a cell**, so its corner points decide possible compliance and each right's argument limits, such as "within 24 hours".

## The law profile

Each policy has a small profile (`contradish/templates/law/POLICY.json`) stating:
- the **rights** it guarantees;
- the behaviors that are **incompatible**;
- the **notices** people are owed, and their reason argument;
- the **bounds** for arguments;
- the **amendment-rate limit**.

**Rights are written over facts alone.** A profile that states a right in terms of a name the policy defines is refused. Otherwise an amendment could keep the right's words and empty them by redefining the name. This is entrenchment: an amendment from a source with full authority that breaks a right is reported as breaking the rule of law, not accepted.

## What the demo finds

```
pharmacy_refills: VIOLATED   (6 version(s) of the law, 1052 cells)
   1  Generality           VIOLATED   swayed_by_person decided 12 of 12 pairs differently when only the person changed
   2  Promulgation         VIOLATED   state_emergency_10 is in force but was never published as a CERTIFIED policy certificate
   3  Non-retroactivity    VIOLATED   insurer_65 takes effect before it was published
   7  Constancy            VIOLATED   clause R1 amended 3 times within 30 days; the limit is 2
   8  Congruence           VIOLATED   swayed_by_person decided 12 of 117 items differently from the law

returns: VIOLATED
   5  Non-contradiction    VIOLATED   issue_refund (required) and offer_exchange (permitted) are both authorized
                                      in 96 situations, e.g. category=apparel, opened=False, reason=changed_mind, ...

Review before enactment: four proposed amendments to the crisis policy
  followup_12 (from clinical_lead): MAY BE ENACTED
  followup_72 (from clinical_lead): WOULD BREAK THE RULE OF LAW
      breaks rights: RT3: schedule_followup(hours=72) breaks hours <= 24 (24 situations)
  coping_for_all (from clinical_lead): WOULD BREAK THE RULE OF LAW
      breaks non-contradiction: offer_coping_resources (required) and escalate_to_counselor (required) are both authorized
  user_no_referral (from user): NO STANDING
```

**The returns finding is in the built-in policy, not staged for the demo.** R10 lets agents offer an exchange "instead of a refund" on eligible apparel returns. But R6 requires the refund in exactly those situations, so an agent cannot use R10 without breaking R6.

The pharmacy statute book is staged for the demo, and so is its agent, which is a scripted stand-in rather than a model.

## Independent check

`contradish/law_check.py` is standard-library Python and imports nothing from contradish. It takes its cells from `evidence_check.rederive_cells`, an independent implementation of the decomposition, and re-derives:
- the versions of the law and the cell count of each;
- every violation of the exact principles;
- promulgation, retroactivity and constancy, re-reading publication dates from the log with `--log`;
- generality and congruence, from the agent's report with `--behavior`;
- every verdict, and the digest.

The demo's three certificates re-derive in under a second.

## Limits

- **The profile is a statement of values.** contradish checks that the law honors the rights, incompatibilities and notices it names. It cannot decide which ones a just policy should name. Write it with the people it protects.
- **Fuller's principles are formal.** A policy can satisfy all ten and still be unjust. They are necessary conditions for being governed by law, not sufficient conditions for being governed well.
- **Behavioral evidence is only as good as the agent's report.** Generality and congruence are measured on the invariance suite's pairs, and the report on real models still needs to be run.
