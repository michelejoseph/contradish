# Trademark policy

The contradish **code** is open source under the Apache License 2.0: anyone may use, copy, change and sell it, provided
they keep its NOTICE (which credits the project) with any copy or derivative work. Versions 1.85.0 and earlier remain
available under the MIT License. This policy covers the **names**, which neither license grants. It exists so that
"contradish-compatible" and "contradish-certified" keep meaning one thing each.

The marks are "contradish", "contradish-compatible", "contradish certified", "contradish-certified", the phrase "proof
your AI was allowed", and the project's logos and badges (together, "the marks"). They belong to Michele Joseph.

## Use that needs no permission

- Saying truthfully that your software uses, runs on, is compatible with or was tested with contradish.
- Naming contradish when you describe, review, cite, compare or criticise it.
- Publishing your own results from contradish's tests, as long as you say who ran them ("tested with contradish by
  ACME"), and showing the badges `contradish pressure test` generates for your own runs.
- Calling a modified copy or fork by its own name and saying it is based on contradish.

## Use that needs written permission

- Calling a product, service, fork or company "contradish", or a name that could be confused with it.
- Saying or implying that a model, agent or product is **contradish-certified**, or certified by contradish, unless
  the certification appears in contradish's own signed records: a sealed exam result verified against a round the
  project published, or an entry in the project's referee ledger.
- Saying or implying that the project endorses, sponsors or partners with you.
- Using the marks in a logo, domain name, or as an advertising keyword.

## contradish-compatible

Anyone may implement contradish's open formats (the standing envelope, the seal, the grants and reports of
`contradish allowed`) in their own code. An implementation may call itself **contradish-compatible** only if it passes
every vector in the published conformance suite for the format it claims (`conformance/`), at a named version, and says
which ("contradish-compatible: seal-1, envelope-1"). Anything that does not pass may describe itself as "based on" or
"inspired by" contradish, with credit, but not as compatible.

## Results versus certification

Anyone may run contradish's tests and report what they found. That is a result, and it is yours. **Certification is
different:** it means the project ran or verified the exam itself, under the rules in
[docs/GOVERNANCE.md](docs/GOVERNANCE.md), and signed the outcome. Only those outcomes may be called certified.

## Questions and requests

Open an issue titled "Trademark question", or email the author listed in `pyproject.toml`. If you are unsure,
ask; reasonable uses that help people understand or adopt contradish will usually be approved.

This policy may be updated. The current version is always in this file.
