# Novelty assessment of the Tier A closure-caching mathematics, and the review packet (working note, 2026-12-25; published openly 2026-12-26)

Michele Joseph (contradish research). Companion to `CONTRIBUTIONS.md`.

- **This file changes no result.** It records what was searched, what the closest prior art is for each Tier A result, where rediscovery is a real risk, and what a human reviewer must check.
- **Coverage.** The searches below used web search, Crossref, arXiv and the literature connectors available in this session. MathSciNet, zbMATH and DBLP full queries were **not** run, because they need access we do not have here. A human search there is the remaining step before submission (§4).
- **Prior-art verdicts** are of three kinds:
  - **known**: the result or its special case is in the literature;
  - **adjacent**: a neighbouring model exists, but the result is not in it;
  - **none found**: no source was found. That is not proof of novelty.

## 1. Search log

| Area | Queries (abridged) | Closest sources found |
|---|---|---|
| Span-hit and subspace caching | "online caching vector subspace span request served", "subspace caching competitive", "matroid caching" | Buchbinder, Chen, Naor, *Competitive Algorithms for Restricted Caching and Matroid Caching*, ESA 2014, [10.1007/978-3-662-44777-2_18](https://doi.org/10.1007/978-3-662-44777-2_18); similarity caching (Chierichetti, Kumar, Vassilvitskii, PODS 2009) |
| q-analogues of paging | "q-analogue of paging problem competitive analysis projective geometry" | Only coding-theory q-analogues (Etzion, [arXiv 1305.6126](https://arxiv.org/abs/1305.6126)); none on paging |
| Randomized paging | the H_k results | Fiat, Karp, Luby, McGeoch, Sleator, Young, [10.1016/0196-6774(91)90041-V](https://doi.org/10.1016/0196-6774(91)90041-V); McGeoch, Sleator, [10.1007/BF01759073](https://doi.org/10.1007/BF01759073) |
| Generalized and heterogeneous caching | "heterogeneous cache slots", "laminar" | Chrobak et al., STACS 2023, [10.4230/LIPIcs.STACS.2023.23](https://doi.org/10.4230/LIPIcs.STACS.2023.23); Bansal, Buchbinder, Naor, weighted paging, [10.1109/focs.2007.43](https://doi.org/10.1109/focs.2007.43) |
| Metrical service systems | "metrical service systems" | Chiplunkar, Vishwanathan, [10.1007/s00453-014-9903-7](https://doi.org/10.1007/s00453-014-9903-7) |
| Multi-level caching, inclusion, stack algorithms | "multi-level caching offline optimal inclusion property" | Mattson, Gecsei, Slutz, Traiger 1970, [10.1147/sj.92.0078](https://doi.org/10.1147/sj.92.0078); Belady 1966, [10.1147/sj.52.0078](https://doi.org/10.1147/sj.52.0078); Gill, FAST 2008; Bansal, Naor, Talmon, SPAA 2021, [10.1145/3409964.3461801](https://doi.org/10.1145/3409964.3461801) |
| Dependency and structured caches | "tree caching", "non-linear paging", "multistage matroid" | Bienkowski et al., [arXiv 1602.08563](https://arxiv.org/abs/1602.08563); Doron-Arad, Naor, [arXiv 2404.13334](https://arxiv.org/abs/2404.13334); Gupta, Talwar, Wieder, [arXiv 1404.3768](https://arxiv.org/abs/1404.3768) |
| Predictions | learning-augmented caching | Lykouris, Vassilvitskii, J. ACM 2021, [10.1145/3447579](https://doi.org/10.1145/3447579) (DOI read from the paper's own page; Crossref did not answer); Rohatgi, [arXiv 1910.12172](https://arxiv.org/abs/1910.12172) |
| Lattice theory | valuations, modularity | Birkhoff, *Lattice Theory*, [10.1090/coll/025](https://doi.org/10.1090/coll/025); Shannon, [10.1109/TIT.1953.1188572](https://doi.org/10.1109/TIT.1953.1188572) |

Most of these sources were read at abstract or record level only. Mattson et al., Gill, and Buchbinder, Chen and Naor are the ones a reviewer should open in full first.

## 2. Tier A, result by result

### A1. H_m^{(q)} on PG(m, q), and the unified incidence theorem (`exact-ratio/PAPER.md`; `geometry/PROOFS.md` C1)

- **Known.** The q = 1 endpoint: the H_m ratio for paging (Fiat et al.; McGeoch and Sleator).
- **Adjacent.**
  - Matroid caching (cache independent, hit is membership).
  - Similarity caching (a request served by a nearby cached item).
  - Restricted and heterogeneous caching.
- **None found.** Caching where a request is served when it lies in the span of the cache, at any q; the q-harmonic value; the incidence theorem with paging and projective geometries as endpoints.
- **Rediscovery risk: low to moderate.**
  - q-harmonic sums appear elsewhere in q-combinatorics. A referee should check whether the extremal adversary has appeared as a covering or design argument in finite geometry.
  - The randomized lower-bound technique is Yao's principle, which is standard.

### A2. The clock race on modular matroids of rank m + 1 (`manuscript/MANUSCRIPT.md`)

- **Known (tools).** Races of exponential clocks and probabilities of finishing last are classical probability.
- **Adjacent.** Generalized and weighted caching hedges.
- **None found.** The rank m + 1 modular setting; the non-renewal segment structure; Theorem 8.8 (monotone hedge necessary and sufficient among span-respecting algorithms); the value 554/273 for PG(2,2) ⊕ point.
- **Rediscovery risk: low** for the caching results. **Moderate** for the probabilistic identities, which a probabilist should check against the order-statistics literature.

### A2′. The three-way tie inequality (`three-way-tie/`)

- **None found**, but this is an inequality about exponential clocks. It may be a special case of a known majorization or Schur-convexity result.
- Two referee reports call it correct. The **human expert review** required by `three-way-tie/` is still outstanding and is the first item of §3.

### A3. The modular stack theorem and Theorem P (`hierarchy/STACK_THEOREM.md`)

- **Known.** The Boolean, unit-cost case: Mattson et al. 1970 show that the optimal policy is a stack algorithm, so optimal contents at all capacities nest. **A3 must be presented as a generalization of Mattson et al.**, and the paper must cite them for the q = 1 case.
- **Adjacent.**
  - Multi-level exclusive caching (Gill 2008): a different model, where the offline optimum is called elusive.
  - Weighted multi-level paging (Bansal, Naor, Talmon): levels are page types.
  - Slot-laminar paging (Chrobak et al.).
  - For Theorem P: the prediction-error accounting of Lykouris and Vassilvitskii and of Rohatgi. A reviewer must check that Theorem P's η matches, or is stated relative to, their error measures.
- **None found.** The stack identity on modular matroids or projective geometries; any nested hierarchy with span-hit service.
- **Rediscovery risk: moderate** for the statement in modular lattices. It is natural once Mattson et al. is known. The gap could have been filled in a systems or lattice-theory paper that our searches did not reach.

### New this round (`coincidence/COINCIDENCE.md`)

- **Classical.** F1 and F2 (Birkhoff).
- **Probably known in some form.**
  - Lemma 2 (unit geodesics in modular lattices).
  - The weighted non-nesting of §5.1.
- **None found.** Theorem 1 as a condition; the q-dichotomy for rewriting; Proposition 6; Conjecture C.
- **Rediscovery risk.** Moderate for Theorem 1, which is a short reduction. Low for Proposition 6 and the rewriting dichotomy.

## 3. Review packet: what an independent human reviewer must check, in order

1. **A2′** (`three-way-tie/THREE_WAY_TIE.md` and both referee reports).
   - Lemma T and Theorem X, line by line.
   - Whether the inequality is a known majorization result.
   - Only after this review may `MANUSCRIPT.md` change.
2. **A3** (`hierarchy/STACK_THEOREM.md` §§1–12 and its referee report).
   - Lemma A and the steps (R), (ML), (Mono), (Sub).
   - The precise relation to Mattson et al.: does their proof already cover modular lattices under a different name?
   - Theorem P's error measure against Lykouris and Vassilvitskii.
3. **A1** (`exact-ratio/PAPER.md` with Appendix A).
   - The incidence theorem C1 at the non-Desarguesian endpoint.
   - The adversary's construction.
4. **`coincidence/COINCIDENCE.md`.**
   - The service-time convention.
   - The proof of Proposition 6 (case analysis on doubles).
   - Whether Theorem 1(ii)'s transfer of Theorem P is stated with the right units.

**Before any submission**, a human should run these queries in MathSciNet, zbMATH and DBLP:
- "subspace" with "caching" or "paging";
- "q-analog" with "online algorithm";
- "stack algorithm" with "lattice" or "matroid";
- "inclusion property" with "modular";
- "span" with "competitive ratio".

## 4. Packaging consequence

- The three-paper plan in `CONTRIBUTIONS.md` §4 stands.
- **Paper 3** (hierarchies) gains Theorem 1, Proposition 4 and Proposition 6 as its explanatory section. It must open with Mattson et al. as the q = 1 case.
