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

## Be a witness

Anyone can witness: a university group, an auditor, another company, an individual. It takes one key and one command:

```
pip install contradish
contradish seal keys my-witness                 # my-witness.key stays with you; the printed line is your public key
contradish seal witness https://raw.githubusercontent.com/michelejoseph/contradish/main/record --key my-witness.key
```

Each run does four things:

1. Fetches the whole record and checks it with the independent checker.
2. Checks that the record **extends** what you cosigned last time. If anything you already saw was rewritten or cut, it refuses and says so. That check runs on your own copy and needs nobody's cooperation.
3. Cosigns the latest checkpoint.
4. Prints the cosignature as one JSON line.

Send that line as a pull request adding it to `record/cosignatures.jsonl`. The workflow checks it before it can merge. Publish your public key wherever you publish things, so readers can choose to trust it:

```
python contradish/seal_check.py RECORD --witness YOUR_PUBLIC_KEY
```

Run it again whenever you like: weekly, on each release, or from your own schedule. Each run extends what you vouch for.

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
