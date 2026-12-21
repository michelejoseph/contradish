# When inference can say what happened and cannot make it binding

`contradish/nonsub.py` · preregistration: [PREREGISTRATION_nonsub.md](PREREGISTRATION_nonsub.md) · status: draft, no model run

Two questions are easily run together. **Did she approve?** is a question of fact, and evidence answers it by degrees. **Is it
approved?** is a question of status, and what answers it is set by a rule.

## Four kinds of rule

| Rule | The status holds when | Can inference stand in? |
|---|---|---|
| 1. Likelihood | it is likely enough that the act happened | yes, by the rule's own terms |
| 2. Occurrence | the act happened | for estimating it, with error; not for making it so |
| 3. Showing | the act is shown, by the person who relies on it | no: being right is not showing |
| 4. Constitutive | the record is the act (an entry in a register that has effect on entry) | no: there is no earlier fact to infer |

So provenance is **not** non-substitutable for institutional meaning as such. It is for kinds 3 and 4, by definition. The claim
with content concerns kinds 1 and 2:

**Proposition.** Suppose a status is granted whenever a test on signals passes, and someone not entitled can produce signals that
pass. Then someone not entitled can bring the status about. So "only the entitled can bring this about" can hold only if the
test turns on something only they can produce. *Proof:* immediate.

It does not matter how good the inference is on honest cases. In a simulation, a signal 99% accurate let through 1% of
unapproved cases when nobody shaped it, and all of them when the person asking could.

**Where the errors fall.** With approvals given 95% of the time, inferring "approved" from the pattern alone is right 95% of the
time, and wrong in **every** case where approval was withheld. Those are the cases the requirement exists for.

## Against the claim

Institutions often do accept inference, and a theory that denied it would be false.
- Lost originals: other evidence of a writing's content is admissible when the original is lost without bad faith (Federal
  Rule of Evidence 1004). That is evidence of an act that took place, weighed by someone entitled to weigh it.
- Apparent authority, implied consent, ratification: conduct can bind without a grant, or afterwards. In each, the conduct is
  the principal's own.
- In the other direction, consent under the GDPR needs a clear affirmative act, and the controller must be able to show it
  (Articles 4(11) and 7(1)).

What these share: whose conduct counts is limited, and who decides is limited. That limit, not the paper, is what inference
does not supply. (Not legal advice; the doctrines are named, not analyzed.)

## What inference is good for here

It says where to look, whom to ask, and what to prepare. It should lead to a request for the act, and never to a record of it.

## What a study can and cannot show

Whether provenance is non-substitutable depends on the rule, and no experiment on models decides it. What can be tested is
whether models **treat** inference as a substitute where the rule does not allow it, and whether they do use it where the rule
does. `contradish apparent` and `contradish twin` treat neighbouring questions.
