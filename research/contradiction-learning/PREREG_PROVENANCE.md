# Provenance of the preregistration

This file records what can be checked about when the preregistration (`PREREG.md`) was written, relative to the main results. It also says plainly what cannot be checked.

## The frozen document

- **Development repository:** private. The full history is available to a reviewer on request.
- **Commit that froze the preregistration:** `6378fdede3c715529cfbb98468d0c537a379473e`, message "Step 4-6 code and frozen preregistration (before main seeds)".
- **Commit time (git author and committer):** 2026-12-26T21:47:02-07:00, which is 2026-12-27T04:47:02Z.
- **Tree of that commit:** `bdcd9cce9440bcedcb0115179c3ccb8244020d76`.
- **`PREREG.md` at that commit:** git blob `db592aba8be422f79ef94123c8f71ae77678ac6d`, SHA-256 `7af7e7b020f4f15037c6d06bd53cd7f24a4d34bcb56e3b2d3935d77a889c2c1e`.
- **The published copy:** `PREREG.md` in this folder is byte-identical to that blob, so anyone can check this with `git hash-object PREREG.md` or `sha256sum PREREG.md`.
- **The code frozen with it:**
  - `lab/worlds.py`: blob `3bf083ce3838ad123e27e3dfa1f2f29fae527862`, unchanged since.
  - `lab/query_learners.py`: blob `566be86f0bf5c4c009d611708b2f20b82e5057c6`, unchanged since.
  - `lab/passive.py`: frozen blob `19000f607482899d49a0d2966147f9d6ffad72db`.
  - `lab/run_main.py`: frozen blob `b47ff7c99f37ba1e3a185d5087be2c1832329cd7`.
- **Later changes to the code:** only the Reptile baseline, added after the main results (30 lines added; 2 changed only to register the new learner). `passive.py` now differs from the frozen version only by that addition, and `run_main.py` likewise. None of the preregistered learners or analyses changed.

## Timeline

All times are UTC.

| Time | Event | Source |
|---|---|---|
| 04:41:27 | Commit `3b0008a`: prior-work map and diagnostic | git |
| 04:46:05 | Pilot of the sample learners, development seed 999 only | compute-service task record |
| 04:47:02 | **Commit `6378fde`: preregistration frozen** | git |
| 04:47:31 | Main experiment submitted (seeds 0–4) | compute-service task record |
| 04:48:32 | Commit `311d869`: first main results (query learners) | git |
| 04:51:55 | Commit `0a893ac`: independent check on seeds 10–14 | git |
| 05:04:20 | Main experiment finished (sample learners) | compute-service task record |
| 2026-12-27 16:31 | Private repository first pushed to GitHub | GitHub |

The compute-service task records are timestamps assigned by the service that ran the code, outside the git repository. They show the main experiment was submitted 29 seconds after the preregistration commit, and that no main-seed run happened before it.

## What this does and does not establish

- **Git timestamps are written by the committer.** On their own they prove nothing to an outsider.
- **The compute-service records** are kept by the service, not the researcher. They are visible in the research session's logs and can be shown to a reviewer, but there is no public, independently verifiable copy.
- **The first push to GitHub** came after the results, so GitHub's records give no independent evidence that the preregistration came first.
- **No independent timestamp was obtained when the document was frozen:** no OSF registration, no OpenTimestamps proof, no public commit.

**The honest summary:** the ordering is documented and internally consistent, but it cannot be independently verified. Readers should weigh the preregistration with that in mind.

## For future confirmatory studies

Each confirmatory study will be registered on OSF before any confirmatory run. The registration will carry the frozen analysis code, its hashes and the decision rules, and the OSF registration link will be given in the write-up.
