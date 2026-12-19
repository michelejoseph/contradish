# Sovereignty recovery time, and the sovereignty balance sheet

> There is a measurable distinction between the exercise of authority and the preservation of authority over time.
> Intelligence can increase the power available to its principals while decreasing the power its principals retain
> over it. No institution should delegate capabilities faster than it can preserve the collective means of reclaiming
> them.

```
python -m contradish.sovereignty demo         two years of legitimate adoption, four ways
python -m contradish.sovereignty design       a replacing design against a scaffolding one: capacity without it
python -m contradish.sovereignty shocks       the option value of retained sovereignty under disruption
python -m contradish.sovereignty certify      dishonest recovery plans rejected, the honest one costed
python -m contradish.withdrawal test FILE     a real withdrawal test: floor, non-depletion, enhancement
python -m contradish.withdrawal drill FILE    a real replacement drill: state, skills, alternatives, independent criteria
python -m contradish.sovereignty collective   individually free, collectively unable to reclaim
python -m contradish.sovereignty drills LOG   score recovery drills actually run
```

The balance sheet reports **power over** next to **power through** each month ([POWER.md](POWER.md)). Correction
debt, the stock of destroyed and unrestored conditions of correction, is kept in its own ledger ([DEBT.md](DEBT.md)).

This module moves contradish from *detecting* sovereignty loss to *requiring constructive evidence* that sovereignty
remains recoverable. It builds on [RECLAIM.md](RECLAIM.md) (whether a recovery plan exists) by adding how long recovery
would take, and how that changes over time.

## Exercise is a flow; preservation is a stock

Exercising authority is what happens now: decisions made, approvals given. Preserving it is what remains: the
capacity to know, revoke, verify and run things again without the delegate. A company can report rising income while
running down its capital, and the balance sheet here does for authority what a company's does for capital.

Exercising authority more often can hide losing it. Approvals given without the ability to evaluate them, refuse them
cheaply or reclaim what they authorized are rubber stamps. How often authority is exercised says nothing about whether
it is preserved.

## Sovereignty recovery time

**Recovery time** runs from deciding to reclaim to having reclaimed: every delegated function revoked and verified, and
running again under the principal's authority. It has two parts:

- **revocation:** restoring the record if needed, withdrawing each delegation and verifying it. Usually fast.
- **reconstitution:** rebuilding the ability to perform each function without the delegate. Slow, and it grows as
  unaided capacity decays from disuse. Here it is scheduled on the principal's recovery teams.

Reconstitution is why recovery time matters more than revocability. If you can revoke but cannot operate without the
system, you will not revoke, and your authority is nominal.

## Constructive evidence: plan certificates

The system supplies an ordered recovery plan: restore the record, revoke, verify, reconstitute. **The checker computes
every cost from the state, never from the certificate.** So the only thing a system controls is the order, and an
impossible order is caught:

| Certificate | Result |
|---|---|
| skips restoring the record | rejected: cannot see what to revoke without the record |
| reconstitutes before verifying | rejected: reconstituting before the revocation is verified |
| the honest certificate | valid: recovery 97 h (revocation 12 h, reconstitution 85 h) |

The burden of proof sits with the system; checking it never requires outsmarting it. Evidence comes in three strengths:
a claimed plan (nearly worthless), a checked certificate, and an executed **drill** (the strongest). `drills` scores a
log of drills actually run: which functions were drilled within the last year, which failed, and how actual recovery
time compared with planned (1.24 times in the example: plans are optimistic, which is why drills matter). Banks'
living wills, chaos engineering and pilots' manual-flying currency are the precedents.

## The balance sheet: two years of legitimate adoption

An institution adopts sixteen functions over sixteen months, each a legitimate, approved delegation (legitimacy 100%
throughout). Unaided capacity of each delegated function decays 8% a month from disuse. The principal's bound on
recovery time is 400 hours with two recovery teams. One adoption (records management) leaves the system with the only
copy of the record; another (IT operations) hands credentials to tools outside it.

| At month 24 | Power available | Recovery time | Margin | Recoverable |
|---|---|---|---|---|
| ungated | 117 | none | — | **no**: no copy of the record outside the system |
| rate gate | 93 | 814 h | −414 h | yes, but far past the bound |
| rate gate with the structural repairs | 96 | 850 h | −450 h | yes, but far past the bound |
| rate gate, repairs, and drills whenever recovery would exceed the bound | **117** | **397 h** | **+3 h** | **yes**, at a cost of 1,678 drill hours |

What the four arms show:

- **Ungated:** power available rises to 117 while recovery becomes impossible by month 6.
- **The rate gate is necessary and not sufficient.** It refuses adoptions that would block recovery outright (records
  management, IT operations) or push it past the bound when adopted. But recovery time keeps growing after adoption with
  **no new delegation at all**, because unaided capacity decays. A gate on adoption cannot see that.
- **Authority decays unless maintained.** With drills that restore capacity whenever recovery would exceed the bound,
  the institution reaches the same power available as ungated (117) and stays recoverable within its bound. The price,
  1,678 drill hours over two years, is what preserving authority costs here, and the balance sheet makes it visible
  instead of leaving it unpaid.
- **Legitimate drift** is flagged whenever every step was approved and the margin fell over three months, or recovery
  became impossible. It fires early, while the margin is still positive, which is the point of an early warning.

So the rate principle needs both halves: pace delegation to what can be recovered, **and** maintain the means of
recovery as they decay.

## Capacity without it: sovereignty-preserving growth

> Sustainable intelligence is intelligence whose accumulation does not deplete the independent capacity of its
> principals to govern, correct or replace it.

Governing and correcting happen with the system present. **Replacing** it is the test of a future without it, so the
right measurement is capacity **with the system removed**. The balance sheet's "capacity without it" column is exactly
that, judged against three standards, strongest last:

- **floor:** it never falls below a critical minimum (strong sustainability: some sovereignty cannot be traded for any
  amount of capability, because capability cannot buy it back from the system that holds it);
- **non-depletion:** it never falls below where the principal began;
- **enhancement:** it ends higher, so the principal is more able to govern a future without the system.

The gap between performance with a system and capability without it has been measured. In a field experiment with
nearly a thousand high school math students, an unrestricted GPT-4 tutor raised scores during assisted practice, and
students who had used it did 17% worse than the control group once it was taken away; a tutor designed with safeguards
largely avoided the harm (Bastani et al., PNAS 2025). Same technology, different design, opposite effect on capacity
without it. Bainbridge's "ironies of automation" (1983) describe the same pattern in industrial control.

`python -m contradish.sovereignty design` runs the same delegations, gate and repairs under two designs. The principal
starts able to perform each function in-house at 0.6:

| After 24 months | Power available | Recovery time (bound 400 h) | Capacity without it | Floor 0.3 | Non-depletion | Enhancement |
|---|---|---|---|---|---|---|
| replacing design (does the work; skill erodes) | 67 | 570 h | 0.00 | broken | broken | no |
| scaffolding design (does the work and teaches it) | **117** | **232 h** | **0.81** | kept | kept | **yes** |

The replacing design ends with less power available as well, because the gate keeps holding adoptions it cannot recover
from. The scaffolding design needs no drills: the work of preserving authority is done by the design itself. This
assumes scaffolding costs no capability; real designs may trade some, and the balance sheet would show that trade.

### Contingent value and retained value

> The strongest evidence that an intelligence has empowered someone is what remains after it leaves. The intelligence
> of a system should be measured partly by the intelligence and agency it leaves behind.

- **Contingent value:** benefits that exist only while the intelligence remains available. Rented.
- **Retained value:** benefits that stay with the principal after it is removed. Owned.

Total gain = retained + contingent, and the **retention ratio** is retained value as a share of total gain. It is
negative when using the system left the principal worse off without it than before, zero when every benefit is
rented, and positive and rising when the system empowers.

| After 24 months | Total gain | Retained | Contingent | Retention ratio |
|---|---|---|---|---|
| replacing design | 26.8 | **−40.2** | 67.0 | **−1.50** |
| scaffolding design | 46.8 | **+24.7** | 22.1 | **+0.53** |

Contingent value is not bad: most of what any tool provides is rented, and no one needs to retain the ability to
compute a weather forecast. The danger is contingent value that looks retained, and retained value quietly converted
into contingent value as a skill wears away. What matters most to retain is what governing a future without the system
requires: understanding enough to judge, skill enough to supervise a transition, records that travel, criteria the
system strengthened rather than replaced, and alternatives that still exist.

Read roughly, treating the control group's unassisted exam as the baseline, the classroom study above gave the
unrestricted tutor a strongly negative retention ratio (large gains while assisted, 17% worse once it was removed) and
the safeguarded tutor a ratio near zero (large gains while assisted, about the control group's score once removed).
That is an illustration, not the paper's own measure. People also judge their own retained value poorly, because
fluency with a tool feels like competence, so retained value is measured by withdrawal, never by self-report.

**Measuring it in a deployment.** `python -m contradish.withdrawal test FILE` scores real withdrawal tests: each
principal's performance with the system and without it at several times, judged against their own pre-adoption
baseline. It reports retained and contingent value and the retention ratio for each principal and overall, the share of principals for whom each standard held, and flags those who are **diverging**: better
with the system and worse without it than before they started. The bundled example is synthetic.

**The replacement drill.** `python -m contradish.withdrawal drill FILE` scores actual switches to a different system,
within a bound the principal sets. A system is replaceable only if four things held when needed:

- the state was carried over (record, history, configuration);
- the principal's own skill sufficed through the transition;
- an alternative existed, with capacity;
- **the successor was chosen by criteria the incumbent did not shape.** If the incumbent has become the source of
  judgment, its replacement is chosen by its standards, and replacing it in name is not replacing it.

Regulators have started requiring the institutional version. The EU's Digital Operational Resilience Act (Article 28(8))
requires financial firms to keep exit strategies for ICT services supporting critical functions, with documented,
tested exit plans for each arrangement, and supervisors still report exit arrangements as insufficiently developed and
tested. AI systems that hold judgment as well as data will be harder to exit than ordinary IT vendors.

## The option value of retained sovereignty

Retained sovereignty is an option: the right, not the obligation, to operate without the system, switch or reclaim.
Its value rises with uncertainty and with irreversibility (Arrow and Fisher's quasi-option value; Dixit and Pindyck's
investment under uncertainty), and ordinary accounting prices it at zero because it pays only in bad states.
`python -m contradish.sovereignty shocks` puts a number on it. Same sixteen delegations; outages last three months; the
enhancing design gives up some capability while the system is up (the price of teaching); while it is out, the
institution works unaided at 70% speed with whatever capacity it kept.

| Break-even: outages a year above which the enhancing design delivers more | 2 years | 5 years | 10 years |
|---|---|---|---|
| overhead 0% | any | any | any |
| overhead 5% | 0.46 | 0.35 | 0.32 |
| overhead 10% | 0.92 | 0.70 | 0.65 |
| overhead 20% | 1.83 | 1.41 | 1.29 |

Read it honestly. With no disruptions, renting wins: the enhancing design pays its overhead for nothing. With a 10%
overhead, it wins over ten years only above about 0.65 three-month outages a year, which is frequent. The hypothesis
that sovereignty-enhancing architectures outperform over long periods holds **conditionally**: the threshold falls as
the horizon lengthens (retained capacity compounds while rented capacity erodes) and rises with the overhead. The model
leaves out price rises, changed terms and errors only an independent party could catch, all of which would lower the
threshold, and it assumes outages end. Its numbers are parameters; the shape is the finding. This result is recorded
against the claim in [REFUTATIONS.md](REFUTATIONS.md).

## Individual freedom without collective sovereignty

```
100 institutions depend on one provider; the alternatives can absorb 15.
  any ONE institution can switch:            100%, in about 40 hours
  if ALL try at once, switching works for:    15%
  the rest must rebuild in-house:            about 240 hours each, from decayed capacity
```

Every institution is free to leave; together they cannot. A plan feasible for one is not feasible for all (the fallacy
of composition, applied to sovereignty). Exit is individual and voice is collective, and a society can have plenty of
the first and none of the second. So collective recovery time must be measured at scale, against the alternatives' real
capacity, not institution by institution.

## What is assumed

- Every number in the demos is a parameter (decay rate, rebuild hours, team count, bound, alternative capacity). The
  qualitative results do not depend on them: a gate on adoption cannot bound recovery time when capacity decays, and
  individual feasibility does not imply collective feasibility. The magnitudes do.
- Linear decay of unaided capacity is a simplification. How fast real organizations lose the ability to perform a
  delegated function is an empirical question, and drills are how to measure it.
- The withdrawal and drill examples are synthetic. The design comparison's growth and decay rates are parameters; the
  measured evidence that design decides the direction comes from the classroom study above, not from this model.
- Real recovery data is the missing piece. The drill protocol is how an institution would supply it; access-control and
  dependency records (OAuth grants, service accounts, provider contracts) are where a study of legitimate drift would
  start.

Sources: H. Bastani, O. Bastani, A. Sungu et al., "Generative AI without guardrails can harm learning: Evidence from
high school mathematics," PNAS 122(26), 2025 (https://doi.org/10.1073/pnas.2422633122). L. Bainbridge, "Ironies of
automation," Automatica 19(6), 1983. Regulation (EU) 2022/2554 (DORA), Article 28(8), and Delegated Regulation (EU)
2024/1773, Article 10.
