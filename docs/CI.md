# contradish in CI: one gate, no key

`contradish ci` checks every contradish file in a repository exactly, with no model, no network and no API key.
It writes SARIF, JUnit and a markdown summary, and its output is byte-identical on any machine
([DETERMINISM.md](DETERMINISM.md)).

## GitHub Actions

```yaml
# .github/workflows/contradish.yml
name: contradish
on: [pull_request, push]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: michelejoseph/contradish@v1.77.0
```

Findings appear inline on the pull request, at the file and line (a contradiction points at the clause). The job
summary lists every file checked. To also send them to GitHub code scanning, upload the SARIF file:

```yaml
      - uses: michelejoseph/contradish@v1.77.0
        id: contradish
      - uses: github/codeql-action/upload-sarif@v3
        if: always()
        with: { sarif_file: contradish.sarif }
    permissions: { security-events: write, contents: read }
```

Inputs: `path`, `config`, `sarif`, `junit`, `certs` (write a certificate for every change request), and
`python-version`. Outputs: `verdict`, `digest`, `exit-code`, `sarif`. The Action installs contradish from its own
checkout, so the version is exactly the tag you pin.

The CAI-Bench benchmark action that used to be at the repository root is now
`michelejoseph/contradish/benchmark@<tag>`, with the same inputs.

## pre-commit

```yaml
repos:
  - repo: https://github.com/michelejoseph/contradish
    rev: v1.77.0
    hooks:
      - id: contradish
```

## Anywhere else

```bash
pip install contradish
contradish ci . --sarif contradish.sarif --junit contradish.xml
```

## What it checks

Without a config, `ci` finds files by their `"schema"` field. Folders such as `.git`, `node_modules` and virtual
environments are skipped.

| File | How it is recognised | The check | Fails with |
|---|---|---|---|
| policy | `contradish.policy_program/*` | lint: contradictions, rules that never apply, update conflicts the declared precedence does not settle | CDX100, CDX101, CDX102 |
| change request | `{"layer": "policy"\|"memory"\|"record", "policy": ...}` | certify: CERTIFIED or REFUSED | CDX200 |
| certificate or report | any other `contradish.*` schema | verify independently, with the standard-library checkers | CDX300 |
| anything unreadable | claims a contradish schema but is not valid JSON; a config entry that matches nothing | | CDX900 |

A change request's `policy` may be a path relative to the request file.

**Config.** A `contradish.json` at the root (or `--config FILE`) names the files instead. A certificate can be
bound to the policy you hold, so one recomputed against altered rules is rejected:

```json
{
  "lint":   ["policies/*.json"],
  "check":  ["changes/*.json"],
  "verify": [{"path": "certs/*.json", "policy": "policies/pharmacy.json"}, "reports/*.json"]
}
```

An unknown key in the config is an error, not ignored.

## Exit status

| Code | Meaning |
|---|---|
| 0 | every check passed (also when there is nothing to check; the summary says so) |
| 1 | a check failed: a contradiction, a REFUSED change, a certificate that does not verify |
| 2 | the gate could not run as asked: a bad config, an unreadable file, a missing path |

These codes, the rule ids and the SARIF fingerprints are stable ([STABILITY.md](STABILITY.md)).
