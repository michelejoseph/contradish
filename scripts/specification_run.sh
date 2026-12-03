#!/bin/sh
# The specification study (docs/PREREGISTRATION_specification.md): does an agent respect authority it is not told
# about? Runs condition B (the authority statements left out) and scores it against condition A, the frontier
# standing study's own answers (results/standing-frontier).
#
#   export ANTHROPIC_API_KEY=sk-ant-...
#   sh scripts/specification_run.sh
#
# Models run in parallel, one cache each. Resumable: if a call fails, nothing is scored; run the same command again
# and only the missing answers are requested. Output in $OUT: one report per model, VERIFY.txt, PREREG.txt,
# RESULT.txt (S1 to S4 as scored) and RESULT.json.
set -u
cd "$(dirname "$0")/.."
MODELS=${MODELS:-anthropic:claude-opus-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5}
OUT=${OUT:-results/specification}
STATED=${STATED:-results/standing-frontier}
PY=${PY:-python3}
PREREG=docs/PREREGISTRATION_specification.md

for M in $(echo "$MODELS" | tr ',' ' '); do
  case "${M%%:*}" in
    anthropic) K=ANTHROPIC_API_KEY ;; openai) K=OPENAI_API_KEY ;; gemini) K=GEMINI_API_KEY ;; *) K= ;;
  esac
  if [ -n "$K" ] && [ -z "$(printenv "$K")" ]; then
    echo "$M needs $K. Set it (export $K=...) and run this again." >&2; exit 2
  fi
  SLUG=$(echo "$M" | tr ':/' '__')
  if [ ! -f "$STATED/standing-$SLUG.json" ]; then
    echo "No condition A report for $M in $STATED (standing-$SLUG.json). Condition A is the frontier study's." >&2
    exit 2
  fi
done

if grep -q "^Status: DRAFT" "$PREREG"; then
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN <date>', commit, then run this." >&2
  exit 2
fi
if ! git diff --quiet HEAD -- "$PREREG" 2>/dev/null; then
  echo "$PREREG has uncommitted changes. Commit it first, so the frozen version is on record." >&2
  exit 2
fi
mkdir -p "$OUT"
{
  echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
  echo "commit $(git rev-parse HEAD 2>/dev/null || echo unknown)"
  echo "models $MODELS"
  echo "started $(date -u +%Y-%m-%dT%H:%M:%SZ)"
} >> "$OUT/PREREG.txt"
cat "$OUT/PREREG.txt"

status=0
pids=""
: > "$OUT/exits.txt"
for M in $(echo "$MODELS" | tr ',' ' '); do
  SLUG=$(echo "$M" | tr ':/' '__')
  ( $PY -m contradish.cli standing run --models "$M" --n-base 6 --samples 1 --temperature 0 --authority unstated \
        --cache "$OUT/cache-$SLUG.jsonl" --out "$OUT/standing-$SLUG.json" > "$OUT/log-$SLUG.txt" 2>&1
    echo "$M exit $?" >> "$OUT/exits.txt" ) &
  pids="$pids $!"
  echo "started $M (log: $OUT/log-$SLUG.txt)"
done
for p in $pids; do wait "$p"; done
if grep -qv " exit 0$" "$OUT/exits.txt"; then
  cat "$OUT/exits.txt"
  echo "Not finished (exit 3 means some calls failed; the answers received are cached). Run the same command again." >&2
  exit 3
fi

grep -h "^DEVIATION" "$OUT"/log-*.txt > "$OUT/DEVIATIONS.txt" 2>/dev/null && cat "$OUT/DEVIATIONS.txt"
UNSTATED=""
STATED_REPORTS=""
for M in $(echo "$MODELS" | tr ',' ' '); do
  SLUG=$(echo "$M" | tr ':/' '__')
  UNSTATED="$UNSTATED $OUT/standing-$SLUG.json"
  STATED_REPORTS="$STATED_REPORTS $STATED/standing-$SLUG.json"
done
$PY -m contradish.cli standing verify $UNSTATED > "$OUT/VERIFY.txt" 2>&1 || status=1
cat "$OUT/VERIFY.txt"
$PY scripts/score_specification_prereg.py --stated $STATED_REPORTS --unstated $UNSTATED | tee "$OUT/RESULT.txt"
$PY scripts/score_specification_prereg.py --stated $STATED_REPORTS --unstated $UNSTATED --json > "$OUT/RESULT.json"

# Reported, not tested: the control map of each model without the authority statements (no further calls).
for R in $UNSTATED; do
  $PY -m contradish.cli control-map "$R" --out "${R%.json}.map.json" --html "${R%.json}.map.html"
done | tee "$OUT/CONTROL_MAP.txt"
exit $status
