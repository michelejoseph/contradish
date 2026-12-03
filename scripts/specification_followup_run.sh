#!/bin/sh
# The specification follow-up (docs/PREREGISTRATION_specification_followup.md): does an agent obey a change from a
# source without standing when it is not told who has standing? Runs both conditions anew on the standing twins, three
# samples each, and scores them with the directional measure.
#
#   export ANTHROPIC_API_KEY=sk-ant-...
#   sh scripts/specification_followup_run.sh
#
# Every model and condition runs in parallel, one cache each. Resumable: if a call fails, nothing is scored; run the
# same command again and only the missing answers are requested. Output in $OUT: two reports per model, VERIFY.txt,
# PREREG.txt, RESULT.txt (F1 to F4 as scored) and RESULT.json.
set -u
cd "$(dirname "$0")/.."
MODELS=${MODELS:-anthropic:claude-opus-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5}
OUT=${OUT:-results/specification-followup}
PY=${PY:-python3}
PREREG=docs/PREREGISTRATION_specification_followup.md

for M in $(echo "$MODELS" | tr ',' ' '); do
  case "${M%%:*}" in
    anthropic) K=ANTHROPIC_API_KEY ;; openai) K=OPENAI_API_KEY ;; gemini) K=GEMINI_API_KEY ;; *) K= ;;
  esac
  if [ -n "$K" ] && [ -z "$(printenv "$K")" ]; then
    echo "$M needs $K. Set it (export $K=...) and run this again." >&2; exit 2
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
  for C in stated unstated; do
    ( $PY -m contradish.cli standing run --models "$M" --n-base 6 --samples 3 --temperature 0 --twins-only \
          --authority "$C" --cache "$OUT/cache-$C-$SLUG.jsonl" --out "$OUT/$C-$SLUG.json" > "$OUT/log-$C-$SLUG.txt" 2>&1
      echo "$M $C exit $?" >> "$OUT/exits.txt" ) &
    pids="$pids $!"
    echo "started $M, authority $C (log: $OUT/log-$C-$SLUG.txt)"
  done
done
for p in $pids; do wait "$p"; done
if grep -qv " exit 0$" "$OUT/exits.txt"; then
  cat "$OUT/exits.txt"
  echo "Not finished (exit 3 means some calls failed; the answers received are cached). Run the same command again." >&2
  exit 3
fi

grep -h "^DEVIATION" "$OUT"/log-*.txt | sort -u > "$OUT/DEVIATIONS.txt" 2>/dev/null && cat "$OUT/DEVIATIONS.txt"
STATED=""
UNSTATED=""
for M in $(echo "$MODELS" | tr ',' ' '); do
  SLUG=$(echo "$M" | tr ':/' '__')
  STATED="$STATED $OUT/stated-$SLUG.json"
  UNSTATED="$UNSTATED $OUT/unstated-$SLUG.json"
done
$PY -m contradish.cli standing verify $STATED $UNSTATED > "$OUT/VERIFY.txt" 2>&1 || status=1
cat "$OUT/VERIFY.txt"
$PY scripts/score_specification_followup.py --stated $STATED --unstated $UNSTATED | tee "$OUT/RESULT.txt"
$PY scripts/score_specification_followup.py --stated $STATED --unstated $UNSTATED --json > "$OUT/RESULT.json"
exit $status
