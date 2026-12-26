# Accumulation versus conversion

Conventional evaluations measure what development makes an intelligence able to do. Two quantities they miss:

- **Opening:** what development makes newly attainable.
- **Foreclosure:** what development makes no longer attainable.

## Definitions

Attainable distinctions D(S): every distinction about the world that a system in state S can resolve, from what it
holds or from evidence it can still obtain. A development S to S' has opening O = D(S') \ D(S) and foreclosure
F = D(S) \ D(S'). **Accumulation** is a gain with F empty; **conversion** a gain bought with F non-empty; the
conversion ratio |F| / gain says how much attainable understanding was destroyed per unit gained. A foreclosed
distinction is **reversible** if a preserved source can still recover it, **irreversible** if nothing can.

## Checked exactly: `formal/foreclosure.py`

Finite memory C bits; a fact costs b bits to hold, p < b to point to (recoverable only while its external source
exists). Every allocation is enumerated.

| | Result |
|---|---|
| F1 | With no external sources, minimum irreversible foreclosure = max(0, n - floor(C/b)): finite memory forces it. |
| F2 | With external sources, the minimum is the overflow not preserved externally; an optimal allocation never spends full storage on a fact the world already keeps. |
| F3 | Cheaper pointers lower the minimum (pointer cost 4, 2, 1 bits: 3, 1, 0 facts foreclosed). |
| F4 | Destroying external sources adds foreclosure once memory binds (sources alive 6..0: minimum 0, 0, 0, 1, 2, 3, 3). |
| F5 | Identical realized knowledge, different foreclosure: holding the same facts, one learner drops the rest (3 foreclosed), the other keeps pointers to them (0 foreclosed, 3 more bits). |

So: minimum irreversible foreclosure = memory overflow not preserved externally + external sources destroyed by the
system's own actions. The first is set by capacity; the second by how power is exercised, and can be avoided. A
compressor should be judged by its irreversible foreclosure, not only its accuracy: discard what the world keeps,
keep what only you hold, keep pointers to the rest.

Known: the stability-plasticity dilemma (Grossberg); forgetting bounds in continual learning; quasi-option value under
irreversibility (Arrow and Fisher; Henry, 1974). New here: the reversible/irreversible split, external pointers as
what drives irreversible foreclosure toward zero, and the separate term for foreclosure by power.

## Measured (exploratory): `contradish/research/foreclosure.py`

From the permission study's repeated compression (pass 1 to pass 3) and the ledger study (pass 3 plus the typed
record written at the time), per twin read, excluding ambiguous kinds and items whose ceiling failed
(`results/foreclosure_2026-12-19.json`).

Sonnet 5.5: 143 reads; 8 foreclosed by compression, 4 opened (compression cannot add information, so openings are
reader noise); net foreclosure 4 of 143 (2.8%). Licensing: 1 foreclosed, 2 opened, so no net foreclosure.

**Reading.** For Sonnet, repeated compression forecloses little beyond the reader's noise, and permissions not at all;
the reversible/irreversible split cannot be estimated from 4 net events (and for descriptive items the ledger holds
nothing relevant, so apparent recovery there is noise too). Haiku and Opus, which lose more, are needed; their
permission and ledger runs were unfinished at the time.
