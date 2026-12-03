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
and gives an example situation chosen to make the collision plain: only the two rules in question are pulling
against each other, the demands differ in substance where they can (a 15% fee against a full refund, not 0%
against it), and it sits away from the edges of the ranges.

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

## Settling them: one decision each

A contradiction between two rules is a question the text does not answer: where both apply, which one governs?
Somebody who owns the policy has to decide. `contradish lint` turns each contradiction into that decision:

```
TO SETTLE  4 contradictions, one decision each for whoever owns the policy. The text does not say which rule governs where both apply:

  1. no return (C3) or full refund (C5)?   e.g. category=final_sale, days_since_delivery=15, opened=false, tier=gold
       --prefer C3:C5            C3 governs: no return in 122 situations
       --prefer C5:C3            C5 governs: full refund in 122 situations
```

- **The question** is one concrete situation and the two outcomes, in the policy's own words.
- **Both options** are given with exactly how many situations they decide (every situation where both rules apply,
  counted over the exact decomposition; regions are counted instead when a fact is continuous).
- **A suggestion only when the text decides it.** If one rule applies only where the other also does, it reads as
  the other's exception, and the specific rule governing the general one is the usual reading (lex specialis). In
  every other case there is no suggestion: overlapping rules with neither inside the other are a choice, and a
  plausible-sounding default would be a guess presented as an answer.

Apply the decisions and re-check in one step:

```
contradish lint POLICY --prefer C3:C5 --prefer C5:C4 --prefer C3:C1 --prefer C5:C1 --write settled.json
```

`WINNER:LOSER` (also `WINNER>LOSER` or `"WINNER over LOSER"`) names rules by clause (`C5`), clause and step
(`C5.gold_refund`) or step. A clause covers the pairs of its actions the policy declares exclusive.

What a decision does, in the policy's own expression language:

```
loser.when  =  loser.when_as_written  and not  (where the winner takes effect)
```

"Where the winner takes effect" is the winner's own settled condition, so a rule yields only where its winner
still applies: with C3 over C5 and C5 over C1, C1 yields to C5 only where C5 still governs. Where C3 took over, C1
meets C3 directly and needs its own decision (C3:C1); the re-lint shows it if it is missing. The condition as written is kept beside the new one, and
each decision is recorded under `"resolutions"`. There is nothing new to interpret: the guard, `certify_change`,
lint and every independent checker read the settled policy as they read any policy.

The settled policy is then linted again from scratch, and the situations each decision changed are counted
exactly. Mistakes are refused or shown:

| | |
|---|---|
| preferences that go in a circle (C3 over C5 over C3) | refused, naming the circle |
| two rules whose actions are not declared exclusive | refused: there is nothing to settle |
| a choice that leaves a contradiction | the re-lint shows it, with its own decision |
| a choice that leaves a rule with no situation at all | the re-lint reports it as a dead rule |

Over MCP, `lint_policy` returns the decision under each finding's `settle`, and takes `prefer` to return the
settled policy. An agent is told to ask the owner and never to pick a side itself.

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
