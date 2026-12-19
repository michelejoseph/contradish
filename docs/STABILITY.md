# Stability: what you can build on

contradish is meant to sit inside other systems: CI gates, agent runtimes, audit trails that are re-checked years
later. This page lists what it promises not to break, and how anything that does change is announced.

## Versions

contradish follows [semantic versioning](https://semver.org) for the interfaces below. Before 2.0, a minor release
(1.x) may change an output only in the ways listed under *Changes that are announced*. It never does so silently.

## Stable interfaces

| Interface | Promise |
|---|---|
| **Exit codes** of `ci`, `check`, `lint`, `verify` | `ci` and `verify`: 0 pass, 1 a check failed, 2 could not run. `check`: 0 CERTIFIED, 1 REFUSED. `lint`: 0 consistent, 1 a contradiction, 2 unusable input. |
| **Rule ids** in `ci` (CDX100 to CDX900) | An id is never reused for a different meaning. |
| **SARIF fingerprints** (`partialFingerprints["contradish/v1"]`) | The same finding keeps the same fingerprint, so code scanning tracks it across runs. |
| **Output formats** (every `"schema": "contradish.<name>/<n>"`) | A format with the same schema version keeps its meaning. A change in meaning bumps the version (for example `contradish.standing/1` to `/2` in 1.70). |
| **Old files keep verifying** | The independent checkers accept every earlier version of a format they accept, checking it by the rules it was made under. Where an older file covered less, the checker adds a note saying what was not covered (for example certificates without a policy fingerprint, or memory verdicts without multi-grant futures). |
| **Python API** `contradish.verify`, `certify_change`, `contradish.ci.run` | Signatures only gain optional keyword arguments within 1.x. |
| **Determinism** | [DETERMINISM.md](DETERMINISM.md), enforced by tests on every push. |
| **The receipt format** `contradish.receipt/1` | Frozen: [SPEC-receipt-1.md](SPEC-receipt-1.md), section 8. A receipt valid today stays valid, with the same verdict, under every later checker. Its vectors (`conformance/receipt-1.json`) are only ever added to. |
| **Conformance vectors** (`conformance/`) | The normative behaviour another implementation must reproduce. The JavaScript implementation reproduces it ([IMPLEMENTATIONS.md](IMPLEMENTATIONS.md)). |

## Changes that are announced

A release may make a check **stricter**: it may catch something it used to miss. This is the one kind of change that
can turn a passing gate into a failing one without anything in your repository changing. It is always:

1. listed in the changelog under **Fixed**, with what used to pass and why it should not have;
2. reflected in `conformance/` (a vector's expected result) and in `conformance/golden.json`;
3. accompanied by a way to see the old behaviour, where one makes sense (for example
   `memory.obligation_warrants: false`).

A release never makes a check looser without a major version.

## Supply chain

- No dependencies. The independent checkers use only the standard library, and you can run them without installing
  contradish (`python contradish/change_check.py CERT.json`).
- Releases are published from GitHub Actions with PyPI trusted publishing (no stored token) and carry signed
  provenance (PEP 740).
- Builds are reproducible: the release workflow builds twice with `SOURCE_DATE_EPOCH` from the tagged commit and
  refuses to publish if the archives differ.
- The GitHub Action installs from its own pinned ref and fetches no other package.
