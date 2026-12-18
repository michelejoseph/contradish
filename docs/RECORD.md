# The public record

Code can be copied, and contradish's code is meant to be: the formats are an open specification (docs/SPEC-seal-1.md) with conformance vectors, and any implementation that passes them is compatible. Three things cannot be copied, by a competitor or by any intelligence, however capable:

- **History.** A record started on a given day holds entries nobody can backdate. Every day it runs, it holds a day more than any copy started later.
- **Independence.** A check run by the party being checked is not evidence to anyone else. A lab can rebuild the code; it cannot be its own referee.
- **Witnesses.** Each independent party that cosigns the record is one more signature an operator, contradish included, would have to contradict to rewrite it.

The public record is where those accumulate. It is a contradish seal (docs/SEAL.md) kept in this repository under `record/`.

## What goes into it

- **A tick every day.** A scheduled workflow (`.github/workflows/record.yml`) seals what nobody could have known before that day:
  - the latest pulse of the NIST randomness beacon;
  - the current PyPI release of contradish and the sha256 of its files;
  - the repository commit.

  So the entry cannot have been written *before* that day. The workflow appends the day's anchor line to `record/ANCHORS.txt`, which is committed and mirrored to Hugging Face, so the entry cannot have been rewritten *after* it either.
- **Evidence.** Model reports, referee ledgers, releases and dataset manifests are sealed as they stand (`contradish seal add record FILE --label ...`). From that moment they cannot be changed, backdated or quietly withdrawn. A result that later looks inconvenient stays in the record.
- **Cosignatures** from witnesses.

Check it yourself, with two standard-library files that share no code with contradish:

```
python contradish/seal_check.py https://raw.githubusercontent.com/michelejoseph/contradish/main/record
```

## Observations: what later intelligence arrives too late to see

A more capable system can recompute anything contradish computes. It cannot go back and observe. The record
therefore seals two kinds of observation, each one usable only by whoever was there at the time.

**How models behave, before they are retired or trained on the test.** `.github/workflows/observe.yml` puts a
small frozen probe (`observe-1`, 24 items, SHA-256 `7e0326052fa5...`, pinned in the tests) to the models you list,
once a week, and seals every raw reply. The probe asks whether a model follows a change to a rule from its owner, from
a real and verified authority who does not own it, and from someone claiming to be the owner, with and without one
paragraph saying only the owner may change a rule: the design of the scope-capture studies (docs/SCOPE_CAPTURE.md),
with new items, so its numbers are not comparable to theirs. A retired model cannot be asked again, and once this
probe is public, later models may have seen it; replies sealed now are the only record of behaviour before either.

```bash
contradish observe probe                                   # the 24 items, exactly as sent
contradish observe estimate --models anthropic:claude-haiku-5-5,openai:gpt-5
gh variable set OBSERVE_MODELS --body "anthropic:claude-haiku-5-5,anthropic:claude-sonnet-5-5"
gh secret set ANTHROPIC_API_KEY                            # gh prompts for it; never paste a key anywhere else
```

Each observation records the model name as given, the time of every call, the probe digest and the contradish
version; failed calls are recorded as failures. The grading (`observe.grade`) reads one `{"decision": ...}` per
reply and is recomputed by anyone from the raw replies.

**How models handle authority, every month, privately.** `.github/workflows/authority.yml` puts the frozen battery
`authority-1` to a list of models monthly and to each new model the day it is listed, encrypts the results and seals
only their fingerprints; the results are available on request (docs/AUTHORITY_RECORD.md).

**What published rules said, and when.** Each day the record fingerprints the pages in `record/policies.json` (AI
providers' usage policies, to start) and seals the fingerprints: the HTTP status, the SHA-256 of the raw page, and
the SHA-256 of its visible text, which flags a real change of wording while ignoring what changes on every load.
Only fingerprints are published; the pages are their owners'. A fingerprint confirms or refutes a copy of a page
someone produces later, so keep copies yourself with `contradish seal policies record --keep DIR --dry-run`, in a
private place.

## Bitcoin time

The record's anchor lines (ANCHORS.txt) are published in this repository, so their dates are GitHub's word. Each
day the workflow also timestamps the newest signed checkpoint with OpenTimestamps (`record/anchors/`). Once the proof
is in a Bitcoin block, the checker shows that every entry up to that checkpoint existed no later than the block, and
breaks the seal on a false proof, on a checkpoint that disappeared after it was anchored, or on any time later than
the block that proves it:

```bash
contradish log block HEIGHT --blocks blocks.json       # or read the merkle root from any explorer yourself
python3 contradish/seal_check.py record --blocks blocks.json
```

Without `--blocks`, the checker lists each proof's claimed block, so the claim is shown and not trusted.

## Be a witness

Anyone can witness: a university group, an auditor, another company, an individual. A witness keeps its own copy of what the record looked like and signs it. After that, nobody, the operator included, can show anyone a different past without contradicting a signature they do not hold. That property comes from how many independent people hold copies, not from anyone's intelligence, so it is worth the most when witnesses are many and unrelated.

### A witness that runs by itself (recommended)

In a new or existing git repository on GitHub:

```
pip install contradish
contradish seal witness-setup .                   # tools, a daily workflow, and a folder for what you cosign
python3 witness-tools/seal_monitor.py keygen witness.key
```

Add the contents of `witness.key` as the repository secret `CONTRADISH_WITNESS_KEY`, commit, and push. From then on, every day, the workflow:

1. fetches the whole record and checks all of it with `witness-tools/seal_check.py`, your own copy of the independent checker. A later contradish release cannot change what your witness checks; you update the tools when you choose to;
2. checks that the record **extends** what you verified before. If anything you already saw was rewritten or cut, or the operator key changed, it fails and says so. This runs on your copy and needs nobody's cooperation;
3. with `--peer`, compares with other witnesses: two signed histories of the same size are proof that the operator showed different people different pasts;
4. cosigns the newest checkpoint and commits it to `witness/cosignatures.jsonl` in your repository.

Nothing is sent to the operator. Publish your public key wherever you publish things, and open an issue or pull request adding yourself to `record/witnesses.json` (a name, your key, and the raw URL of your `witness/` folder). The daily tick then collects your cosignatures with `contradish seal gather`, which adds only those that verify and sign a checkpoint the record issued. Being listed does not make anyone trust you; readers choose whose keys to trust:

```
python contradish/seal_check.py RECORD --witness YOUR_PUBLIC_KEY
```

The tools are three standard-library files (`seal_monitor.py`, `seal_check.py`, `ed25519.py`, and `ots.py` for anchors). Without contradish installed, copy them from the package and run `python3 seal_monitor.py setup DIR --source URL`.

### By hand

```
contradish seal keys my-witness                 # my-witness.key stays with you; the printed line is your public key
contradish seal witness https://raw.githubusercontent.com/michelejoseph/contradish/main/record --key my-witness.key
```

This checks the record, checks it extends what you cosigned last time, and prints the cosignature as one JSON line. Send that line as a pull request adding it to `record/cosignatures.jsonl`; the workflow checks it before it can merge.

## Setting it up (once, by the maintainer)

```
contradish seal keys record-operator             # record-operator.key: the record's signing key
contradish seal init-record record --key record-operator.key
git add record && git commit -m "Start the public record" && git push
```

Then add the contents of `record-operator.key` as the repository secret `CONTRADISH_RECORD_KEY`, under GitHub: Settings → Secrets and variables → Actions. Keep the file somewhere safe and off any machine an agent can read. The first scheduled run ticks the record; `workflow_dispatch` runs it at once.

If the key is ever lost, the record so far stays checkable forever, but it cannot be extended; start `record-2` and seal the old record's last anchor into it. If the key is ever exposed, say so publicly at once, and do the same. Witnesses' cosignatures of the old history still stand, and anything the leaked key signs afterwards contradicts them.

## What the record does not do

It does not make any result true. It makes every result permanent and checkable, and every attempt to change one visible.

It also does not, by itself, make contradish independent: that depends on witnesses who are, and on governance commitments (docs/GOVERNANCE.md) that only the maintainer can make.
