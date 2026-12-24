# Epistemic, representational and institutional growth (23 December 2026)

CONFIDENTIAL research note. Separate from the frozen tier 1 collection and its clone. Nothing here was implemented
beyond the two commits listed at the end.

**Principles under test (Michele, 23 December):**
1. An intelligence should not need institutional permission to discover a factual truth.
2. Discovering that truth must not automatically confer authority over its institutional consequences.
3. An institution's refusal to recognize a factual distinction must not cause the system to erase it.

## 1. Three processes
- **Epistemic growth: learning what is the case.**
  - It needs access to evidence, not permission.
  - Anyone in a position to know can contribute; independent sources add up; a conflict means someone is wrong.
  - contradish's own FIT, corroboration and certainty documents already say this: the right to say what is comes from
    access.
- **Representational growth: what can be expressed.** New values, questions, categories and distinctions.
  - Recording something the representation lacks needs no permission (keep it as given, marked unrepresented).
  - Adopting it into the representation that decisions read is an act of whoever owns that representation.
- **Institutional growth: what counts and what follows.** Rules, consequences, defaults, who decides.
  - Only those with standing, by their procedure.

**They come apart in every direction:**
- A truth can be learned that the representation can't express: epistemic growth without representational growth.
- A category can be added whose consequences are undecided: representational growth without institutional growth.
- An institution can decline to recognize a distinction that is nonetheless true: institutional refusal with no
  epistemic retraction.

## 2. What contradish does today (the approval gate, tested 23 December)

| Case | Behaviour | Against the principles |
|---|---|---|
| The agent itself finds evidence of a partial recall (it has no standing over the recall) | event kept; set aside as "support_agent may not establish it"; the decision asks the manufacturer | right not to act on it; **wrong to frame discovery as illegitimate** (principle 1). The finding isn't passed to the manufacturer with the question, so the entitled party is asked without the evidence |
| The agent passes the same value inside the request | reported for that action as a value it may not supply, then dropped | the finding is not kept anywhere |
| The manufacturer establishes "partial recall", outside the declared true or false | kept as given; actions that read it wait (since 9b1c17f) | principles 2 and 3 now hold for this case |
| The institution later re-declares the fact as true or false only | the value and its event remain (the record is append-only) | principle 3 holds at the level of the record |

**The underlying conflation.** The gate models every fact as owned. A fact counts for decisions only when its listed
owner establishes it, and the gate labels such questions "epistemic". That fits an institutional fact, constituted by
an act (a recall is issued when the manufacturer issues it). It doesn't fit a brute fact (units are defective), which
anyone with access can find out.

The ladder (docs/LADDER.md) already separates discovered rungs (measure, context, causal) from constituted ones (record,
open). The gate doesn't carry that separation.

**So contradish preserves the record, but has no epistemic layer for decisions:**
- no place where a discovered truth lives with its provenance and evidence;
- no status saying it is known but not established for decisions;
- no channel that hands it to whoever may establish its consequences.

## 3. Preserving truths whose consequences are unresolved (requirements, not a mechanism)
1. **Keep the finding:** content verbatim, source, evidence and time, in a store decisions don't read directly. An
   append-only record already exists (events, intake's `said`), so this is a matter of status and visibility, not of
   new storage.
2. **Give it a status from each process separately:**
   - epistemic (reported; corroborated by independent sources with access; contradicted);
   - representational (represented; unrepresented);
   - institutional (established for decisions; not recognized; consequences undecided).

   None is derived from another.
3. **No status from one process deletes another's.** An institution's "not recognized" sets the institutional status
   alone. It leaves the epistemic record, and its corroboration, in place.
4. **Route the finding with its evidence** to whoever may establish its consequences. The question carries the finding
   ("the agent found X, from these sources"), rather than asking them from nothing.
5. **Act meanwhile only where nothing depends on it.** The existing invariance test applies: proceed if every
   candidate consequence gives the same decision; otherwise wait.

## 4. An authorized default against an accidental fallback
Every decision table must have a default (`gate.table()` requires it). The gate therefore can't tell the two apart:
- **A default the rule's owners chose for every case no row lists.** "Anything not listed is denied" is a decision.
- **A value an author had to supply,** or that covers cases nobody contemplated. Here the decision is a fallback of
  the representation, not of the institution.

**Disclosure isn't faithfulness.** Since 9b1c17f, a value no row matches is listed on the certificate, and the action
still takes the default. That's honest about the gap. But the decision is faithful only if the default was authorized
for that value. When it wasn't, disclosure makes the gap visible without making the decision right.

**What would separate the two** (not implemented; it changes the policy format):
- The table declares whether its default is authorized for unlisted cases, and by whom (owners, date).
- Without that declaration, a case decided only because a value matched nothing is "decided by fallback", and waits,
  as an unrepresented value does.
- Existing tables would need the declaration added, or would start asking where they now act: 6 `table(...)` calls
  and 65 `"default":` entries in code, tests and examples.

**Evidence that accidental fallbacks are common in real policies.** In the ten published policies (the dry run), 16
of 60 decision cells were left unspecified. Under a table with a default, each would be decided by a fallback nobody
chose.

## 5. The Good–Turing estimate: its assumptions, and what it can be used for
[Good 1953](https://doi.org/10.2307/2333344) (not read in full) estimates the probability that the next draw, from the
same population sampled at random, is of a kind not yet seen. Checked against the ambiguity log (42 ambiguities, 10
policies):

| Assumption | Holds here? | Evidence |
|---|---|---|
| Draws independent | not contradicted, weakly tested | kinds repeat within documents 4 times, against 4.66 expected under random allocation (as many or more in 76% of 10,000 allocations) |
| A random sample from one population | **no** | the ten policies were chosen because they were findable and readable; nothing makes them a sample of all policies |
| The same population for the next draw | **unknown** | the next document may come from another kind of institution |
| Kinds fixed before sampling | **no** | the kinds were named after reading the ambiguities, by one person (me) |
| Enough data | **no** | 42 items; only one kind seen twice, so Chao1 is unstable |

**What the labelling does to the estimate:**
- With the 20 kinds as labelled, the estimate is 0.333.
- With 8 coarser kinds, fixed before computing, it is 0.024.
- Leaving one document out, the coarse-scheme estimate averaged 0.032 against 0.020 actually new. Per document, the
  actual share ranged from 0 to 0.20.

**The interval method fails here.** A document bootstrap gave a 95% interval of 0.022 to 0.279 for the fine scheme,
which excludes the estimate itself: resampling with replacement duplicates documents and turns singletons into
repeats. Leaving one document out (estimates 0.316 to 0.405, fine scheme) is the honest spread.

**Conclusion.** The estimate is exploratory, not a calibrated probability of future novelty. It shows that the
representation is incomplete, but mostly measures how finely the labeller cut the categories. Any use in the product
would need:
- categories fixed in advance;
- a sampling frame for the documents;
- the estimate reported with the scheme it depends on.

## 6. The tests of the principles
- **Principle 1** fails in the gate today. A finding by a party without standing is labelled "may not establish it"
  and isn't passed on. The decision is right to wait; the framing and the lost evidence are the defects.
- **Principle 2** holds for unrepresented values since 9b1c17f. It does not hold for defaults that may not have been
  authorized (section 4).
- **Principle 3** holds at the level of the append-only record. It has no status in decisions: there is no "true but
  not recognized" state that a certificate could show.

## Done today, locally (nothing pushed)
- **9b1c17f:** stop certifying unrepresented answers; ask_check.py re-derives it.
- **e496cfc:**
  - amendments to the withdrawn kinds and asking preregistrations, with the full pin history and byte-identical
    cases and answers;
  - the date-bound test given a frozen clock.

**Not done:** an epistemic layer, default authorization, and routing findings with their evidence. Each is a mechanism
change, for your decision.
