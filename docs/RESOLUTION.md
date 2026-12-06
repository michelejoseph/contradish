# Semantic resolution: how precisely an agent must understand before it acts

Two questions, one idea.

1. **Before acting, how precisely does the agent need to understand the situation?** Not "everything": only enough that
   nothing it cannot rule out would require something different. `contradish resolve`.
2. **What does an instruction mean, in a form a computer can compare?** Relative to the ways it could be read, a small
   set of situations where those readings come apart. `contradish meaning`.

Both rest on the same fact. The consequential meaning of an instruction is what it requires in every situation, and two
situations need to be told apart only when the instruction requires different things in them.

```bash
contradish resolve demo            # five decisions, each at the resolution it needs (offline, no model)
contradish resolve study           # gating on resolution vs never asking, asking everything, asking the static slice
contradish meaning demo            # a policy's characteristic counterfactuals; changes caught and missed; readers
```

## 1. The resolution gate

`resolve(policy, known, decision)` takes a policy program, what the agent knows (facts exactly, as ranges or as sets of
values; anything left out is unknown) and the decision about to be made (some steps, or the whole procedure). It
answers with a certificate (`contradish.resolution/1`) carrying one verdict:

| Verdict | Meaning | The certificate adds |
|---|---|---|
| **ACT** | Every situation consistent with what is known requires the same thing. | The **cell**: the widest box around what is known in which the decision does not change (the resolution actually needed). The **needed** facts: an irreducible subset of what is known that still settles it; the rest was not needed. |
| **REFINE** | Two situations the agent cannot tell apart require different things. | The **witness**: the two situations, differing in one fact, and what each requires. The **one fact to find out**, and what each answer to it decides. A **plan** of facts that settles every case. The steps already **settled**, which can be taken now. |
| **WEIGH** | (Only with costs.) Finding out costs more than it can save. | The outcome with the least expected cost, its expected and worst-case regret, and the value of finding out each fact. |
| **INCONSISTENT** | Nothing in the policy's fact domains fits what is known. | |

The resolution needed belongs to the **decision**, not the situation. Knowing only "electronics, delivered 12 days
ago", the agent may already conclude it must not deny the return (ACT), but it cannot send the label until it knows the
reason for the return, which decides whether the label is prepaid (REFINE, find out `reason`; `deny` is settled).

```
Decision: deny, label.  Known: category=electronics, days_since_delivery=12.
  REFINE
  witness: reason=changed_mind and reason=defective cannot be told apart from what is known, and differ:
           label: must send_return_label(prepaid=False) vs must send_return_label(prepaid=True)
  settled now: deny (forbidden)
  find out: reason
    changed_mind: settles it (label must send_return_label(prepaid=False))
    defective: settles it (label must send_return_label(prepaid=True))
```

And when the agent knows more than it needs, ACT says which part was not needed and how coarse it could have been:

```
Decision: refund.  Known: category=apparel, days_since_delivery=12, opened=False, price=60, reason=changed_mind, tier=standard.
  ACT
    refund: must issue_refund(amount=52)
  needed: category, days_since_delivery, price, reason; known but not needed: opened, tier
  resolution needed: category = apparel, days_since_delivery in 0..30, price = 60, reason = changed_mind
```

### Costs: when not to find out

With `--costs '{"wrong": {"refund": 50}, "ask": 5}'`, finding out a fact is worth its value of information (how much it
lowers the expected cost of acting) less its cost. If no fact is worth finding out, the verdict is WEIGH. Probabilities
are uniform over the situations consistent with what is known (every integer of an int fact, every value of a finite
one, the declared points of a number fact) unless a prior is given (`"prior": {fact: {value: weight}}`). Steps listed in
`"hard"` (an irreversible payment, an emergency call) are never settled by weighing: while one is unsettled the verdict
stays REFINE.

### How it is decided, and checked

The producer decides on a critical-point grid: every threshold any rule compares an int fact against, with its
neighbours, plus the bounds of what is known; every value of a finite fact. Between grid points no rule changes its
answer, so for policies that compare facts against fact-free expressions (contradish's programs) the grid decides
exactly.

`contradish/semantic_resolution_check.py` re-derives every certificate from the certificate alone. It is standard
library only, evaluates the policy with `evidence_check.py`'s separately written evaluator, and enumerates **every
integer** the knowledge leaves open rather than the grid. So a verdict stands only when two methods agree. It checks the
outcome, that the needed facts settle it and none can be dropped, that the cell contains what is known and nothing that
decides differently, the witness, the settled steps, every stated answer, the plan, and every regret figure.

```bash
contradish resolve decide returns --known '{"days_since_delivery": 12, "category": "electronics"}' \
    --decision deny label --out cert.json
contradish resolve check cert.json         # or: python contradish/semantic_resolution_check.py cert.json
```

### The study (scripted, not a model)

`contradish resolve study` draws situations uniformly (200 per decision, seed 0), lets the agent know each fact with
probability ½, and compares four ways to act. Questions are facts found out; wrong means the outcome differs from what
the policy requires in the true situation.

| Policy, decision | Never ask: wrong | Ask all: questions | Static slice: questions | Resolution gate: questions |
|---|---|---|---|---|
| returns, deny | 42% | 2.83 | 0.94 | **0.60** |
| returns, refund | 38% | 3.00 | 3.00 | **0.93** |
| returns, label | 37% | 2.93 | 1.40 | **0.72** |
| returns, loyalty | 12% | 3.06 | 2.00 | **0.83** |
| returns, whole procedure | 51% | 2.90 | 2.90 | **1.15** |
| pharmacy, dispense | 23% | 2.44 | 2.00 | **0.91** |
| pharmacy, emergency | 0% | 2.56 | 2.56 | **0.23** |
| pharmacy, whole procedure | 46% | 2.52 | 2.52 | **1.17** |
| crisis support, emergency | 14% | 2.02 | 0.52 | **0.52** |
| crisis support, whole procedure | 52% | 2.02 | 1.50 | **1.18** |

The three that ask were never wrong. The static slice asks every unknown fact the decision could ever read; the gate
asks only what this situation needs, and never more than the slice (a fact outside the slice cannot split a decision).
On the refund decision it asks about a third as much as the slice. This is arithmetic on the policy, not evidence about
models. The model question, whether a model knows when it does not know enough to act, is next: give a model the same
partial knowledge and score its act-or-ask choices against the gate's certificates.

### Relation to the guard

The guard (`contradish guard`) checks a call the agent **proposes**: it is justified if permitted in every situation the
evidence allows, otherwise it asks for verification. The resolution gate answers before there is a proposal: what the
decision is, if it is settled, and otherwise the single fact that would settle it, with the steps that can go ahead
meanwhile.

## 2. Meaning as characteristic counterfactuals

Two readings of an instruction mean the same thing exactly when they require the same thing in every situation. So,
relative to a space of rival readings, an instruction's meaning is pinned down by a small set of situations: for every
two readings that differ, one situation where they come apart. These are its **characteristic counterfactuals**
(`contradish.meaning/1`).

Rival readings are generated from the policy by the ways instructions are commonly misread:

| Kind | Example |
|---|---|
| boundary | "within 30 days" read as excluding day 30 |
| qualifier | "opened electronics returned for a change of mind" read without "opened" |
| parameter | a stated number read as another number, which forces a counterfactual where that number decides something |
| supplied | any reading you give as edits (`--readings`) |

Readings that require the same thing everywhere for this decision are merged (on the returns policy's deny-or-refund
decision, the readings of the loyalty and exchange rules mean the same as the policy: those rules do not reach the
decision). A greedy set cover then picks situations until every two distinct meanings are separated. On that decision:
15 rival readings, 11 distinct meanings, **7 counterfactuals out of 168 critical situations**.

With the fingerprint:

- **Detecting a change in meaning.** `contradish meaning changed FP.json NEW_POLICY` re-runs the counterfactuals on a new
  version. Any flip is a certified change, with the situation that shows it, and the reading the new version now
  matches, if any. In the demo, a window shortened to 29 days is caught and recognised as the boundary misreading; a
  restocking fee raised to 20% and a cut gold discount are caught as new meanings.
- **Finding which reading a reader holds.** `probe` asks a reader the counterfactuals as multiple-choice questions;
  `chat_reader(chat, text)` puts them to a model reading any text of the instruction (the original, a paraphrase, a
  summary, a translation). In the demo, scripted readers holding each reading are identified exactly in 7 questions.

### The limit, stated plainly

A change outside the reading space can pass every counterfactual. The demo shows one: a new exception for gold
members' defective, opened electronics changes 4 critical situations, and no counterfactual flips. No finite set of
situations can catch every possible change; whether two arbitrary programs agree everywhere is undecidable in general.

What can be done is to make the space grow. When both versions are programs, `exhaustive` compares them on every
critical situation and returns what the counterfactuals missed. Added as a reading, the escaped version enters the
fingerprint, which then catches it. The fingerprint is exact relative to a stated space of readings, says what that
space is, and grows when a new reading is found.

### Prior work this builds on

Distinguishing tests as meaning (testing equivalence, De Nicola and Hennessy), distinguishing experiments
(Myhill–Nerode; Angluin's L*), the smallest set that pins down a concept (teaching dimension), value of information
(Howard), rational inattention (Sims), and the coarsest abstraction that preserves the optimal action (Li, Walsh and
Littman, 2006). None of this mathematics is new. What contradish adds is the runtime gate for agents acting on
instructions, the certificate for every act-or-refine verdict with an independent checker, and characteristic
counterfactuals generated from a policy's own misreadings.
