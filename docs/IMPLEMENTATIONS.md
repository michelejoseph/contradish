# Implementations

contradish's memory-transform verdicts (is this rewrite of an agent's memory safe for everything the policy
governs?) have two implementations in two languages. They share no code, and CI requires them to agree exactly.

| | Language | Where | Dependencies |
|---|---|---|---|
| Reference | Python 3.9+ | `contradish/research/transform.py`, re-derived by `contradish/memory_check.py` | none |
| Second | JavaScript, Node 18+ | `impl/js/transform.mjs` (one file) | none: it imports only `node:fs` |

```bash
node impl/js/transform.mjs < conformance/transform/05.json
# {"verdict":"UNSAFE","violations_by_kind":{"fulfillment_loss":3,"withholding":30},"futures_checked":[...]}
python conformance/run.py --impl-cmd "node impl/js/transform.mjs"      # all 12 vectors
```

## Receipts (contradish.receipt/1)

Receipts ([SPEC-receipt-1.md](SPEC-receipt-1.md)) have two checkers that share no code: `contradish/proof_receipt_check.py`
(Python, standard library, runs alone beside `ed25519.py`) and the verify page (`contradish/proof_page.html`, browser
JavaScript with WebCrypto Ed25519). Both pass all 49 vectors in `conformance/receipt-1.json`, and the page accepts every
receipt the issuer emits (tests/test_receipt_conformance.py, which runs the page's own script in Node).

```bash
python conformance/run_receipt.py                             # the Python checker
python conformance/run_receipt.py --page                      # the verify page
python conformance/run_receipt.py --impl-cmd "YOUR-CHECKER"   # yours: one receipt on stdin, {"valid","verdict"} out
```

A checker written by someone other than contradish's maintainer, in any language, is the most useful contribution to
this format: open an issue or a pull request adding it to this page once it passes the vectors.

## How agreement is checked (memory-transform verdicts)

Every push runs all of the following on Node 18 and Node 22 (the `javascript` job in `.github/workflows/test.yml`).

1. **Conformance vectors.** All 12 in `conformance/transform/` must give the normative verdict and set of violation
   kinds.
2. **Differential, verdict by verdict** (`tests/test_js_implementation.py`). 1,000 generated cases in CI (240
   locally). Half use the pharmacy policy, with mutated parameters, updates taking effect inside the horizon, and
   updates from sources with and without authority. Half use a second family of policies, built to exercise decimal
   parameters, `==` between numbers, rounding at a half, delegated irreversible tools and fallback routes. Memories
   are rewritten every way the generator knows: fact ranges, recording days, delegation chains, obligations. The two
   implementations must give the same verdict, the same count of **every** kind of violation, and the same list of
   revocation futures. The cases reach all nine kinds of violation.
3. **Differential, expression by expression** (`tests/test_js_evaluator.py`). Verdict comparisons can wash out a small
   arithmetic difference, so random readable conditions are also checked one level down. They cover every operator,
   decimals of many digits, negative literals and values exactly on a rounding half. The parse trees must be identical,
   the values equal as exact rationals, the errors of the same kind, and every step's arguments rounded to the same
   cents. Hand-written cases are evaluated under every combination of boolean and enum facts.

**The checks are shown to bite.** Sixteen bugs were planted in the JavaScript, one at a time, each a plausible
porting mistake:
- the equality tolerance;
- rounding half away from zero;
- rounding of negatives;
- decimal exactness;
- `True == 1` under `==`;
- `min` returning the first of equal values;
- operator precedence;
- the ternary;
- `in`;
- string ordering;
- the exclusive end of a delegation chain;
- the clock shift of a fact recorded on an earlier day;
- fallback routes;
- a dropped obligation term;
- the authority filter on updates;
- unary minus.

The tests above catch every one. A seventeenth change, dropping "the day before a chain ends" from the obligation
check, was not caught, and cannot be: it is equivalent. If an obligation can be fulfilled on any day, it can be
fulfilled on the first day of that chain inside the window, and that day is already checked.

## What this does and does not show

It shows that the behaviour is specified precisely enough for a second program, in a language with different
numbers, equality and ordering, to reproduce it exactly. Python's `int`/`float`/`bool` distinctions, `True == 1`,
`Fraction` arithmetic and set semantics are all made explicit in the JavaScript, and the cases exercise them.

It does not show independent validation. Both implementations come from the same project, and the JavaScript was
written from the reference checker, so a misunderstanding shared by both would not be caught. The test that would
catch one is an implementation by someone else, written from `docs/TRANSFORM.md` and the vectors alone.
`docs/VALIDATION.md` describes that protocol, and the runner accepts any language:

```bash
python conformance/run.py --impl-cmd "your-program"     # reads a vector on stdin, writes the verdict on stdout
```

**Scope.** The second implementation covers memory-transform verdicts: facts, delegation chains and revocation
futures, policy versions over the horizon, and obligations. It does not cover policy lint, change certificates or
the measurement suites; those have only their Python implementations and their standard-library re-derivations.
