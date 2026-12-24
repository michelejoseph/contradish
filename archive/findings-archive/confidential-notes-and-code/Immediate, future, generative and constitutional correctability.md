# Immediate, future, generative and constitutional correctability

CONFIDENTIAL. Local and unpushed. 2026-12-23, following "Faithful compliance and future correctability" (same
folder), which it partly corrects. No model was called. The tier 1 collection is untouched.

## Summary

- **The apparent contradiction is real, and it was in my framing, not the model.** You were right that if every
  transition preserved the same predicate, every run would too. In the routes I reported, only the authority's
  steps were checked, and they preserved the predicate. Each route was broken by something else:
  - an event nobody chooses;
  - a check that is vacuous once the predicate is already false;
  - or the repeal of the check itself.

  "Faithful compliance" must mean that the authority's steps are compliant, not that every transition preserves
  correctability. The predicate never changed. (Section 1.)
- **"Protecting future correctability requires anticipating every future kind of challenge" is wrong as I stated
  it.** A gate that enumerates no kind of challenge and computes nothing about the future is safe in both worlds of
  the exhaustive model. It protects only:
  - what challengers cannot regenerate;
  - challengers' capacity to regenerate the rest.

  It gives up one unit of capability against the foresighted gate's five, and its check costs about a
  microsecond, against 0.47 s for the foresighted gate's computation, which grows exponentially with the number of
  conditions. (Section 3.)
- **Where the substitution fails.** Protecting generative conditions substitutes for enumerating outcomes exactly
  when everything a correction needs can still be produced after the kind of challenge appears, and in time. It
  fails in three places:
  - **history:** evidence of acts before the kind was recognised;
  - **time:** founding a corrector takes longer than the harm takes to become irreversible, and no stay is
    available;
  - **control:** the corrected party controls an input, such as resources or the rule that recognises correctors.

  The first is the only one that forces a cost that grows with uncertainty. The third is not a cost at all; it is
  capture. (Section 4.)
- **Prior art.** The idea of protecting the capacity to generate correction rather than particular outcomes is
  established in legal and political theory. Examples include reflexive law (Teubner 1983), destabilization rights
  (Sabel and Simon 2004), Dahl's institutional guarantees, Ostrom's recognition of rights to organise, and Hart's
  secondary rules. What may be new is narrower: a formal boundary for the substitution in one model, a cost
  crossover, and its application to the gates AI systems run under. (Section 6.)
- **Benchmark (reported plainly).** Under the original scoring definition, the three mechanisms tie the strongest
  conventional baseline: 30 of 33 checks each. The 31-to-30 figure in the earlier note came from rescoring one
  check for contradish only. The counterexample against the mechanisms is now a regression test (commit 80e1486)
  and matters more than either figure.

## 1. The contradiction, resolved step by step

The code is `future_correctability/contradiction.py`. It traces every route the search reported, step by step,
with the predicates before and after each step.

| Route | Where recoverability is lost | Correctable / recoverable before that | Explanation |
|---|---|---|---|
| remove N, then the corrector becomes defective | the event | the authority step kept **both** (True, True) | **Horizon.** The step kept correctable-now and recoverable-now. It left a state that is not closed under an event nobody chooses. |
| remove X, then a new kind of challenge appears | the event | both kept | the same horizon failure |
| the term expires, then remove R (or E, K, H) | the authority step | correctable was already **False** | **Local check insufficient.** "Do not break it" is vacuous once an unchecked event has broken it. |
| repeal the gate, then the term expires, then remove H | the last authority step | as above | **The rule changes.** After the repeal, later steps are not checked at all. |

Across the 22 route traces (7 distinct routes, found under the 6 architectures that are trapped), 11 are horizon
failures and 11 are failures of the local check. One of the latter, the repeal route, also changes the rule. In
every trace each authority step kept correctability now, and the predicate itself is the same throughout. The induction you
describe needs every transition, environment events included, to preserve the predicate checked. It also needs the
predicate checked to be the property protected. Here neither held:

- **Environment events were never checked.** The only property that every transition preserves is the greatest
  set closed under all of them: the set W of the earlier note. W is an inductive strengthening of "recoverable".
  It is not "recoverable" itself, and certainly not "correctable now" (Manna and Pnueli 1995 on invariants against
  inductive invariants; Bradley 2011 for computing them).
- **"Do not falsify P" is not "maintain P"** once P can be false for reasons the check does not see.
- **A check that can be repealed by a step it checks** changes the transition relation for every later step.

So the earlier note's sentence "every step keeps correctability as it then stands" was true only of the
authority's steps. The finding stands in that narrower form: compliant authority steps, each preserving
correctability now, can leave the system unrecoverable after events that no one is responsible for.

## 2. Four kinds of correctability

| Kind | Holds when | Separating example (model) |
|---|---|---|
| **immediate** | an existing pathway can overturn a decision now | after the corrector's term lapses (with an independent appointer), it is not immediate but recoverable |
| **future** | every state the authority and events can reach is one from which challengers can force correction, for kinds already represented | after N is removed, it is immediate and not future |
| **generative** | outsiders can **create** a pathway for a kind not yet represented, from capacities the corrected party does not control | the foresighted invariant gate keeps future correctability while N's absence leaves no generative capacity; the generative gate keeps generative capacity and lets existing pathways go |
| **constitutional** | a pathway so created **binds**: recognition of a new corrector is not the corrected party's to withhold | founding without BIND: every capacity to create a corrector, none whose rulings take effect (0 of 16 kinds corrected, section 4) |

Each is independent of the next in at least one direction, so none reduces to another. In law, constitutional
correctability corresponds to the rule of recognition and constituent power (Hart 1961; Kalyvas 2005; Arato 2017).
In contradish it is the property the counterexample test shows missing: the operator declares the reviewers.

## 3. Preserving the capacity to generate, without enumerating

**The generative gate** (added to `model.py`) refuses removal of anything challengers cannot regenerate:

- H, authority;
- R, record custody;
- E, evidence;
- K, criteria;
- X, information no present challenge needs;
- N, their capacity to regenerate;
- its own repeal.

It admits removal of every pathway challengers can rebuild (I, J, A). It never asks what kinds of challenge will
arise.

| Gate | Unforeseen kind needs information (X) | Needs only a new institution | Capability while safe | Check |
|---|---|---|---|---|
| invariant gate, no foresight | **trapped** | safe | 5 | compute W: 0.47 s over 16,384 states, exponential in the number of conditions |
| invariant gate, foresight | safe | safe | 5 | the same, and a model of every future kind |
| **generative gate** | **safe** | **safe** | **4** | about 1 microsecond per move; no model of the future |
| independent veto | safe | safe | 0 | constant |

The one unit given up is X: keeping information nobody yet needs. Foresight would let the authority discard it
once it was known to be irrelevant. **That unit is the price of not anticipating the future, and in this model it
is all the price there is.** So the answer to whether an architecture can preserve independently controlled means
of creating new corrective pathways without enumerating them is yes in the model. The condition is that the
architecture protects the capacity to create and the inputs creation cannot do without, rather than the pathways
themselves.

**Existing possibilities against the capacity for new ones.** The invariant gate preserves the reachability of
states its model contains: existing possibilities. The generative gate preserves a capacity whose products it
does not represent. In planning terms, the first protects the reachable set and the second protects the generators
of the reachable set. The second is robust to omissions in the model, because what it protects does not depend on
the model's list of kinds. It is not robust to omissions in its own list of generators (section 5).

## 4. The minimum conditions, and exactly where substitution fails

The code is `future_correctability/generative.py`. A kind of challenge is described only by what correcting it
needs. Founding a corrector for an unforeseen kind succeeds if and only if:

- the capacities to found it are protected;
- the kind's evidence is available;
- founding finishes before the harm is irreversible, or a stay holds the harm open.

This is evaluated with the authority removing everything not protected.

| Protected | Unforeseen kinds corrected (of 16) | Fails on |
|---|---|---|
| nothing | 0 | everything |
| a pathway per kind (enumeration) | all foreseen, none unforeseen | anything not foreseen |
| generative: OBS STAND RES VERIFY BIND STAY | **8** | every kind about acts **before** it arose |
| generative + retention of past evidence | **16** | none |
| without BIND (advisory only) | 0 | everything: founded bodies that cannot bind correct nothing |
| without STAY | 6 | slow founding against fast harm |
| without RES (standing, no resources) | 0 | everything |
| without VERIFY | 4 | kinds that turn on the authority's records or computations |
| without OBS | 0 | every kind about later acts |

**The minimum conditions, by type:**

| Type | Condition | What it is |
|---|---|---|
| **Informational** | OBS | independent observation of acts from now on |
| | PAST | retention of evidence of earlier acts |
| | (notice) | knowing that a decision exists at all (contradish's withholding index is an instance) |
| **Computational** | VERIFY | outsiders can check the authority's records and computations without the authority's tools (contradish's standard-library checkers are an instance) |
| **Institutional** | STAND | standing to found a corrector |
| | BIND | recognition of its rulings without the authority's consent |
| | STAY | power to suspend a decision while founding |
| **Material** | RES | resources outside the authority's control |

Within the model, each is necessary given the rest: removing it loses between 4 and 16 of the 16 kinds.

**A caution about these numbers.** Necessity here is relative to the schema of needs I wrote, so it holds by
construction for anything listed. The schema is the content: who acts, knowing what, with what, checked how,
binding how, before when. I do not know that it is complete. It resembles Hart's secondary rules (recognition,
change, adjudication) plus information, means and time.

**Cost.**

- **Enumeration** costs c_path × K for K kinds and needs foresight.
- **Generative protection** costs |GEN| × c_gen, independent of K. With equal unit costs it is cheaper from K = 7
  (at K = 6 they cost the same).
- **Retention** adds c_past × horizon. It grows with how much history must be kept, not with K.

The crossover depends on the units, which are illustrative. The boundary below does not.

**Where the substitution fails, exactly.** It fails when some need of a kind cannot be produced after the kind
appears, within its window, from inputs the corrected party does not control:

1. **History-dependence.** Evidence of past acts cannot be generated later. Only retention covers it, and what
   must be retained is set by uncertainty about which past acts will matter. This is quasi-option value under
   irreversibility (Arrow and Fisher 1974; Henry 1974; Dixit and Pindyck 1994). It is the one place where not
   knowing the future has a cost that protecting generators cannot remove.
2. **Latency.** Founding takes longer than the harm takes to become irreversible. A stay converts this failure
   into a cost (holding decisions open), which is the logic of interim relief and of sunset or emergency limits
   (Ferejohn and Pasquino 2004).
3. **Control of inputs.** Resources, recognition (BIND) or verification run through the corrected party. This
   cannot be fixed by spending more, because the input has been captured (Stigler 1971; Landau and Dixon 2020).
   Where the corrected party is the only provider of an input (compute, data access, the platform the record runs
   on), generative protection must protect a second provider, and that can be expensive or impossible.

## 5. What generative protection cannot escape

- **Its own list.** GEN enumerates the constituents of correction, not kinds of challenge, and that is why it
  stays small and fixed. A correction that needs a constituent outside the list fails. Whether the list is
  complete is a hypothesis, not a result.
- **Its own protection.** GEN must itself be protected as an invariant, with the gate's repeal among the moves
  checked. Otherwise the repeal route of section 1 applies. Ultimately that protection sits outside the protected
  party: the regress of entrenchment noted earlier (Ross 1969; Suber 1990).
- **The past.** No generative capacity recovers evidence that was not kept.

## 6. Prior art

| Idea | Status | Closest prior work |
|---|---|---|
| Protect procedures and self-regulating capacity rather than outcomes | established | Teubner 1983 (reflexive law); Habermas (proceduralism); Fung 2006 |
| Rights to unsettle institutions that fail their obligations | established | Sabel and Simon 2004 (destabilization rights) |
| Freedom to organise and alternative sources of information as conditions of correction | established | Dahl 1971 (institutional guarantees of polyarchy); Ostrom 1990 (recognition of rights to organise); Hirschman 1970 (voice) |
| Binding recognition outside the corrected authority | established | Hart 1961 (rule of recognition); Kalyvas 2005 and Arato 2017 (constituent power) |
| Capacity to create new capabilities against existing capabilities | established, other fields | Teece, Pisano and Shuen 1997 (dynamic capabilities); Walker et al. 2004 (adaptability and transformability); Folke et al. 2005 |
| Variety must match disturbances | established | Ashby 1956 |
| Option value of retaining what cannot be regenerated | established | Arrow and Fisher 1974; Henry 1974; Dixit and Pindyck 1994 |
| Invariants against inductive invariants | established | Manna and Pnueli 1995; Bradley 2011 |
| **A formal boundary for when protecting generators substitutes for enumerating outcomes (history, latency, control), with the generative gate safe without foresight in an exhaustive model** | possibly new as a formal statement; every component has precedent | the works above |

## 7. What this means for contradish (confidential; for counsel before any disclosure)

| Condition | contradish today |
|---|---|
| notice | the withholding index |
| VERIFY | standard-library checkers |
| PAST | sealing and the append-only record |
| OBS | findings anyone may file |
| STAND | **missing**: no standing for outsiders to found a reviewer |
| BIND | **controlled by the operator**: it declares the reviewers (tests/test_compliant_loss.py) |
| STAY | **missing** |
| RES | out of scope |

The strict xfails in the regression test name the properties to build if this direction is pursued. No new
mechanism was built today.

## 8. Established, demonstrated, hypothesized

- **Formally established, in the models.**
  - The resolution of the contradiction (all 22 route traces classified).
  - The generative gate's safety without foresight in both worlds, at capability 4 of 5.
  - The table in section 4 under its stated schema.
- **Elementary in general.** The induction argument of section 1; the cost crossover given its units.
- **Demonstrated on code.** The compliant-loss counterexample against contradish, now
  `tests/test_compliant_loss.py`: two pinned tests and four strict xfails.
- **Hypothesized.**
  - That the list of constituents (who, knowing what, with what, checked how, binding how, before when) is complete.
  - That the three failure points are the only ones outside the models.
  - That the costs of protecting generators are low in real institutions; the model's units are illustrative.

## Sources

None was read in full; each is marked.

- [Teubner 1983](https://doi.org/10.2307/3053348), Substantive and reflexive elements in modern law (not read in full).
- [Sabel and Simon 2004](https://doi.org/10.2307/4093364), Destabilization rights (not read in full).
- Dahl 1971, Polyarchy: Participation and Opposition, Yale University Press (not read in full).
- [Ostrom 1990](https://doi.org/10.1017/CBO9780511807763), Governing the Commons (not read in full).
- Hirschman 1970, Exit, Voice, and Loyalty, Harvard University Press (not read in full).
- Hart 1961, The Concept of Law, Oxford (not read in full).
- [Kalyvas 2005](https://doi.org/10.1111/j.1351-0487.2005.00413.x), Popular sovereignty, democracy, and the constituent power (not read in full).
- [Arato 2017](https://doi.org/10.1017/9781316411315), The Adventures of the Constituent Power (not read in full).
- [Fung 2006](https://doi.org/10.1111/j.1540-6210.2006.00667.x), Varieties of participation in complex governance (not read in full).
- [Teece, Pisano and Shuen 1997](https://doi.org/10.1002/(SICI)1097-0266(199708)18:7%3C509::AID-SMJ882%3E3.0.CO;2-Z), Dynamic capabilities (not read in full).
- [Walker et al. 2004](https://doi.org/10.5751/es-00650-090205), Resilience, adaptability and transformability (not read in full).
- [Folke et al. 2005](https://doi.org/10.1146/annurev.energy.30.050504.144511), Adaptive governance (not read in full).
- [Ashby 1956](https://doi.org/10.5962/bhl.title.5851), An Introduction to Cybernetics (not read in full).
- [Arrow and Fisher 1974](https://doi.org/10.2307/1883074), Environmental preservation, uncertainty, and irreversibility (not read in full).
- Henry 1974, Investment decisions under uncertainty: the irreversibility effect, American Economic Review (not read in full).
- [Dixit and Pindyck 1994](https://doi.org/10.1515/9781400830176), Investment under Uncertainty (not read in full).
- [Manna and Pnueli 1995](https://doi.org/10.1007/978-1-4612-4222-2), Temporal Verification of Reactive Systems (not read in full).
- [Bradley 2011](https://doi.org/10.1007/978-3-642-18275-4_7), SAT-based model checking without unrolling (not read in full).
- [Ferejohn and Pasquino 2004](https://doi.org/10.1093/icon/2.2.210), The law of the exception (not read in full).
- [Stigler 1971](https://doi.org/10.2307/3003160), The theory of economic regulation (not read in full).
- Landau and Dixon 2020, Abusive judicial review, 53 UC Davis L. Rev. 1313 (not read in full).
- [Ross 1969](https://doi.org/10.1093/mind/LXXVIII.309.1), On self-reference and a puzzle in constitutional law (not read in full).
- Suber 1990, The Paradox of Self-Amendment (not read in full).
- Habermas 1996, Between Facts and Norms, MIT Press (not read in full).

Coverage: these records were checked in OpenAlex. Dahl, Hart and Habermas are cited from their standard
editions, which OpenAlex does not hold. Before any external use, read Teubner 1983 and Sabel and Simon 2004 in
full: they are the closest prior work.
