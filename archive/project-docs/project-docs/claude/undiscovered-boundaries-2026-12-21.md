# What if the boundaries of the units are themselves undiscovered? (2026-12-21)

## Answer
Partly preservable. Three separate results:
1. Mixing scales is a hedge, not a winner. It avoids the worst failures of one large unit size, but did not beat well-spread small pieces, or mid-sized pieces when the pattern was local.
2. If future boundaries are unrelated to anything recorded, no arrangement of what is kept helps. Only the amount kept matters.
3. What does preserve regrouping is keeping some originals uncut, with the details today's framework calls irrelevant, plus coordinates (where, when, source, order). Categories can be rebuilt from these; these cannot be rebuilt from categories.

**Amends `relational-vulnerability-2026-12-21.md`:** "forget whole things, not parts of everything" assumed we know what a whole is. It holds only for the boundaries used.

## Simulation 1: scale
Record of 65,536 positions, 5% kept. A pattern links two positions at an unknown distance (4 bands, 1 to 32,768). Share of 500 runs per band with at least 5 intact cases.

| Kept as | Pattern everywhere: mean | worst band | Pattern in 1/16 of record: mean | worst band |
|---|---|---|---|---|
| Single points | 0.94 | 0.83 | 0.00 | 0.00 |
| Pieces of 16 | 0.95 | 0.86 | 0.20 | 0.00 |
| Pieces of 256 | 0.78 | 0.48 | 0.31 | 0.05 |
| Two pieces of 1,638 | 0.73 | 0.06 | 0.11 | 0.01 |
| Mixed 1/16/256/1,024 | 0.92 | 0.70 | 0.17 | 0.01 |

Mixed is third of five in both means. This tested raw pieces of several sizes, not a hierarchy of summaries.

## Simulation 2: boundaries unrelated to today's
2,000 items, 10% kept, hidden groups of 10 assigned at random. Pairs from the same hidden group still intact: 1.0% whether kept by today's unit, at random, or half each. Triples: 0.1% each. This follows from symmetry: pairs scale as share kept squared, triples cubed. Today's own unit, kept whole: 10%.

## Simulation 3: regrouping later
1,000 items, 256 features, about 10% of storage. Later a new two-way grouping, unrelated to today's categories, is revealed. Accuracy sorting new cases (chance 0.50; 200 runs).

| Kept | New grouping spread thinly over 192 features | In three features | In how two features combine |
|---|---|---|---|
| Today's categories only | 0.50 | 0.50 | 0.50 |
| The features today's framework uses | 0.50 | 0.50 | 0.50 |
| Random features of every item | 0.69 | 0.60 | 0.51 |
| Random mixtures of all features, every item | 0.66 | 0.67 | 0.50 |
| Whole items, one in ten | 0.73 | 0.91 | 1.00 |
| Half mixtures, half whole items | 0.67 | 0.87 | 1.00 |
| Everything | 0.94 | 0.95 | 1.00 |

Limits: synthetic; new groupings were placed outside the features today uses, so rows 1 and 2 fail by design. In the last column the test was told which two features to combine (search not charged), and the mixtures were read only with a linear rule. Whole items let a new grouping be learned for new cases; the 90% discarded old items can never be re-sorted, whereas mixtures keep a trace of every old item.

## Prior work
- Modifiable areal unit problem (geography): results change with the size and placement of zones. Same problem, long known.
- Johnson-Lindenstrauss: random mixtures approximately keep distances between items without knowing which will matter. Distances, not every pattern.

## Limit that cannot be removed
Recording already draws boundaries: what was measured, at what resolution. A pattern below that grain, or in something never recorded, is not recoverable.

## Test for contradish: the re-cut test
Compress a record. Then reveal a grouping the writer did not know (by date, by source, by person, across documents). Ask questions under the new grouping; score against the original. Compare at equal size: category summary, summary with coordinates, summary plus random uncut originals. **Fails if** the category summary answers re-cut questions as well as the others.
