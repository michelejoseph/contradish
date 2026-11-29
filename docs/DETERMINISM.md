# The determinism contract

contradish's deterministic commands are `lint` (on a policy file), `check`, `verify`, `ci`, the memory gate and
every independent checker. For these commands, **the same inputs and the same contradish version give the same
bytes**: the same certificate, report, SARIF, JUnit, summary and console output, on any machine. Each clause below
is enforced by a named test that runs on every push, on every Python from 3.9 to 3.13.

| | Guarantee | Enforced by |
|---|---|---|
| D1 | **Byte-identical anywhere.** Outputs do not depend on the hash seed, the time zone, the locale or the order files are found in. | `tests/test_determinism.py::test_d1_…` runs every deterministic command under three hash seeds (including `random`), three time zones and three locales, and compares the sha256 of every output. |
| D2 | **Pinned.** Those bytes match `conformance/golden.json`. An output can change only by a reviewed edit to that file. | `test_d2_…` on every Python in the CI matrix, so the outputs are also identical across Python versions. |
| D3 | **No clock, no entropy, no network.** Nothing contradish runs while executing these commands reads the wall clock, draws from the OS entropy pool or from the unseeded global random generator, or opens a network connection. Seeded generators (`random.Random(seed)`) are allowed: they are part of the input. | `test_d3_…` traces every C-level call the commands make from contradish code, with a profiler, and fails on any. `test_d3_the_tracer_catches_what_it_must` plants each banned call and requires the tracer to report it, so the check cannot pass by seeing nothing. |
| D4 | **No dependencies.** The package installs nothing else; the checkers use only the Python standard library. | `test_d4_no_dependencies`; `tests/test_change.py` and `tests/test_dissociation.py` check that the checkers import nothing from contradish. |
| D5 | **Exact, not sampled.** Every verdict comes from an exhaustive search over the situations the policy defines, not from a model or a sample. | The conformance vectors (`conformance/run.py`), which another implementation must reproduce. |

## What is outside the contract

- **Commands that call a model** are not deterministic, because the model is not: `lint policy.md --model M` (a
  model encodes the written policy; the search over the encoding is exact), `measure run`, `dissociation run`,
  `standing run`. Their reports record the model's raw replies, so the scoring is deterministic and re-checkable
  even though the replies are not.
- **Where `ci` writes.** On GitHub Actions (`GITHUB_ACTIONS=true`), `ci` also prints inline annotations and appends
  to the job summary. That is a deliberate difference of channel, not of content: the SARIF, JUnit, JSON and
  summary files are the same bytes either way.
- **Bootstrap intervals** in measurement reports are seeded, so they are reproducible, but they are not re-derived
  by the independent checkers.
- **A different contradish version** may give different bytes. Any such change appears as an edit to
  `conformance/golden.json` and is listed in the changelog.

## Checking it yourself

```bash
contradish check && sha256sum contradish-demo/*.json
PYTHONHASHSEED=1 TZ=Asia/Tokyo contradish check && sha256sum contradish-demo/*.json   # the same four digests
python -c "import json; print(json.load(open('conformance/golden.json'))['digests']['contradish-demo/01.json'])"
```

Releases are built reproducibly too: the publish workflow builds the wheel twice with `SOURCE_DATE_EPOCH` set to
the tagged commit, refuses to publish if the builds differ, and records `SHA256SUMS`. Rebuild a tag yourself and
compare against PyPI.
