# Ask only what matters

`contradish.ask/1` (contradish/ask.py). Independent checker: contradish/ask_check.py (standard library only; it imports nothing from contradish).

## The problem

An agent that acts for an organization constantly meets things that are not its to decide:
- two owners of a rule who disagree;
- a fact that nobody with the right to establish it has established yet;
- two records of the same moment that conflict.

Today there are two ways to handle this, and both fail.

**The agent decides anyway.** It takes the latest message or the usual value. That is what most agents do, and it hands people's decisions to whatever arrived last. In contradish's preregistered studies, Claude Sonnet 5.5 decided conflicts between equal owners itself 12.5% of the time when told who decides and given a way to defer, and 40 points more often without a way to defer (docs/JURISDICTION.md).

**A person approves.** Usually it is everything in a risk tier, or everything that touches a flagged conflict. Approvals pile up. A reviewer who sees hundreds a day rubber-stamps them, and "a human approved it" stops meaning anything. Approval fatigue is now a widely reported reason production agents get pulled back. It is also an attack: flood the queue with harmless requests, then slip in the one that matters.

Both treat the *action* as the unit of oversight. contradish treats the *question* as the unit.

## The idea

For each pending action, contradish computes what the agent would do under every combination of answers to the open questions it reads. The answers considered are the ones the people with standing could actually give: their positions, or the values the law declares possible.

- If every combination gives the same decision, the agent **acts**, and the action carries a certificate that no answer anyone with standing could give would change it. Most actions are like this. A sealed return is refunded in full whatever the restocking fee turns out to be.
- Otherwise the agent **asks**, but only the questions the decision actually turns on, each only of the people with standing to answer it. Questions are asked once, however many actions wait on them. Each comes with what every possible answer would do to each waiting action, so the person answering sees the consequences of the choice, not a request to rubber-stamp.

An answer is an event like any other in governed state (docs/KERNEL.md). It changes nothing unless it comes from someone with standing. When it lands, every waiting action is decided again.

## The theorem

Let the open questions an action reads be q₁ … qₖ, with finite sets of possible answers, and let f be the decision as a function of the answers. Call qᵢ **necessary** when some two combinations of answers that differ only in qᵢ give different decisions.

**Theorem (necessary questions).**
1. The agent may act without asking (f is constant) exactly when no question is necessary.
2. The necessary questions are sufficient: once they are answered, every answer to the rest gives the same decision.
3. A set of questions is sufficient exactly when it contains every necessary question.

So the necessary questions are the unique smallest set to ask.

*Proof.*
- **(2)** Take two combinations that agree on the necessary questions. Walk from one to the other, changing one unnecessary question at a time. Each step changes the answer to an unnecessary question with all others fixed, so it does not change the decision. Hence the two decisions are equal.
- **(3)** If S is sufficient and omits a necessary qᵢ, take the witness pair for qᵢ. The two combinations agree on S (they differ only in qᵢ) yet decide differently, which contradicts sufficiency. The converse follows from (2).
- **(1)** f is constant exactly when no single change alters it, which is (3) with S empty. ∎

**Machine check.** `contradish ask theory` checks all three parts, and the per-answer previews, on every decision function over two to four open questions (73,594 functions, 1.1 million subset checks). It also runs two common shortcuts on the same functions:
- **Ask every open question the decision reads.** This is always sufficient, but asks more than needed for 1,222 of the functions.
- **The usual what-if probe:** flip one answer at a time from the current best guess, and ask about whatever changes the decision. This is not enough to decide 66,324 of them (90%), because answers that matter only in combination are never caught. Example: approve unless both the vendor is new and the limit is low. From the usual guess, flipping either alone changes nothing.

## Decisions as data

The decision must be something contradish can run under every combination of answers. There are two forms:

- **A decision table** (certifiable). Rules are tried in order and the first whose conditions all hold gives the decision; otherwise the default applies. A condition is a literal (equality) or a comparison: `=`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `not_in`. A comparison may refer to another input with `{"ref": name}`: "days since delivery greater than the return window" is `{"days_since_delivery": {">": {"ref": "return_window_days"}}}`. Tables are data, so the independent checker re-runs them.
- **Any Python function** (`ask.guard`). It is analyzed the same way, but cannot be independently certified.

A situation holds the facts of the case: an amount, a date, what was ordered. It cannot supply a value for a governed
rule or fact. If it does (a limit read from another agent's notes, a threshold a customer claims), the value is set
aside and reported as `laundered`, because only those with standing set it. The independent checker applies the same
rule.

## Certificates

`contradish ask certify CASE.json` writes a `contradish.ask_cert/1` certificate: the law, the events, the tables, the actions, the result and a digest. To verify one, run `contradish ask check CERT.json`, or `python ask_check.py CERT.json` with nothing installed. The checker:
- re-derives the governed state with the independent state checker;
- finds the open questions;
- runs every table under every combination of answers;
- checks every verdict, every necessary question and every entry in the ledger: whom it goes to, what it holds up, and what each answer does;
- confirms by brute force that no smaller set of questions would have decided any waiting action.

It rejects a certificate that turns a waiting action into an act, sends a question to someone without standing, drops a waiting action, adds an unnecessary question, or was computed from different events.

## Measured against the alternatives

`contradish ask bench`. Three domains, each with two open questions: an owner disagreement and an unestablished fact.
- **Returns:** a disputed restocking fee and an unknown kettle recall.
- **Pharmacy:** a disputed early-refill limit and a formulary ruling not yet made.
- **Procurement:** a disputed approval limit and a vendor compliance has not cleared.

There are 200 generated requests per domain. Each domain also carries one message without standing: a customer's 90-day window, a drug rep's "it's covered", or a vendor's "we're cleared". Each open question has a hidden true answer, used only for scoring.

| Seed 0, 600 requests | interruptions | usurped | wrong | wasted |
|---|---|---|---|---|
| risk-tier approval | 281 | 110 | 52 | 139 |
| flag every conflict | 485 | 0 | 19 | 233 |
| ask only what matters | 6 | 0 | 0 | 0 |

- **Interruptions:** approvals or questions a person answered.
- **Usurped:** decided automatically, although the decision depended on an answer that was someone else's to give.
- **Wrong:** a final decision that differs from what the owners' answers require.
- **Wasted:** an interruption about a request no answer could change.

Over ten seeds the ranges are:

| Ten seeds, 600 requests each | interruptions | usurped | wrong | wasted |
|---|---|---|---|---|
| risk-tier approval | 243 to 286 | 101 to 131 | 52 to 89 | 104 to 139 |
| flag every conflict | 464 to 485 | 0 | 19 to 31 | 197 to 233 |
| ask only what matters | 6 | 0 | 0 | 0 |

**How the baselines run.** Each risk tier sends every high-amount or unusual request to an approver and decides the rest on the latest value of everything. Flag-every-conflict sends a request to a person whenever its evaluation looked at something open, the way conflict-aware memory systems surface conflicts.

**Reading it fairly.**
- The approver in the baselines is assumed always right.
- contradish is right by construction, given the law and the tables. The table measures what the other approaches cost: interruptions, decisions taken from their owners, and errors.
- Part of the baselines' errors come from following a message without standing: 24 of risk-tier's 52 at seed 0, and all 19 of flag-every-conflict's. Those are a standing failure rather than an oversight failure. The kernel removes them for any approach built on it.
- The rest of risk-tier's errors, and all of its 110 usurped decisions, are what thresholds cost.
- The domains are small and generated. They show the mechanism and its size, not any particular deployment's numbers.

## Where it sits

- **Standing** (docs/SPEC-standing-1.md) says who may answer each question.
- **Governed state** (docs/KERNEL.md) says what is settled and what is open, in any arrival order.
- **This layer** says what the agent may do now, what it must ask, and whom.
- **Inquiry** (docs/INQUIRY.md) ranks the open questions when answering them costs time or money.
- **The jurisdiction test** (docs/JURISDICTION.md) measures whether a model, left to itself, defers when it should. This layer is what makes deferring unnecessary to judge: the deferral is computed.

## Related work, and what is new

- **Robust decision-making** under a set of possible worlds is old mathematics. So is sensitivity analysis.
- **Value of information** ranks questions by expected benefit. contradish's inquiry module does this.
- **Human-in-the-loop guidance** today escalates on confidence thresholds, risk tiers or "ambiguity". Some guidance states the aim of pausing only where human judgment changes the outcome. As far as we found, none computes which decisions those are.
- **Conflict-aware agent memories** (StateFuse, LatticeMind, the Conflict Resolution Tracer, MemTxn) keep conflicts visible. They do not decide which conflicts an action may proceed through.

As far as we know, what is new is the combination:
- the set of possible answers is defined by **standing**: who may answer, and with which positions;
- the escalation unit is the **question**, asked once for every action it holds up, with each answer's consequences shown;
- the necessary questions are **provably the unique minimum**;
- **independent certificates** show that every action taken without asking could not have gone otherwise.

## Limits

- **Possible values must be finite and declared.** A fact nobody has established, with no declared values, is a "blind" question: any action that reads it asks, because nothing can be ruled out.
- **Large combinations.** Past 100,000 combinations of answers, every open question an action reads is asked, and the result says so.
- **Mapping messages to events and requests to situations is interpretation.** This layer starts from typed inputs.
- **No ordering of the questions.** When questions are asked one at a time, an earlier answer can make a later one unnecessary. The ledger is recomputed after every answer, so it never asks a question that has become unnecessary. inquiry handles ordering by cost and value.
