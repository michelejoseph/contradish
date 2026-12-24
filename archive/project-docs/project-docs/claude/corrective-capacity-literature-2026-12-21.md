# Corrective capacity: what is already known

2026-12-21. Read before claiming novelty for the successive-revision study.

## Result

Most of the parts are established. That two agents with the same beliefs can be unequally able to revise them has been a theme of belief-revision theory since the 1990s. That dispersed evidence can support conclusions no member can reach alone is the starting point of distributed-knowledge logic and of the hidden-profile experiments. That order and early events can lock a process in is the core of path-dependence theory. What this search did not find is a measurement of which corrections remain reachable, as a set, from memories that an intelligent system rewrote for itself, with present belief held equal, or a test of whether separately rewritten memories restore each other's losses.

## Foundations

### Belief revision

Present beliefs do not determine future revisions. Darwiche and Pearl argued that revision may depend on elements of an epistemic state that a set of beliefs does not capture ([Darwiche Pearl 1997](https://doi.org/10.1016/S0004-3702%2896%2900038-0) (not read in full)). A later analysis gives a direct example: two states with the same knowledge base, revised by the same two inputs, end in different beliefs because they ordered the remaining possibilities differently ([Booth Meyer 2006](https://doi.org/10.1613/jair.1874)). This is the closest precedent for "identical present beliefs, different corrective capacity", and any paper must start from it. The difference is the mechanism. There, agents differ in how they rank possibilities; here, in which evidence still exists. Ranking can be changed by reasoning, and missing evidence cannot.

Changing one's mind because one was wrong and because the world changed are separate operations with separate rules ([Katsuno Mendelzon 1992](https://doi.org/10.1017/CBO9780511526664.007) (not read in full)). Combining several belief bases under constraints also has its own axioms ([Konieczny Pino Pérez 2002](https://doi.org/10.1093/logcom/12.5.773) (not read in full)); merging beliefs is not merging evidence.

### Sufficient statistics

A summary can lose nothing, but only relative to a stated question. Fisher's sufficient statistic keeps everything the data say about a parameter within an assumed model ([Fisher 1922](https://doi.org/10.1098/rsta.1922.0009) (not read in full)), and summaries of fixed size exist only for a restricted class of models under regularity conditions ([Koopman 1936](https://doi.org/10.1090/S0002-9947-1936-1501854-3) (not read in full)). Blackwell's comparison asks for more, that one source serve every decision problem at least as well as another, and many pairs of sources cannot be ranked that way ([Blackwell 1953](https://doi.org/10.1214/aoms/1177729032) (not read in full)). This supports treating corrective capacity as a set: two memories can each hold what the other lacks. It also limits novelty, since "sufficient for the present model, insufficient for the next one" follows from the definition.

Whether separately made summaries can be combined is an established question in databases. A summary is mergeable when two of them yield a valid summary of the joined data at bounded size, in any merge order; random samples and linear sketches qualify, while some quantile summaries are only known to merge one way ([Agarwal et al. 2013](https://doi.org/10.1145/2500128)). Those results concern different data summarized by a fixed algorithm. The case here is the same data summarized by a system whose view of what matters has changed.

## Groups and histories

### Path dependence

Success can entrench an inferior practice, which organizational research calls a competency trap ([Levitt March 1988](https://doi.org/10.1146/annurev.so.14.080188.001535) (not read in full)); refining what works tends to crowd out exploration ([March 1991](https://doi.org/10.1287/orsc.2.1.71) (not read in full)); and small early events can lock in one of several technologies ([Arthur 1989](https://doi.org/10.2307/2234208) (not read in full)). Critics of the wider literature object that "history matters" is often used loosely. The term should therefore be defined narrowly here: with present belief, present performance and memory size equal, the set of reachable corrections differs by history.

### Distributed knowledge

A group can know jointly what no member knows ([Halpern Moses 1990](https://doi.org/10.1145/79147.79161) (not read in full)). Diversity helps under conditions, not always. In Zollman's simulations sparser networks converge more often on the better method, because they keep options open longer, and too much persistence prevents convergence ([Zollman 2009](https://doi.org/10.1007/s10670-009-9194-6)). The claim that diverse groups beat groups of the ablest ([Hong Page 2004](https://doi.org/10.1073/pnas.0403723101) (not read in full)) was found to reverse on smoother problem landscapes ([Grim et al. 2019](https://doi.org/10.1086/701070) (not read in full)). "Collectively more capable" is therefore a claim to be tested with a fair comparison and not assumed.

Holding the evidence between them does not mean a group will use it. Across 65 studies, groups dwelt on what everyone already knew, and were eight times less likely to find the answer when the key facts were scattered than when all had them ([Lu et al. 2012](https://doi.org/10.1177/1088868311417243) (not read in full)). Groups of language models behave alike: 30.1% accuracy with scattered facts against 80.7% for one model given all of them ([Li et al. 2025](https://doi.org/10.48550/arXiv.2505.11556), preprint). When every fact was disclosed at the outset, one model reached 0.967, so the failure lay in asking and telling more than in reasoning.

### Memory in language-model agents

Repeated rewriting degrades some agents' memories, and the schedule matters. One study found usefulness peaking early and then falling, differences of 17 to 38 points between processing the same experiences at once or in a stream, and raw episodes holding up well against rewritten lessons ([Useful Memories 2026](https://doi.org/10.48550/arXiv.2605.12978), preprint). In the part that could be read, it scored task performance, not which corrections were lost, and did not combine memories made on different schedules. A second preprint shows that memories from different agents can descend from one source and be counted as if independent ([CAMA 2026](https://doi.org/10.48550/arXiv.2608.19701), preprint); it does not examine separately compressed memories.

## Standing of each claim

| Claim | Standing |
|---|---|
| Equal present beliefs, unequal response to later evidence | Known in belief-revision theory |
| A summary can suffice now and not later | Follows from the definition of sufficiency |
| A group can hold jointly what no member holds | Known |
| Groups often fail to use it | Known for people; shown for language models in preprints |
| Rewriting schedule changes a model's memory | Reported in a preprint |
| Loss of evidence, not ranking, as the source of unequal revision in self-rewriting systems, measured as a set | Not found in this search |
| Whether separately rewritten memories restore each other's losses, against one memory of equal total size | Not found in this search |
| Predictive, historical and institutional recovery measured apart | Not found in this search |

## Open points

"Not found" rests on a short search and is no proof of priority. The gaps most likely to hold earlier work are iterated belief merging, database provenance and lineage, archival theory on original records, and the 2026 literature on agent memory, which is growing monthly.

Coverage: the papers without a mark came to me as an automatic summary of their full text, and "Useful Memories" only in its first part, so check exact numbers against the paper before reuse. One standard reference on organizational path dependence (Sydow et al. 2009) was left out because its DOI could not be confirmed. Preprints from the last few weeks may be missing.
