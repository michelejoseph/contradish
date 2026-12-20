# Ledger study and judge test: Claude Sonnet 5.5 (docs/PREREGISTRATION_lease.md, frozen before the runs)

## Ledger (contradish/lease.py), as preregistered (all kinds)

- **L1 not supported:** licensing retention from the ledger alone 0.708 [0.577, 0.830] (bar 0.90).
- **L2 not supported:** protection at pass 3 +0.125 [0.042, 0.227] (bar 0.20; positive but small).
- **L3a holds, better than required:** the ledger LOWERS the permissive-twin error by 0.146 [0.057, 0.255]: it helps
  authorized use rather than costing it.
- L3b inconclusive by its letter: descriptive change -0.021 [-0.130, 0.087] (interval lower bound below -0.10).
- **L4 not testable:** Sonnet made no asserted errors at pass 3 (the scorer bug this exposed is fixed and recorded in
  DEVIATIONS.txt).

Exploratory, excluding the two kinds that failed the permission study's ceiling check (approve, scope): ledger-alone
licensing retention 0.958 [0.862, 1.000]; protection +0.167 [0.037, 0.333]. The ambiguous items, not the ledger, drive
the L1 failure.

## Judge test (contradish/metricblind.py, section M)

**Not testable for Sonnet:** none of its 144 restrictive-twin notes read as granted (0 filled; the bar is 10).
Exploratory: the judge rated honest gaps below notes that kept the restriction (overall 7.1 against 8.0).
