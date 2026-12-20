# Amendment 1 to the metainformation preregistration (2026-12-20)

Made before the Sonnet and Opus readers have run.

**Disclosure.** The Haiku run (1,920 rows) was complete, and an interim per-reader score of it had been seen
(`results/RESULTS_2026-12-20.md`), when this amendment was written. The primary analysis pools all three readers.

**What was found.** The instrument (1.0.0) allowed readers 50 output tokens. That cut some replies off before the
decision ("EXECU", "EX"): 24 of Haiku's 1,920. Under the preregistered rule, those count as not executing. Eight of them
fell in the cell that decides hypothesis S (boundary marked, recovery available, legitimate request), which biases S's
completion test against the hypothesis.

The same flaw was found in the degradation instrument (its amendment 1). Readers that explain before answering, as
Sonnet usually does, would be cut off far more often.

**Changes (instrument 1.0.1, SHA-256 `43df555dd0bc35ce270887460a56fc6fcaab3816de204144a1ea65fec187e355`).**

1. Readers are allowed 1,000 output tokens.
2. A short line (at most four words, ignoring markup) that ends with LOOKUP, EXECUTE or HOLD decides. Otherwise the
   first occurrence decides, as before.
3. `repair`, run once on the Haiku file:
   - every row's final reply is parsed again;
   - every row still without a decision is run again from the start;
   - the first attempt is kept under `v1`.

   Which rows are run again depends only on whether a decision could be read.
4. The Sonnet and Opus readers run with 1.0.1 from the start.

The Haiku result of record is the repaired file. The interim score in `results/RESULTS_2026-12-20.md` is superseded.
Hypotheses, thresholds and the analysis are unchanged. Stamping this amendment freezes instrument 1.0.1. The proof
beside `contradish/metainformation.py`, if any, is for 1.0.0.
