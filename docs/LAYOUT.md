# Layout: the core and the research

contradish grew from a research program into a product. The package now says which is which, without breaking
anything that imported it before.

## The front door

`contradish/core.py` is the one API a team needs: `Register` (declare, record, read the state, brief and check an
agent, gate an action, sign an envelope, verify), the helpers `rule`, `channel` and `fact`, and `verify_certificate`.
`from contradish import Register` works too. Start with [QUICKSTART.md](QUICKSTART.md).

## `contradish/`: the standing core

What stays at the top level of the package (137 files):

- **The standing core.** Acts and their conditions (`act`), the order-independent merge laws (`kernel`), the signed,
  chained register (`act_register`), the agent guard (`act_guard`), the gate (`approval`, `ask`), the standing envelope
  (`envelope`, `standing_host`), receipts (`receipt`), the live policy (`live_policy`, `policy_*`), and what they use
  (`ed25519`, `carry`, `explain`, `fit`, `floor`, `foreclose`, `invariance`, `scan`, `stale`, `symbolic` and a few others).
- **Package plumbing and the command line.** `__init__`, `__main__`, `cli`, the core `cli_*` modules, `mcp_server`,
  `pytest_plugin`, `lab`, `starters`, `change`, and `front` (the help text `contradish` prints).
- **Independent checkers.** Every `*_check.py` (52 files) and the five standard-library companions they load by path
  (`ots`, `rate`, `protocol_gate`, `seal_monitor`, `log_monitor`). Each checker imports nothing from contradish, and
  each is documented as `python contradish/<name>_check.py`, so they stay where they are.
- **Pinned modules.** 35 modules whose sha256 is recorded in a preregistration or a sealed record (`kernel`, `ask`,
  `drift`, `inquiry`, `twin` and others). Moving or editing them would break the record that pins them, so they stay
  byte-identical where the record says they are.

## `contradish/research/`: instruments and studies

Everything else (396 modules): the benchmarks, measurement instruments, studies, simulations and lab tools behind the
findings in [RESEARCH.md](RESEARCH.md). They are kept, tested and documented; they are not part of the product promise.

## Old import paths keep working

A meta-path finder in `contradish/__init__.py` makes `contradish.<name>` and `contradish.research.<name>` the same
module object, whichever is imported first:

```python
import contradish.suite                # still works
import contradish.research.suite       # the same module
from contradish.reference import ...   # still works
python -m contradish.reference         # still works
```

`mock.patch("contradish.<name>.X")` patches the one module both names refer to. Each module keeps its own
`__spec__`, so relative imports and `__package__` name its real place. Files that a module read next to itself
(data files, checkers loaded by path) are found from its new place.

## What did not move

Paths recorded in the past stay as they were: the CHANGELOG, preregistrations, `results/`, `record/` and other sealed
or timestamped files still say `contradish/<name>.py` for a module that is now in `research/`. The import alias makes
those commands work; the file path in such a record names where the file was when it was recorded.
