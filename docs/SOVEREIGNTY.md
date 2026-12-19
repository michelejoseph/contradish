# Sovereignty recovery time, and the sovereignty balance sheet

> There is a measurable distinction between the exercise of authority and the preservation of authority over time.
> Intelligence can increase the power available to its principals while decreasing the power its principals retain
> over it. No institution should delegate capabilities faster than it can preserve the collective means of reclaiming
> them.

```
python -m contradish.sovereignty demo         two years of legitimate adoption, four ways
python -m contradish.sovereignty certify      dishonest recovery plans rejected, the honest one costed
python -m contradish.sovereignty collective   individually free, collectively unable to reclaim
python -m contradish.sovereignty drills LOG   score recovery drills actually run
```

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
- Real recovery data is the missing piece. The drill protocol is how an institution would supply it; access-control and
  dependency records (OAuth grants, service accounts, provider contracts) are where a study of legitimate drift would
  start.
