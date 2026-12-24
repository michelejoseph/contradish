# Frontier growth, possession and the dependence gap

CONFIDENTIAL. Local only. No paid calls; tier 1 untouched (the simulations ran in the cloud workspace, not on the Mac running the collection). Code: the `run` and `summ` functions in the analysis session (cells logged in its notebook); results `frontier_results.json` (7-layer world, 20 seeds), `frontier_big.json` (12-layer world, 12 seeds), `frontier_open_sensitivity.json`.

Labels: **[Formal]** proved inside the stated model. **[Synthetic]** observed in a simulation whose mechanisms I chose. **[Empirical]** from a published study (read in full unless marked). **[Hypothesis]** not established.

## 1. Independence is not self-sufficiency

* **Self-sufficient** for a capability: you can regenerate it with your own resources.
* **Independent** of a particular intelligence for a capability: you can regenerate it without that intelligence, possibly through other people or through external mechanisms. The mechanisms count only if they are reproducible (rebuildable without it), replaceable (another provider exists) or governed (its continued supply is not at its sole discretion).
* **Dependent on** X: every route to the capability passes through X.
* **A single point of control**: a capability with exactly one route, whoever holds it.

Relying on a library, a colleague or a tool is dependence on a *mechanism*. It becomes dependence on a *particular intelligence* only when every route runs through that intelligence. The model counts as independent anything held by a person or held in a reproducible mechanism ("documents"). It counts as not independent anything available only from the assistant.

## 2. The rate result [Formal]

Let U(t) be the capabilities usable at time t (by any route), and R(t) those independently reconstructible (held by someone, or in a reproducible mechanism, with their prerequisites reconstructible too). The dependence gap is G = U − R. Each period:

ΔG = c − a_p − a_x − ℓ,

where c is newly usable capability, a_p is new personal assimilation, a_x is new externalisation into reproducible mechanisms, and ℓ is what is forgotten. Two facts follow.

1. **Possession has a ceiling.** With N people, each holding at most H units, and a generator (abstraction) covering at most M capabilities, personally held capability is at most N·H·M. So once the frontier exceeds that, a_p tends to 0 and personal possession cannot track an unbounded frontier. **Self-sufficiency on a growing frontier is impossible**, for any finite population and any fixed compression.
2. **Independence can track it, but only through externalisation or growing compression.** The gap stays bounded only if, in the long run, a_x (plus any growth in M, meaning compression that covers more per unit held) keeps pace with c. Otherwise the gap grows without bound.

This is an accounting identity plus a capacity bound. It is not deep, but it moves the question to the right place. Whether a persistent gap appears is not settled by how capable the assistant is or how hard people work. It is settled by whether externalisation into reproducible form, or compression, keeps pace with creation. The models in economics and cultural evolution that share this structure are discussed in section 6.

## 3. The model [Synthetic]

There are 7 or 12 layers of capability families, 4 families per layer and 5 capabilities per family. Each family above the base needs two families from the layer below. About 25% of families above layer 1 are **unfamiliar**: the assistant cannot represent, supply or teach them. Each family has a **generator** (an abstraction). Holding it covers all the family's discovered capabilities as one unit and doubles discovery in that family. Generators must themselves be discovered, either by someone holding two or more of the family's capabilities, or, at a fraction ρ of that rate, by someone who can merely use them.

There are 10 people per generation, each with a capacity of H = 8 units. Each period a person consolidates with probability κ (learns something already usable, or documents something they hold) or explores (discovers a capability whose prerequisite families are usable *by any route*, or looks for a generator). Each generation overlaps with the previous one, which teaches it. A capability nobody can provide at turnover is forgotten.

Assistant policies:
* **none**
* **outputs**: supplies every representable capability; teaches nothing
* **generators**: teaches abstractions and capabilities; supplies no outputs
* **mix**: both
* **open**: supplies outputs, each of which becomes a reproducible mechanism with probability q per period

The assistant also discovers capabilities on its own (rate pA, about the whole population's rate at the default). It can be removed for good at a chosen generation.

**Built in, and decisive where noted:**
* Discovery needs only *access* to prerequisites, so discovery without possession is allowed by design.
* Reproducible mechanisms have no capacity limit and always count as independent. This drives the open policy's results.
* People's behaviour (κ, discovery rates) is the same under every policy, and assistance never changes their discovery parameters except through held generators. So a lasting change in people's discovery *rate* was largely ruled out in advance.
* Foundations stay in use because everything above needs them.
* Both worlds saturate (140 and 240 capabilities). The last generations of runs that reach the ceiling understate the gap, and I read growth from the generations before saturation.

## 4. Results

### 4.1 Creation outruns possession (question 1) [Synthetic]

12-layer world, κ = 0.4, assistant kept, gap by generation 0 to 9:

| Policy | New capabilities per generation | Gap, generations 0 to 9 | Final reconstructible / usable | Frontier depth |
|---|---|---|---|---|
| none | 9 to 12 | 0.4 → 4.2 | 81 / 85 | 6.1 |
| outputs | 17 to 24 | 14 → 101 | 99 / 201 | 10.8 |
| generators | 19 to 24 | 0.3 → 5.3 | 98 / 103 | 6.8 |
| mix | 16 to 25 | 7.7 → 67 (then 37 as the world saturates) | 177 / 214 | 11 |
| open (q = 0.02) | 20 to 23 | 9 → 27 → 17.5 | 192 / 210 | 11 |

Under outputs, creation ran at roughly twice to four times the rate of assimilation each generation (for example 22.8 created and 7.0 assimilated in generation 4), and the gap grew nearly linearly. That is the growing-frontier result in its general form. Discovery without possession is then the same phenomenon seen from the frontier, not a separate one. The frontier advances on access while possession lags at a capped rate, and the difference *is* the dependence gap. The two findings you singled out have one cause.

### 4.2 Externalisation decides whether the gap is bounded [Synthetic]

The open policy at different rates of turning outputs into reproducible mechanisms (12 layers, κ = 0.4, final gap; trajectory over generations 0 to 9):

| q | Gap trajectory | Final reconstructible | Frontier path that depends on the assistant |
|---|---|---|---|
| 0 | 13 → 113, growing | 92.5 | 100% |
| 0.002 | 11 → 39 → 48, levelling off | 156.5 | 61% |
| 0.005 | 11 → 51 → 30, levelling off | 177.9 | 32% |
| 0.02 | 9 → 27 → 17.5, bounded | 192.1 | 0% |

Frontier depth was 11 in every case. This is the rate result made concrete. The gap is bounded once externalisation keeps up, and the frontier is not slowed. But it rests on the built-in assumption that reproducible mechanisms are free to hold and always count as independent. In reality the content of the question is whether a mechanism can actually be rebuilt without its creator.

### 4.3 Can the gap be closed without slowing the frontier? (question 8) [Synthetic]

* **Through personal possession: no.** The generators policy kept the gap near zero but held the frontier at depth 6.8, against 10.8 to 11 for policies that supply outputs. In the no-assistant world, raising κ closed the gap (23 at κ = 0.1, 0 at κ = 0.7) and cut the frontier (capabilities 72 to 53; depth 5.8 to 3.35).
* **Through mixed supply and teaching: only while the frontier is not growing.** In the 7-layer world, mix at κ = 0.4 reached gap 0 with the full frontier, but only after the world saturated. In the 12-layer world its gap grew to 85 before saturation.
* **Through externalisation: yes, in this model.** At q = 0.02 the gap stayed between 9 and 27 at full frontier speed. At κ = 0.25 the result was similar (gap 0.2 at the end of the 7-layer run).

### 4.4 Removing the original intelligence (question 3) [Synthetic]

12-layer world, assistant removed at generation 5, final generation:

| Policy before removal | Usable | Reconstructible | New capabilities per generation after removal |
|---|---|---|---|
| never had one | 85 | 81 | 8.7 to 12 |
| outputs | 112 | 89 | 8.6 to 10.8 |
| generators | 92 | 86 | 8.8 to 11.1 |
| mix | 121 | 113 | 8.3 to 10.5 |
| open, q = 0.02 | 128 | 120 | 8.4 to 10.3 |
| open, q = 0.005 | n/r | 109 | n/r |

n/r: not recorded in that run.

* **Use:** every assisted population kept more usable capability than one that never had an assistant.
* **Reconstruct:** at removal, the outputs population's gap fell from 66.9 to 25.4 in one generation, almost entirely by forgetting rather than learning (9.7 assimilated that generation).
* **Teach:** teaching carried what was held (about 40 to 65 acquisitions from teachers per generation, similar across policies).
* **Modify and extend:** after removal, every population discovered at the same rate as one that never had an assistant.

**The assistant's legacy was a level, not a rate.** That is partly built in (third assumption above), so it is a negative result about this model, not about the world.

### 4.5 Foundations (question 4) [Synthetic, negative]

I did not reproduce "more sophisticated capabilities with less ability to reconstruct foundations." Foundation reconstructibility rose with depth in every condition. Even with capacity H = 4 under outputs, it went from 0.54 to 0.92 while the gap reached 65. In this model the dependence sits in the *middle* layers. Foundations are used constantly as prerequisites, so they stay practised. [Hypothesis] Foundations are lost only when abstractions let people use higher layers *without* touching the foundations: compiled tools that bypass their inputs. My generators do not bypass prerequisites. That is the next mechanism to add.

### 4.6 Specialisation vs dangerous dependency (question 5) [Synthetic]

Share of frontier capabilities whose ancestry includes a family with only one route (7-layer world, kept, κ = 0.4):

| Policy | Through a single human holder | Through the assistant only |
|---|---|---|
| none | 77% | 0% |
| outputs | 46% | 36% |
| mix | 0% | 0% |
| open | 0% | 0% |

Single points of control are normal even without AI: specialisation concentrates families in one holder. They were not what caused losses. Single human holders turn over one at a time and are replaced by teaching, whereas all assistant-only capabilities vanish together at removal. The distinction the model supports:

* **Productive specialisation:** few holders, but each capability is substitutable, in that another route exists or can be rebuilt (teachable, documented, or held by an independent provider).
* **Dangerous dependency:** routes that fail *together* because they share one provider, on a path the frontier needs. The danger is correlation of failure plus position on the frontier path, not how few people hold the capability.

Capacity changes which you get. At H = 4, 86% of the outputs frontier ran through the assistant alone; at H = 16, 21%.

### 4.7 Generators vs outputs, and assistant capability (question 6) [Synthetic]

After removal at generation 4 (7-layer world), total capabilities:

| Assistant discovery rate | outputs | generators | mix |
|---|---|---|---|
| 0.1 | 81.0 | 78.5 | 85.5 |
| 0.3 | 94.6 | 90.5 | 99.0 |
| 1.0 | 106.6 | **137.8** | 137.7 |

When the assistant is no more capable than the population, it makes little difference whether it supplies outputs or transfers generators. When it is far more capable, transferring generators wins by a wide margin: everything it found was held by people at removal. **The more capable the assistant, the more the mode of transfer matters.** That is the condition under which independently held generators compound faster than supplied outputs. But this compounding is in the stock carried forward. The rate stayed the same, per 4.4.

### 4.8 Compression and unfamiliar representations (questions 2 and 7) [Synthetic]

* **Can an abstraction make a whole family independently attainable?** Here, yes, by construction: one generator covers a family. Whether abstractions *help* depends on ρ, the rate at which they can be found by mere access relative to possession. With ρ = 0 (they require possession), outputs left foundation reconstructibility at 0.69 and almost no generators known (1.0). Generators then matched or beat outputs after removal (84.2 vs 82.7). With ρ = 1, outputs beat generators (104.7 vs 90.2). This parameter is unknown, and the comparison turns on it.
* **Without abstractions at all**, the three policies converged after removal (83 to 85), and the no-assistant population did slightly better without them (84.6 vs 76.7). It reconstructed less of its foundations (0.72 vs 0.89). Compression traded frontier for assimilation. It did not accelerate both.
* **Unfamiliar families.** Assistance multiplied discovery of capabilities the assistant could not represent:
  * 12-layer world, κ = 0.25: 30.8 under outputs and 34.3 under mix, against 12.1 without an assistant.
  * After removal: 14.0 to 14.5 for outputs and open, against 10.3 without.
  * It did so through *access* to prerequisites. Transferring abstractions did not do it: generators reached 17.4. Making held abstractions boost discovery in dependent families (×1.5) did not raise unfamiliar discoveries (10.9 vs 11.3).
* **New abstractions neither party represented** (unfamiliar generators): 3.9 under outputs and 5.0 under mix, against 2.2 without. Under outputs this fell to 0.05 when ρ = 0.
* So the specific claim that *transferring an abstraction* expands a successor's capacity to discover the unrepresented was **not supported** here. Expanded access did that. Its durability depended on whether what was found could be held.

## 5. When dependence constrains future intelligence

From the model, dependence on an intelligence becomes a constraint, rather than an efficient division of labour, when all four of these hold:

1. **It sits on the frontier path:** later capabilities need it.
2. **Its routes fail together:** one provider, so withdrawal, failure or capture removes them all at once.
3. **It is not externalised at the rate it is created:** a_x below c, so the gap grows.
4. **Rebuilding it needs the provider:** it is not reproducible, replaceable or governed.

Drop any one and the model shows dependence that costs nothing or pays:
* outputs while the assistant stays;
* single human specialists who are replaced by teaching;
* open mechanisms at frontier speed;
* outputs from a weak assistant, where the transfer mode barely matters.

Dependence was never harmful merely for being dependence. Every assisted population ended ahead of the unassisted one, removal included.

## 6. Prior art

Read in full via a fetch tool's account of the full text: Jones 2008/2009, Review of Economic Studies (NBER version); Kline and Boyd 2010.

Abstract only: Derex, Bonnefon, Boyd and Mesoudi 2019.

Matched in OpenAlex but not read: Cohen and Levinthal 1990; Mesoudi 2011 (fetch rate-limited twice); Muthukrishna and Henrich 2016; Becker and Murphy 1992; Teece 1977; Baldwin and Clark 2000; von Hippel 1994; Sparrow, Liu and Wegner 2011. Plus those from the previous note.

* **Burden of knowledge (Jones).** Innovators must be educated up to the frontier. As knowledge grows that costs more, and they respond by educating longer or narrowing into teams. In US patents, team size rose about 17% per decade and age at first invention about 0.6 years per decade. The paper's relief is simplification by new ideas or better transmission between generations. This is the same ceiling as section 2, for individuals. Its relief is my growth of M (compression) and a better a_p. Jones does not frame the issue as dependence on a provider, and does not have externalisation into reproducible mechanisms as a third route.
* **Population size and tool complexity (Kline and Boyd).** Population size predicted the number of tool types (β = 0.805, p = 0.005, n = 10) and their complexity. That is evidence that collective holding capacity (my N·H) limits what is retained. It supports the ceiling, not the dependence claims.
* **Causal understanding not necessary (Derex et al., abstract only).** Artefacts improved across generations without participants building multidimensional causal theories, and passing on theories did not speed improvement. That is direct evidence for discovery and improvement without possession of the generator. It also shows my ρ is not a technicality: in at least one setting, improvement did not need understanding. They also report that inaccurate theories constrained exploration, which bears on influence (question 6 of the previous note).
* **Absorptive capacity (Cohen and Levinthal, not read).** A firm's prior related knowledge determines how far it can assimilate external knowledge. That is my a_p with prerequisites. The idea that assimilation depends on held prerequisites is theirs.
* **Acquisition costs (Mesoudi 2011, not read).** As far as I know it models exactly a lifetime learning budget limiting cumulative culture. It is the closest prior art to section 2, and must be read before any novelty claim about the ceiling.
* **Division of labour (Becker and Murphy), modularity (Baldwin and Clark), sticky information (von Hippel), transfer cost (Teece), offloading (Sparrow et al.)** are not read. They cover specialisation's efficiency, the value of interfaces that make modules substitutable, and the cost of moving know-how. The distinction in 4.6 is very likely implicit in the modularity literature.

**Novelty, stated cautiously:**
* The ceiling and the dependence of assimilation on prerequisites are not new (Jones; Cohen and Levinthal; very likely Mesoudi).
* What may be new, pending the unread papers:
  * (a) separating dependence on a *particular intelligence* from reliance on mechanisms, and making boundedness of the gap turn on externalisation into reproducible form;
  * (b) the four-condition account of when dependence constrains, with correlated failure as the distinguishing feature;
  * (c) the finding that a more capable assistant makes the transfer mode matter more.
* All three are synthetic or definitional.

## 7. Falsifiable predictions

1. In a field adopting a capable assistant, the share of frontier work that cannot be reproduced without it should grow roughly in proportion to the difference between the rate of new usable methods and the rate at which they are documented in rebuildable form, not with the assistant's benchmark scores.
2. Communities whose assistant outputs come as open, rebuildable artefacts (code, derivations) should lose far less on an outage or withdrawal than communities receiving answers, at the same frontier speed.
3. Losses on withdrawal should concentrate in the middle of dependency chains, not in foundations, unless tools let people bypass the foundations entirely.
4. After a long assisted period and a withdrawal, discovery rates should return to roughly the unassisted rate while the level stays higher, unless assistance changed how people learn or explore, which my model did not represent.

## 8. Limits

The model is mine, and several of its favourable results follow from listed assumptions: free unlimited externalisation, fixed behaviour, discovery by access. It has no cost of rebuilding from documents, no bypassing abstractions, no adaptive assistant, no strategic provider, and no learned representations. Two worlds and 12 to 20 seeds per condition. Treat every number as showing what is possible under these assumptions, not as an estimate.
