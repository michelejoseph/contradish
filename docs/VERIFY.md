# Verify: one command for every proof

Everything contradish writes that claims something (a standing receipt, a certificate, a lint report, a declaration, a seal, a certificate log) can be checked by someone who does not trust contradish, the company that ran it, or any AI. Validity comes from what the file carries: hashes, signatures, the record and the policy it was decided under. A checker re-derives the claim from those and rejects the file if anything was changed.

## One command

```bash
contradish verify receipt.json                       # any proof contradish writes
contradish verify receipt.json --opening sha256:...   # a receipt, compared with the digest the person was given
contradish verify DIR                                 # a seal or certificate log as a whole, or every proof in a folder
contradish verify --kinds                             # every kind of proof, and the checker for each
contradish verify FILE --json                         # machine-readable
```

`contradish verify` does not check the proof itself. It reads what the file says it is and runs that kind's independent checker as its own process: a standard-library program in the package folder that shares no code with the code that wrote the proof.

## Without contradish

```bash
contradish verify --export checkers/
python checkers/proof_check.py receipt.json
```

`--export` copies `proof_check.py` and every checker it runs into one folder. Give that folder to anyone: a customer, an auditor, a regulator. They need Python 3.9 or later and nothing else. No package, no network, no account. Each file is short enough to read.

## What each kind is checked by

| Kind | Checker |
|---|---|
| standing receipt | `receipt_check.py` |
| change certificate | `change_check.py` |
| lint report | `lint_check.py` |
| question, foreclosure, intent, responsibility, composition and recheck certificates | `ask_check.py`, `foreclose_check.py`, `intent_check.py`, `responsibility_check.py`, `compose_check.py`, `stale_check.py` |
| state and drift certificates | `kernel_check.py`, `drift_check.py` |
| evidence bundle from the question exchange | `exchange_check.py` |
| resolution certificate | `semantic_resolution_check.py` |
| memory certificates and transform verdicts | `memory_check.py` |
| evidence, run, legitimacy and decision certificates | `evidence_check.py` |
| rule of law, amendment closure, preservation and inquiry certificates | `law_check.py`, `closure_check.py`, `preservation_check.py`, `inquiry_check.py` |
| standing declaration | `standing_check.py` |
| measurement reports | `invariance_check.py` |
| execution receipts | `execution_check.py` |
| seal (a folder with `seal.json`) | `seal_check.py` |
| certificate log (a folder with `log.json`) | `log_check.py` |

`contradish verify --kinds` prints the same table, with the schema names. A few checkers need more than one file (an answers report, a conservation bundle, an institution run, a commitment from another organization, a registry); they keep their own command, listed there too.

The tests require that every kind of certificate the package writes has a checker in this table, and that every checker in the package is reachable from it or says why not (`tests/test_proof_check.py`). A new kind of proof cannot ship without a way for others to check it.

## Receipts, three times

A standing receipt is now re-derived by three implementations that share no code: contradish itself (`receipt.py`), the JavaScript verifier the person opens in a browser (`templates/receipt_verify.js`, the page from `contradish receipt verifier`), and `receipt_check.py`, written from the JavaScript verifier rather than from the package, with its own canonical JSON, exact rationals and Ed25519. The tests require the Python and JavaScript checkers to agree on every check, word for word, on honest receipts and on each way an issuer could alter one. `contradish start` runs all three on the receipt it writes, so the independent check no longer needs Node.

## When it existed

A proof's date is its author's word until it is stamped. When `FILE.ots` sits beside a file (`contradish stamp FILE`),
`contradish verify FILE` checks it too, and `--blocks BLOCKS.json` confirms it against Bitcoin block headers you
trust: a proof for another file, a false block, or a date in the file later than the block that proves it already
existed rejects it. `time_check.py` does the same with Python alone ([STAMP.md](STAMP.md)).

## In CI

`contradish ci` verifies every contradish file it finds with the same checkers, receipts included. A proof that does not re-derive fails the build (CDX300).
