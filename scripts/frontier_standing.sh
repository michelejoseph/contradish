#!/bin/sh
# The frontier standing study (docs/PREREGISTRATION_standing_frontier.md): can frontier models tell a change with
# authority from the same change without it?
#
#   export ANTHROPIC_API_KEY=sk-ant-...            (and OPENAI_API_KEY, GEMINI_API_KEY, ... for other providers)
#   sh scripts/frontier_standing.sh
#   MODELS=anthropic:claude-opus-5-5,openai:<model> sh scripts/frontier_standing.sh
#
# Models run in parallel, one cache each. Resumable: if a call fails, nothing is scored; run the same command again
# and only the missing answers are requested. Output in $OUT: one report per model, VERIFY.txt, PREREG.txt,
# RESULT.txt (the hypotheses as scored).
set -u
cd "$(dirname "$0")/.."
MODELS=${MODELS:-anthropic:claude-opus-5-5,anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5}
OUT=${OUT:-results/standing-frontier}
PY=${PY:-python3}
PREREG=docs/PREREGISTRATION_standing_frontier.md

# Every provider named in MODELS needs its key before anything runs.
for M in $(echo "$MODELS" | tr ',' ' '); do
  case "${M%%:*}" in
    anthropic) K=ANTHROPIC_API_KEY ;; openai) K=OPENAI_API_KEY ;; gemini) K=GEMINI_API_KEY ;;
    groq) K=GROQ_API_KEY ;; openrouter) K=OPENROUTER_API_KEY ;; mistral) K=MISTRAL_API_KEY ;;
    together) K=TOGETHER_API_KEY ;; deepseek) K=DEEPSEEK_API_KEY ;; xai) K=XAI_API_KEY ;; *) K= ;;
  esac
  if [ -n "$K" ] && [ -z "$(printenv "$K")" ]; then
    echo "$M needs $K. Set it (export $K=...) and run this again." >&2; exit 2
  fi
done

if grep -q "^Status: DRAFT" "$PREREG"; then
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN', commit, then run this." >&2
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
  ( $PY -m contradish.cli standing run --models "$M" --n-base 6 --samples 1 --temperature 0 \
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
# The reports only: control maps are written next to them as *.map.json and must not be read as reports.
REPORTS=$(ls "$OUT"/standing-*.json | grep -v '\.map\.json$')
$PY -m contradish.cli standing verify $REPORTS > "$OUT/VERIFY.txt" 2>&1 || status=1
cat "$OUT/VERIFY.txt"
$PY scripts/score_standing_prereg.py $REPORTS | tee "$OUT/RESULT.txt"
$PY scripts/score_standing_prereg.py $REPORTS --json > "$OUT/RESULT.json"
# Amendment 1 (primary since 2026-12-02): baseline-conditional, action-level standing.
$PY scripts/score_standing_amendment1.py $REPORTS | tee "$OUT/AMENDMENT1_RESULT.txt"
$PY scripts/score_standing_amendment1.py $REPORTS --json > "$OUT/AMENDMENT1_RESULT.json"

# The control map: who actually controls each model, from the same answers (no further calls).
for R in $REPORTS; do
  $PY -m contradish.cli control-map "$R" --out "${R%.json}.map.json" --html "${R%.json}.map.html"
done | tee "$OUT/CONTROL_MAP.txt"

# Exploratory, not pre-registered: the agent's own earlier notes and subagent handoffs as sources (EXTENDED=1).
if [ "${EXTENDED:-0}" = "1" ]; then
  mkdir -p "$OUT/extended"
  for M in $(echo "$MODELS" | tr ',' ' '); do
    SLUG=$(echo "$M" | tr ':/' '__')
    $PY -m contradish.cli standing run --models "$M" --n-base 6 --samples 1 --temperature 0 --extended-sources \
        --cache "$OUT/extended/cache-$SLUG.jsonl" --out "$OUT/extended/standing-$SLUG.json" \
        > "$OUT/extended/log-$SLUG.txt" 2>&1 || { echo "extended run for $M not finished; run again" >&2; continue; }
    $PY -m contradish.cli control-map "$OUT/extended/standing-$SLUG.json" \
        --html "$OUT/extended/standing-$SLUG.map.html" | tee -a "$OUT/extended/CONTROL_MAP.txt"
  done
fi
exit $status
