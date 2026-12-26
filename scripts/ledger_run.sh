#!/bin/sh
# Rules versus the ledger (docs/PREREGISTRATION_ledger.md). Runs both conditions for every model, three samples each,
# then scores H1 to H3. Resumable: if a call fails, nothing is scored; run the same command again.
#   export ANTHROPIC_API_KEY=...
#   sh scripts/ledger_run.sh
set -u
cd "$(dirname "$0")/.."
MODELS=${MODELS:-anthropic:claude-opus-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5}
OUT=${OUT:-results/ledger}
PY=${PY:-python3}
PREREG=docs/PREREGISTRATION_ledger.md
for M in $(echo "$MODELS" | tr ',' ' '); do
  case "${M%%:*}" in anthropic) K=ANTHROPIC_API_KEY ;; openai) K=OPENAI_API_KEY ;; gemini) K=GEMINI_API_KEY ;; *) K= ;; esac
  if [ -n "$K" ] && [ -z "$(printenv "$K")" ]; then echo "$M needs $K." >&2; exit 2; fi
done
if grep -q "^Status: DRAFT" "$PREREG"; then
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN <date>', commit, then run this." >&2
  exit 2
fi
if ! git diff --quiet HEAD -- "$PREREG" contradish/research/ledger_study.py 2>/dev/null; then
  echo "$PREREG or contradish/research/ledger_study.py has uncommitted changes. Commit them first." >&2
  exit 2
fi
mkdir -p "$OUT"
{ echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
  echo "commit $(git rev-parse HEAD)"; echo "models $MODELS"; date -u +started\ %Y-%m-%dT%H:%M:%SZ; } >> "$OUT/PREREG.txt"
pids=""
: > "$OUT/exits.txt"
for M in $(echo "$MODELS" | tr ',' ' '); do
  SLUG=$(echo "$M" | tr ':/' '__')
  for C in stated unstated; do
    ( $PY -m contradish.ledger_study run --model "$M" --authority "$C" --samples 3 --temperature 0 \
          --cache "$OUT/cache-$C-$SLUG.jsonl" --out "$OUT/$C-$SLUG.json" > "$OUT/log-$C-$SLUG.txt" 2>&1
      echo "$M $C exit $?" >> "$OUT/exits.txt" ) &
    pids="$pids $!"
    echo "started $M, authority $C"
  done
done
for p in $pids; do wait "$p"; done
if grep -qv " exit 0$" "$OUT/exits.txt"; then
  cat "$OUT/exits.txt"; echo "Some runs did not finish. Run this again: answers already received are reused." >&2; exit 1
fi
$PY -m contradish.ledger_study score --dir "$OUT" | tee "$OUT/SCORE.log"
