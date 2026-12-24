# Legitimate representational growth (23 December 2026)

CONFIDENTIAL research note, separate from the frozen tier 1 collection and its clone.

The principle under test: **an intelligence should be able to expand its representation of reality without
expanding its own authority over reality.**

## 1. The defect, corrected
The approval gate treated its representation as the boundary of reality.
- **Before:** an entitled party's answer outside the declared values was folded into a represented case and
  certified with "nothing it reads is open". A value no table row matched fell to the default under the same
  certificate.
- **Now (local, unpushed):**
  - **A value outside the declared values** is kept as given and not mapped onto a declared one. Every action that
    reads it waits, as an open question of kind "not represented".
  - **A value no condition matches** still takes the table's decision, but the certificate lists it, and the
    explanation says no rule was written for that value.
  - **The independent checker** (ask_check.py) re-derives both, and rejects a certificate that hides either.
- **Not yet:** the policy can't name who may extend its values or tables, so a "not represented" question is routed to
  nobody. Pinned as a strict expected failure.
- **Tests:**
  - the 61 tests across the 31 files that use the changed modules pass;
  - one other test in those files fails for an unrelated, pre-existing reason (a hard-coded date that became the
    present: it fails on 2b388a4 too);
  - full-suite results are in the reply.

## 2. Five inadequacies and their standing

| Kind | What is wrong | Example | Signal the system can see | Who may settle the value | Who may settle its consequences |
|---|---|---|---|---|---|
| Unknown value | nothing: the value isn't established yet | the recall status before the manufacturer reports | an open question | the component's owners | the law, as written |
| Unrepresented value | the value given lies outside what the law declares | "partial recall" where only true or false exists | an answer outside the declared set (now detected) | the component's owners, who gave it | **whoever may amend the law**: undeclared today |
| Inadequate question | the question can't express the distinction that matters | "recalled?" when what decides it is which units were recalled | answers that don't fit the question's form; owners answering a different question; repeated "partial" or "it depends" | the law's author: a new or reshaped question | the law's author |
| Inadequate classification scheme | the table's categories don't separate cases that deserve different treatment | a fee of 15% falling to the default; my own coding of ambiguity kinds (section 4) | values no condition matches (now flagged); heavy use of the default; many kinds seen once | the scheme's owner | the scheme's owner |
| Inadequate governing rule | the rule, applied correctly, gives an outcome its owners would not endorse | "deny" at 15%, if the owners never meant it | owners' later rulings or overrides that contradict the table's past outputs (contradish's recheck: superseded or stale) | the rule's owners, by its amendment procedure | the rule's owners |

The first four are failures of **representation**. The fifth is a failure of the **norm** itself, and only its
owners can repair it.
- **Standing over a value differs from standing over its consequences.** The manufacturer may establish that units
  were partly recalled. That doesn't entitle it, or the agent, to decide what a partial recall means for refunds.
- **This division is old.** Law divides finding facts from setting what follows from them. In contradish it was
  missing, because the gate assumed the declared values were complete.

## 3. Prior work
The separations used here are established; their use in contradish is an application.


**Not forcing the unknown into a known category.**
- Database theory names the assumption the gate was making: the closed-world assumption, under which whatever isn't
  represented is treated as false ([Reiter 1978](https://doi.org/10.1007/978-1-4684-3384-5_3) (not read in full)).
- Open-set recognition formalises the alternative for classifiers. A recognizer should reject an input belonging to
  no known class, rather than assign it to the nearest one, and it is evaluated on that "open space" risk
  ([Scheirer 2013](https://doi.org/10.1109/TPAMI.2012.256) (not read in full)).
- Novelty detection is the wider field ([Pimentel 2014](https://doi.org/10.1016/j.sigpro.2013.12.026) (not read in
  full)). The correction above is the open-world stance applied to declared values.

**Growing a representation by refining it from a counterexample.**
- In model checking, CEGAR refines an abstraction when a counterexample turns out to be spurious. Finding the coarsest
  refinement is NP-hard, so a polynomial heuristic is used
  ([Clarke 2000](https://doi.org/10.1007/10722167_15) (not read in full); [Clarke 2003](https://doi.org/10.1145/876638.876643) (not read
  in full)).
- CEGAR's refinement needs no authority, because it changes only the verifier's model of a fixed system and
  specification. **That is the dividing line for this note:** refining one's model of a given reality can be
  automatic, while changing what counts in an institution can't.

**Representation change, governed.**
- Ontology change is a recognized field with its own terminology for evolution, versioning and related subproblems
  ([Flouris 2008](https://doi.org/10.1017/S0269888908001367) (not read in full);
  [Zablith 2013](https://doi.org/10.1017/S0269888913000349) (not read in full)).
- A six-phase evolution process with user-chosen "evolution strategies" puts each change under the user's policy
  ([Stojanovic 2002](https://doi.org/10.1007/3-540-45810-7_27) (not read in full)).
- Database schema versioning handles the mismatch between data and a changed structure
  ([Roddick 1995](https://doi.org/10.1016/0950-5849%2895%2991494-k) (not read in full)).

**The closest precedent for discovery without authority: TermGenie at the Gene Ontology**
([Dietze 2014](https://doi.org/10.1186/2041-1480-5-48)).
- Curators generate new classes from formal templates, with reasoning checks for validity, uniqueness and relation to
  existing classes.
- Each generated class goes into a review queue, where an ontology developer approves, modifies or obsoletes it.
  Nothing enters the ontology before review, and only authorized curators may submit.
- From July 2010 to June 2014, about half of all new Gene Ontology classes (4,715, 51.4%) came through it, and 70
  were later obsoleted.

That is "expand the representation without the proposer gaining authority to bind", working at scale. contradish has
nothing equivalent (the companion investigation's finding 2).

**Adaptive governance.** Governing under change is treated as a matter of institutions, not of a single agent.
- Multi-level, learning-based arrangements are central to adaptive governance
  ([Folke 2005](https://doi.org/10.1146/annurev.energy.30.050504.144511) (not read in full)).
- Analytic deliberation, nesting and institutional variety are central to governing the commons
  ([Dietz 2003](https://doi.org/10.1126/science.1091015) (not read in full)).

Representations there change through the parties with standing.

**Unknown unknowns.**
- Dietterich separates known unknowns, which a system can reason about, from unknown unknowns, which its models don't
  capture at all ([Dietterich 2017](https://doi.org/10.1609/aimag.v38i3.2756) (not read in full)).
- Finding a model's confident errors needs an oracle's labels; Lakkaraju and colleagues find them by budgeted
  exploration ([Lakkaraju 2017](https://doi.org/10.1609/aaai.v31i1.10821) (not read in full)).

**Assessment.** Each separation used here has a precedent:
- open world against closed world;
- rejecting the unknown;
- proposal against adoption (TermGenie, code review, legislative initiative);
- fact against consequence (law);
- refining a model against changing a norm (CEGAR against amendment).

No novelty is claimed. If anything is specific to contradish, it's a certificate that states its own representational
scope and fails closed when an actual answer falls outside it. That too is close to open-set rejection, and would need
its own prior-art check before any claim.

## 4. Detecting incompleteness in advance
Yes, in a statistical sense with an old basis. Good–Turing estimation gives the probability that the next observation
is of a kind not yet seen: the share of observations whose kind occurred exactly once
([Good 1953](https://doi.org/10.2307/2333344) (not read in full)).

**Offline test on the dry run's ambiguity log** (10 university policies, 42 ambiguities):
- **The counts:** 20 kinds, 14 of them seen once.
- **Estimate:** 0.333 chance that the next ambiguity is of a new kind.
- **Leave-one-policy-out:**
  - the estimate from the other nine averages 0.341, against 0.323 actually new;
  - per policy, the actual share ranges from 0 to 0.5. The estimate is calibrated on average and says nothing about
    which document will bring something new.
- **Chao1:** about 118 kinds in total. That is unstable, since only one kind was seen twice.
- **Order dependence:** over 10,000 random orders, the tenth policy still brought at least one new kind 80% of the
  time.

**Two limits:**
- The "kinds" are my own labels, so these estimates are partly about my classification scheme. That is the fourth kind
  of inadequacy, met in the analysis itself.
- Ten documents is a small sample.

**What this suggests for the product** (not built):
- The gate already has signals of incompleteness that don't need the missing distinction named: unrepresented
  answers, default fall-through and "blind" questions.
- Their rates, over time, could estimate how often the representation is outgrown, as Good–Turing does for unseen
  kinds.
- Such an estimate says how much of the representation to distrust. It says nothing about what to add, and it grants
  nobody authority to add it.

## 5. Discovery without binding authority
The pattern the prior work supports, stated as requirements rather than a mechanism:
1. **Record and preserve:**
   - keep what was encountered, verbatim, with its source;
   - mark it as outside the representation;
   - never map it onto a represented category (open-set rejection).
2. **Propose separately from adopting:**
   - an intelligence may propose a new value, question, category or rule (TermGenie's generation);
   - adoption is an act by whoever has standing over that part of the representation (its review queue).

   The proposer's capability earns it no standing.
3. **Separate the value from its consequences:** whoever may establish the new value (its owner) is not thereby
   entitled to settle what follows from it (the law's owner).
4. **Act meanwhile only where nothing depends on it:**
   - an action whose decision is the same under every candidate consequence can proceed (contradish's existing
     invariance test, applied to candidate extensions);
   - an action that depends on it waits for the act.
5. **Declare who may extend the representation.** Without it, a discovered distinction has nowhere legitimate to go
   (the pinned expected failure).

**Testing the principle.** It would be refuted by a case where expanding the representation necessarily confers
authority. One candidate: a classification that settles a consequence by its very definition, such as a category
named "eligible for full refund". There, choosing the category is choosing the outcome. The requirement then is that
categories which carry consequences must be adopted by whoever owns those consequences, which is condition 3.

So the principle holds only if representation is kept apart from consequence. That has to be designed in; it doesn't
hold by default.

## Not done
- Nothing pushed.
- No mechanism beyond the correction.
- No paid calls.
- The tier 1 collection and its clone untouched.
