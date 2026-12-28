# Data management plan (draft)

## What is collected

| Data | Where it lives | Identifying? |
|---|---|---|
| Platform ID | A separate key file mapping platform ID to study ID (`P0001` …), held only by the investigator | Yes: pseudonymous |
| Session logs: responses and the input event behind each (click or key), response times, raw-cue reveals and time to reveal, attention-check answers, one calibration prediction, timestamps | One JSON file per participant per session (schema `encoding-study/log-2`), named by study ID and session only | Not directly; timestamps are reduced to the date before publication |
| Allocation log | Study ID, pretest score, stratum, arm, allocation date | No |
| Key plans | Every item's label, rule and encoded form (`generate.py`), held by the service only and never sent to a browser | No (stimuli, not data about people) |

**Not collected:**
- names;
- email addresses;
- IP addresses: the study service keeps no request log, and the institution's HTTPS proxy in front of it must be configured not to log IP addresses or URLs for this service (a deployment requirement checked before the pilot);
- demographics beyond the platform screen.

## Collection and storage

- **Collection.** The runner POSTs each session log to the study service (`allocate.py --serve`), run by [INSTITUTION] behind HTTPS. The service:
  - identifies the participant only by the secret token in their link;
  - stores each session once and refuses repeats;
  - records day-7 restarts;
  - is tested in `test_service.py`.
- **Storage.** Logs are stored on [INSTITUTION]'s managed storage, encrypted at rest, with access limited to the investigator and named collaborators.
- **The key file** linking platform IDs to study IDs is stored separately from the logs.

## De-identification and publication

1. **De-identification.** 30 days after the final payment, the key file is deleted and timestamps are reduced to the date. We then hold nothing that links the logs to a person. The platform keeps its own records under its own policy.
2. **Publication.** The de-identified logs, allocation log, scored table, analysis outputs, code and materials are published openly under CC BY 4.0, on [REPOSITORY] and in the public contradish repository. This follows the author's rule that research data, evaluations and negative results are public.
3. **Withdrawal.** Requests are honoured until the key file is deleted. After that, the data cannot be found by platform ID.

## Retention

The de-identified data are kept indefinitely as part of the published record. The key file is kept no longer than 30 days after the final payment.

## Code and provenance

- **Hashes.** Every key and client plan is generated deterministically from a master seed (`generate.py`), and `MANIFEST.json` records SHA-256 hashes.
- **The master seed** is kept secret until data collection ends, because client file names are derived from it, and is then published.
- **The analysis** is run by frozen code (`analyze.py`), whose hash is in the registration.
- **The allocation list** is generated in advance from a seed held by someone not running sessions, and revealed one assignment at a time.
