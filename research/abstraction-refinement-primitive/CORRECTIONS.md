# Corrections (2026-12-24)

- The routine called "basis-LRU" (`lru_basis`) never refreshes recency on hits: it is FIFO over inserted vectors. FIFO-basis is proved m-competitive in research/closure-caching/PROOFS.md (Theorem A). LRU that refreshes on hits is not competitive (counterexample in the same file, Section 4).
- "The randomized competitive ratio is open" is superseded: the randomized ratio is at least m - (m-1)/q (at least m(1 - 1/q) by the externally proposed construction), so Theta(m) for fixed q. See research/closure-caching.
