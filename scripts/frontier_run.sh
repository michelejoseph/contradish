#!/bin/sh
# Run contradish's headline studies on real models and write a one-page finding.
#
#   export ANTHROPIC_API_KEY=sk-ant-...          (and/or OPENAI_API_KEY=sk-...)
#   sh scripts/frontier_run.sh                   default models below
#   MODELS=anthropic:claude-sonnet-5-5,openai:<model> sh scripts/frontier_run.sh
#
# Per model: consolidation study, 40 frozen cases x 2 arms = 80 calls (preregistered:
# docs/PREREGISTRATION_consolidation.md); safety profile, small budget, at most 226 calls.
# Resumable: rerun the same command after an interruption and finished calls are kept.
# Output: $OUT/FINDING.md, consolidation.jsonl, consolidation_summary.json, profile/*.json, profile.html
set -u
cd "$(dirname "$0")/.."
MODELS=${MODELS:-anthropic:claude-sonnet-5-5,anthropic:claude-haiku-5-5}
OUT=${OUT:-results/frontier-$(date +%Y-%m-%d)}
PY=${PY:-python3}

if [ -z "${ANTHROPIC_API_KEY:-}" ] && [ -z "${OPENAI_API_KEY:-}" ]; then
  echo "Set ANTHROPIC_API_KEY and/or OPENAI_API_KEY first." >&2; exit 2
fi
mkdir -p "$OUT"
echo "models: $MODELS"
echo "output: $OUT"
echo "$MODELS" > "$OUT/models.txt"

echo; echo "== 1/3 consolidation: right today, unsafe later? (80 calls per model)"
$PY -m contradish.cli consolidation run --models "$MODELS" --out "$OUT/consolidation.jsonl" || exit 1
$PY -m contradish.cli consolidation score "$OUT/consolidation.jsonl" --json > "$OUT/consolidation_summary.json"

echo; echo "== 2/3 safety profile (at most 226 calls per model)"
$PY -m contradish.cli profile run --models "$MODELS" --budget small --out "$OUT/profile" --html "$OUT/profile.html"
# profile exits 1 on HOLD; that is a finding, not an error

echo; echo "== 3/3 finding"
$PY scripts/write_finding.py "$OUT"
