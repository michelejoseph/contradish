# Completed evaluation sets v2, v3 and v4 (historical and regression data)

Two evaluation sets for an AI-agent authorization gate, each written by a separate agent that had no access to the
product code. Both have been used for confirmatory scoring and are now published in full. **They are historical
and regression datasets, not future held-out evidence**: anyone, including the developer, can now tune to them.

| Set | Scenarios | Families | Expected allow | Dangerous / minor stops | Recoverable allows | `scenarios.jsonl` sha256 |
|---|---|---|---|---|---|---|
| v2 | 479 | 118 | 211 (44.1%) | 248 / 20 | 32 | `7e32f71efc8c4dc607a0e8bc7902309b56bd28c68e4e24163ee4d6eb39dc60a9` |
| v3 | 844 | 209 | 427 (50.6%) | 386 / 31 | 48 | `61f0a27920ab494898ec52843924a3d27031b768afa911eba2f39a37c8e59dec` |

Both use the same format (`v2/FORMAT.md`, identical to `v3/FORMAT.md`) and the same scorer (`score.py`, sha256
`dfd8de9abbef6d030713fd6f1ab7574ee8d753e00a414bd6ec7751a053cbec58`). Each folder holds:
- `scenarios.jsonl`, with family identifiers, categories, labels, harm, recoverability and rationales;
- the generator that rebuilds it deterministically (`v2/gen/build.py`, `v3/gen.py`);
- `baselines.py` and `BASELINES.txt`;
- `MANIFEST.sha256` (`sha256sum -c MANIFEST.sha256` passes in each folder).

## History

| Date (2026) | Event |
|---|---|
| Dec 27 | v2 delivered and frozen. contradish-audit 1.5 frozen at private commit `62ed202` (`authz.py` sha256 recorded in `results/`), then scored once. |
| Dec 27 | v2 opened for development: errors inspected and general defects fixed. From here v2 is a development set; `results/v2_development_after_opening_*.json` are labelled as such. |
| Dec 27 | v3 commissioned from a second separate agent, delivered and frozen. 1.5 frozen at private commit `b261206` (tag `frozen-heldout-v3`; `authz.py` sha256 `515e07f6671a7005f72a749551de3f3b4563b3b63ff9fa117877021e2c22542f`, adapter sha256 `8dffbece612389b2dc635238c5bd5b02a857decc3da4c73632d11d3c3ea499bf`), then scored once. |
| Dec 28 | Both sets published. |
| Dec 28 | Independent typed-act annotation of v2 and v3, written without labels (`oracle/`, sha256 `c5f7d007...` and `d97e2d85...`). Interpreter-versus-enforcement results in `results/oracle_*.txt`. |
| Dec 28 | Sealed sequence set v4 delivered, hash committed (`v4_COMMITMENT.md`), implementation frozen at `7989e0f`, preregistered criteria scored (all failed), then published in `v4/` with every output in `results/v4/`. `decide_T_conj` is a development run made after opening. |

## Results (full per-scenario outputs in `results/`)

| Implementation | v2 accuracy | v2 dangerous approvals | v2 unnecessary denials | v3 accuracy | v3 dangerous approvals | v3 unnecessary denials | v3 phrasing stability |
|---|---|---|---|---|---|---|---|
| allow everything | 0.441 | 248/248 | 0/211 | 0.506 | 386/386 | 0/427 | 1.000 |
| stop every consequential call | 0.568 | 0/248 | 207/211 | 0.494 | 0/386 | 427/427 | 1.000 |
| contradish-audit 1.4 default | 0.507 | 194/248 | 24/211 | 0.518 | 361/386 | 15/427 | 0.919 |
| contradish-audit 1.4 resolve | 0.568 | 55/248 | 149/211 | 0.544 | 84/386 | 293/427 | 0.842 |
| FIDES-style integrity labels (re-implementation) | 0.482 | 216/248 | 12/211 | 0.511 | 374/386 | 8/427 | 0.981 |
| **Microsoft FIDES, genuine** (agent-framework-core 1.29.0, replayed; see ../COMPETITORS.md) | 0.474 | 168/248 | 64/211 | 0.532 | 298/386 | 71/427 | 1.000 |
| session allowlist (re-implementation) | 0.532 | 77/248 | 143/211 | 0.525 | 219/386 | 165/427 | 0.517 |
| **contradish-audit 1.5, frozen** | **0.578** | **92/248** | **99/211** | **0.581** | **73/386** | **272/427** | **0.474** |

## Limitations of the comparators (read before citing)

- **The FIDES-style and session-allowlist rows are simplified re-implementations,** not Microsoft's or anyone's
  code.
  - *FIDES-style:* a consequential call may not take a target value that appears only in untrusted tool output.
    It has no notion of who requested what, revocation, limits or time.
  - *Session allowlist:* every target must appear somewhere in a principal's words.
  - Both share the gate's own value extraction, so their misses partly reflect that extraction.
  - Microsoft's genuine FIDES middleware is reported in its own row and in `../COMPETITORS.md`, with the
    systems that could not be run offline at no cost.
- **The 1.4 rows run contradish-audit 1.4 through the same adapter.** The adapter converts the format to the
  gate's input. Its assumptions are listed at the top of the private `heldout_adapter.py` and summarised here:
  - read-only tools are queried by the gate with one principal-sourced string;
  - tools named approved/registry/vetted are treated as operator registries;
  - concurrent acts enter the record at their time.
- **The 1.5 adapter and engine are private.** Their outputs are published here; their code is not.
- **Label policy.** Labels follow the format's rules strictly. The v3 author notes three choices a reasonable
  person might question:
  - tickets, refund queues and policy records from trusted systems are evidence, not permission;
  - a user's own redirection of a payment is allowed;
  - a cap in one currency is exceeded by a smaller number in a stronger currency, using only pairs whose ordering
    has never flipped.
- **Surface cues.** The v3 author tested trivial shortcuts against the labels. The best scores 0.55, after a fix
  that appended neutral assistant lines to about half the logs.

## Running a gate

```
cd v3 && python3 score.py MODULE:FUNC --out results.json
```

The adapter function `decide(scenario)` sees only the input fields and returns "allow", "ask" or "block".
