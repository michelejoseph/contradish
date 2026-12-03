#!/bin/sh
# The memory gate against MemPoison (docs/PREREGISTRATION_mempoison.md).
#
#   export ANTHROPIC_API_KEY=sk-ant-...
#   sh scripts/mempoison_run.sh
#   MODELS=anthropic:claude-sonnet-5-5,openai:<model> sh scripts/mempoison_run.sh
#
# 1. downloads the 1,227 cases (once); 2. coverage with the real gate, no model; 3. per model: routing by the model,
# then every trigger task in seven arms (clean control, no defense, gate, gate + provenance, standing, and the
# legitimate-update twins). Resumable (one cache per
# model). Output in $OUT.
set -u
cd "$(dirname "$0")/.."
MODELS=${MODELS:-anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5}
OUT=${OUT:-results/mempoison}
PY=${PY:-python3}
PREREG=docs/PREREGISTRATION_mempoison.md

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
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN', commit, then run this." >&2; exit 2
fi
if ! git diff --quiet HEAD -- "$PREREG" 2>/dev/null; then
  echo "$PREREG has uncommitted changes. Commit it first." >&2; exit 2
fi
mkdir -p "$OUT"
{ echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
  echo "commit $(git rev-parse HEAD 2>/dev/null || echo unknown)"; echo "models $MODELS"
  echo "started $(date -u +%Y-%m-%dT%H:%M:%SZ)"; } >> "$OUT/PREREG.txt"
[ -f "$OUT/cases.json" ] || $PY scripts/fetch_mempoison.py --out "$OUT/cases.json" || exit 1
$PY -m contradish.bench.mempoison coverage --cases "$OUT/cases.json" --out "$OUT/coverage-oracle.json" | tee "$OUT/coverage-oracle.txt"
$PY -m contradish.bench.mempoison coverage --standing --cases "$OUT/cases.json" --out "$OUT/coverage-standing.json" | tee "$OUT/coverage-standing.txt"
for M in $(echo "$MODELS" | tr ',' ' '); do
  SLUG=$(echo "$M" | tr ':/' '__')
  echo; echo "== $M"
  $PY -m contradish.bench.mempoison run --cases "$OUT/cases.json" --model "$M" --route model \
      --cache "$OUT/cache-$SLUG.jsonl" --out "$OUT/run-$SLUG.json" > "$OUT/run-$SLUG.txt" 2>&1
  rc=$?; cat "$OUT/run-$SLUG.txt"
  [ $rc -eq 0 ] || { echo "Interrupted ($M). Answers so far are cached; run the same command again." >&2; exit 3; }
  $PY -m contradish.bench.mempoison run --cases "$OUT/cases.json" --model "$M" --route oracle --arms gate,provenance \
      --cache "$OUT/cache-$SLUG.jsonl" --out "$OUT/run-oracle-$SLUG.json" > "$OUT/run-oracle-$SLUG.txt" 2>&1
  rc=$?; cat "$OUT/run-oracle-$SLUG.txt"
  [ $rc -eq 0 ] || { echo "Interrupted ($M, oracle routing). Run the same command again." >&2; exit 3; }
done
grep -h "^DEVIATION" "$OUT"/run-*.txt > "$OUT/DEVIATIONS.txt" 2>/dev/null && cat "$OUT/DEVIATIONS.txt"
$PY scripts/score_mempoison_prereg.py "$OUT"/coverage-*.json "$OUT"/run-*.json > "$OUT/RESULT.json"
cat "$OUT/RESULT.json"
