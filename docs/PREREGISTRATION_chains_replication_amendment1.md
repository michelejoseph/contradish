# Amendment 1 to the chain replication preregistration (2026-12-20)

Made before any vendor writer has been profiled or run.

**Change.** The vendor arm runs in stages, each with its own roster, stamped before that stage's first run.

- **Stage 1:** one writer, OpenAI `gpt-5.5-2026-04-23` (a dated snapshot), in `docs/vendor_roster.json`.
- **Later stages:** add writers from other vendors, each named in a new roster file (`docs/vendor_roster_stage2.json`
  and so on), stamped before that stage's first run. A writer once rostered is never dropped. Its result is reported
  whatever it is.

**What each stage can support.** The decision rules are unchanged.

- **After stage 1 only:** "the finding replicates (or not) in a writer from a second vendor." Not the preregistered
  claim "across vendors."
- **The across-vendors claim:** as preregistered, at least two thirds of all rostered vendor writers reach Sonnet's
  verdict. It can be made only once writers from at least three vendors other than Anthropic have been run. Every
  rostered writer counts, including stage 1's.

**Why.** Only an OpenAI key is in use for now. Staging keeps the requirement that every writer is fixed before it runs,
without fixing writers that may never be run.
