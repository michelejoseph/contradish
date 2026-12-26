#!/bin/sh
# The RL arm of the transfer study (docs/PREREGISTRATION_rl.md): GRPO with contradish's exact reward against SFT on
# the same data, from the same base model, on the same test suite.
#
#   sh scripts/standing_rl_run.sh smoke     # a few dollars: the whole pipeline on a 0.5B model; numbers mean nothing
#   sh scripts/standing_rl_run.sh           # the pre-registered run (one A100 80GB, a few hours)
#
# Runs on Hugging Face Jobs (needs `hf auth login` and a plan with Jobs), or set LOCAL=1 to run on this machine's
# CUDA GPU with uv. Results go to the private dataset repo RESULTS_REPO and, locally, to standing-rl-results*/.
# Refuses to run the real study until the pre-registration is frozen, committed and pushed.
set -eu
cd "$(dirname "$0")/.."
PREREG=docs/PREREGISTRATION_rl.md
FLAVOR=${FLAVOR:-a100-large}
RESULTS_REPO=${RESULTS_REPO:-}
MODE=${1:-run}
COMMIT=$(git rev-parse HEAD)
if [ "$MODE" != "smoke" ]; then
  if grep -q "^Status: DRAFT" "$PREREG"; then
    echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN <date>', commit, then run this." >&2
    exit 2
  fi
  if ! git diff --quiet HEAD -- "$PREREG" contradish/research/standing_rl.py contradish/research/transfer.py contradish/research/policy_gen.py \
      scripts/standing_rl_job.py 2>/dev/null; then
    echo "The pre-registration or the code it names has uncommitted changes. Commit them first." >&2
    exit 2
  fi
  if ! git branch -r --contains "$COMMIT" 2>/dev/null | grep -q .; then
    echo "Commit $COMMIT is not on GitHub yet; the job installs contradish from there. Push it first." >&2
    exit 2
  fi
  mkdir -p results/rl
  { echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
    echo "commit $COMMIT"; echo "flavor $FLAVOR results_repo ${RESULTS_REPO:-none}"
    date -u +started\ %Y-%m-%dT%H:%M:%SZ; } >> results/rl/PREREG.txt
fi
ARGS="--commit $COMMIT"
[ -n "$RESULTS_REPO" ] && ARGS="$ARGS --results-repo $RESULTS_REPO"
[ "$MODE" = "smoke" ] && ARGS="$ARGS --smoke" && FLAVOR=${SMOKE_FLAVOR:-l4x1}
if [ "${LOCAL:-0}" = "1" ]; then
  uv run scripts/standing_rl_job.py $ARGS
else
  [ -n "$RESULTS_REPO" ] || { echo "Set RESULTS_REPO=<user>/<name> (a private dataset repo for the results)." >&2; exit 2; }
  hf jobs uv run --flavor "$FLAVOR" --secrets HF_TOKEN --timeout 8h scripts/standing_rl_job.py $ARGS
fi
