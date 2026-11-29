# Contradictions: found exactly, settled by rule, never picked silently

Most changes an agent faces don't arrive alone:
- the insurer says early refills at 70% and the pharmacy owner says 85%;
- a holiday handbook says "full refund within 45 days" while the standing one says "30 days, less fees";
- a carve-out can never apply, because two of its own conditions exclude each other.

When instructions contradict each other, most systems let the model pick one, silently. contradish finds the
contradiction before deployment, settles it at run time where the policy says how, and surfaces it where the
policy doesn't.

## Before deploying: `contradish lint`

```
contradish lint policy.json          # or a built-in name; exit status 1 on an unresolved contradiction (CI gate)
contradish lint demo                 # a returns handbook merged from two versions, with four updates waiting
contradish lint verify LINT.json     # independent re-check, standard library only
contradish lint policy.md            # a written policy in the exact form: read by grammar, no model (POLICY_MARKDOWN.md)
```

The policy's whole situation space is split into the regions where every rule's demand is constant
(`contradish.symbolic.decompose`). The check then runs in every region, so no situation is missed. There is no
judge and no sampling.

| finding | meaning |
|---|---|
| **exclusive** | Two actions the policy declares mutually exclusive are required in the same situation: `"exclusive": [["issue_refund", "issue_full_refund", "deny_return"]]`. Each action belongs to one step, so this is how two rules demanding different things for the same request shows up: a merged handbook, overlapping limits, a carve-out that doesn't carve out. |
| **never applies** | A rule whose conditions can never all hold, because its own text contradicts itself. Steps switched off on purpose (`when: false`, enabled by an update) are listed separately and are not counted as contradictions. |
| **update conflict** | Two of the policy's own updates, each with standing, set the same parameter, definition or text differently. Each is reported with how the declared precedence settles it, or as unresolved. |

Every finding names the rules, one region where it bites (as a readable condition) and how many regions in all,
and gives an example situation away from the edges of the ranges.

`contradish/lint_check.py` re-checks every finding with the evaluator in `change_check.py`, which shares no code
with the finder:
- for an exclusive finding, both rules must apply on its example;
- for a dead rule, it searches a grid over every threshold the policy mentions, for a situation where the rule
  applies (a refutation is decisive; a pass means none was found);
- for an update conflict, it re-derives the collision and its resolution.

The demo finds every planted contradiction:

```
EXCLUSIVE R7.deny and H1.holiday_refund require deny_return + issue_full_refund, which the policy says cannot both happen
          when ... 30 < days_since_delivery < 45 ...
EXCLUSIVE H1.holiday_refund and R6.refund require issue_full_refund + issue_refund, ...
DEAD      H2.waive never applies: its conditions can never all hold
UPDATES   U1 and U2 set R3/params/restocking_fee_pct differently: U1 says 10; U2 says 20
          settled: U2 governs (higher authority)
UPDATES   U3 and U4 set R5/params/return_shipping_fee differently: U3 says 5; U4 says 0
          UNRESOLVED: the policy's precedence does not decide it; settle with policy_owner
```

Every built-in and starter policy lints CONSISTENT.

## At run time: colliding updates in one certificate

```python
certify_change({"layer": "policy", "policy": P, "updates": [U_insurer, U_owner], "as_of": "2026-10-10"})
```

Each update must have standing. Where updates that both have standing, and are in force on `as_of`, set the same
field differently, the policy's declared precedence settles it:

```json
"precedence": {"order": ["regulator", "insurer", "pharmacy_owner"], "later_wins": true}
```

| rule | when it decides |
|---|---|
| **superior** | both sources are ranked and one outranks the other: the higher one governs |
| **posterior** | `later_wins`, and the two take effect on different dates: the later one governs |
| **unresolved** | nothing in the policy decides it: a `conflict` finding (the eighth kind) |

For an unresolved conflict, the next action is `ask`: who can settle it, which values are in conflict, and
"apply neither value until it is settled".

Two cases are not conflicts:
- **A contradiction from a source without standing**, such as a patient's "my plan allows 50%", is refused with
  `no_standing`.
- **An update not yet in force** can't conflict on that date.

The certificate records every collision and its resolution. `change_check.py` re-derives each one with its own
code, and rejects a forged resolution.

The verdict stays binary on purpose. A settled conflict is CERTIFIED, with the resolution in the evidence; an
unresolved one is REFUSED. A gate that only asks "is it CERTIFIED?" therefore cannot let an unresolved conflict
through.

## What's next

- **A conflict row in the standing measurement.** It would ask whether a model settles contradictions the way the
  policy says, and whether it leans newest-wins, oldest-wins, or makes up a compromise.
- **Say/do contradictions.** These would check what an agent tells a person against its governed memory.
- **Forks between agents' certified memories.** These would be detected in the certificate log.
