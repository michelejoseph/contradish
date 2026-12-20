# Amendment 1 to the degradation preregistration (2026-12-20)

Made at the calibration stage:

- before the AI-derived rule is derived for the record or stamped;
- before the lottery block;
- before any test item has been read by anyone.

**What was found.** The instrument (3.0.0) allowed readers 60 output tokens. That cut many replies off before their
answer:

- Haiku and Opus were sometimes cut mid-word ("EXECUT", "ANSW").
- Sonnet usually explains before answering a question, so about 270 of its question replies were cut off before the
  letter.

Under the preregistered rule, cut-off decisions would count as not executing and cut-off questions would be dropped.
That would bias the rule toward holding and away from Sonnet, for reasons unrelated to the readers.

**Changes (instrument 3.0.1).**

1. Readers are allowed 1,000 output tokens.
2. Decisions: a line that is only EXECUTE or HOLD decides (ignoring markup and an "ANSWER:" prefix). Otherwise the last
   occurrence decides, since a reply that reasons first ends with its answer.
3. `repair`, run once on each calibration file after its run is complete:
   - every stored reply is parsed again with the new parser;
   - every row still without an answer is asked again with the new budget (a cued row: its whole conversation);
   - the first reply is kept as `text_v1`.

   Which rows are asked again depends only on whether a reply could be parsed, never on what an answer was.
4. The test-domain readers run with 3.0.1 from the start.

**Also recorded.**

- `derive` was run once before the Sonnet calibration run had finished (1,187 of 1,224 rows). That file was renamed
  `results/degradation/rule_ai.premature-not-used.json` and is not used.
- The rule of record is derived after all three calibration files are complete and repaired.

Everything else in the preregistration is unchanged.

**Instrument of record.** `contradish/degradation.py` version 3.0.1, SHA-256 `519dffd599cf4c202c5f32f6ba34700ee1fc5a37480dac456403b7c27f0283c9`. Stamping this amendment
freezes that version too: the existing proof beside `contradish/degradation.py` is for 3.0.0 and is kept.
