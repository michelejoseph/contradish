# Writing a policy that is read exactly

A policy in free prose needs a model to be turned into rules, and a model can misread it. A policy written in the
small, fixed form below is read **by grammar**: every line either becomes part of the program or is an error with
its line number. There is nothing to misread, and `contradish lint` needs no model and no API key.

```bash
contradish lint returns.policy.md        # exact; findings name the rule (C3) and its heading
contradish ci .                          # also finds and lints every *.md written in the form
```

The two forms are interchangeable downstream. The shipped returns policy in this form,
`contradish/templates/example_policy.policy.md`, compiles to exactly the rules a model produced from its prose
(`example_policy.encoded.json`), and `lint` finds the same four contradictions in both (`tests/test_policy_markdown.py`).

## The form

```markdown
# Returns and refunds

Facts:
- days_since_delivery is a number from 0 to 120, usually 10.
- category is one of general, electronics, final_sale.
- opened is yes or no.
- tier is one of standard, gold.

Only one of these may happen: issue_refund (refund less any fee), issue_full_refund (full refund), deny_return or deny_late_return (no return).

## C1. You can return any item within 30 days of delivery for a refund of the purchase price.
Let window_days be 30.
Let in_window mean days_since_delivery is at most window_days.
When in_window: issue_refund as refund with restocking_fee_pct = fee_pct if opened and category is electronics, otherwise 0.

## C2. Opened electronics carry a 15% restocking fee.
Let fee_pct be 15.

## C3. Final sale items cannot be returned.
When category is final_sale: deny_return as deny_final with reason = "final_sale".

## C6. Every customer is told the outcome of their return by email.
Always: email_outcome as notify.
```

| Line | Meaning |
|---|---|
| `# TITLE` | the policy's title |
| `Facts:` then `- NAME is a number from A to B[, usually N].` | an integer fact |
| `- NAME is one of V1, V2, ...[, usually V].` | an enum fact (the first value is the usual one) |
| `- NAME is yes or no[, usually yes].` | a boolean fact |
| `Only one of these may happen: A, B, C or D.` | actions that exclude each other. `C or D` is one side (two ways of one outcome); `A (label)` names a side. Any number of these lines. |
| `## ID. SENTENCE` | a clause: its id, and the sentence a person reads |
| `Let NAME be 30.` / `Let NAME be "text".` | a parameter |
| `Let NAME mean CONDITION.` (or `be EXPRESSION`) | a definition |
| `When CONDITION: ACTION [as STEP] [with ARG = EXPR, ...].` | the action the clause requires when the condition holds |
| `Always: ACTION [as STEP] [with ...].` | an action required in every situation |
| `Otherwise allowed when CONDITION.` | the previous step is permitted (not required) there |
| blank lines, and lines starting with `>` | ignored (notes) |

**Conditions** are English comparisons:
- `is at most`, `is at least`, `is more than` / `greater than` / `over`, `is less than` / `under`;
- `is`, `is not`, `is one of A, B`, `is not one of A, B`;
- `and`, `or`, `not`, and parentheses.

**Expressions** use `+ - * /`, `min( )`, `max( )`, `round( )`, `A if C, otherwise B`, numbers, `yes`, `no` and
`"quoted text"`. `and` binds tighter than `or`.

**Each rule names its own action.** Two clauses cannot require the same action name, so that every verdict can say
which rule acted. When two rules lead to the same outcome (two ways of denying access), give each its own name and
put them on one side of the exclusion line:

```markdown
Only one of these may happen: grant_access or grant_incident (access granted), deny_contractor or deny_long (access denied).
```

**Every bare word must be known.** A bare word must be a fact, a `Let` name, or a value of an enum fact. Anything
else, such as a typo like `prcie`, is an error at its line. A typo would otherwise become a value that never matches,
and a rule that silently never fires is exactly the kind of fault lint exists to find.

## What it does not do

It does not understand free prose. A file without a `Facts:` section and `##` clauses is treated as prose, and
`lint` asks for `--model` as before. The form is for policies that should be checkable as written: the sentence a
person reads sits next to the rule that is checked, in one file under review.
