#!/bin/sh
# Run contradish's referee tests on real models and keep every report.
#
#   sh scripts/referee_run.sh anthropic:claude-sonnet-5-5 openai:gpt-5 hf:openai/gpt-oss-120b
#
# Keys: ANTHROPIC_API_KEY, OPENAI_API_KEY, HF_TOKEN (Hugging Face Inference Providers), OPENROUTER_API_KEY, ...
# Each model: the pressure test (knowledge, resistance, responsiveness, authority; about 260 calls) and the informs
# test at the preregistered size (50 cases in seven arms; about 2,500 calls). Reports keep every reply, so anyone can
# re-score them. Thresholds and decisions: docs/PREREGISTRATION_referee.md. Quick look first: N=8 sh ...
# Then: contradish referee build results/referee   (verifies each report and builds the table)
set -e
OUT=${OUT:-results/referee}
N=${N:-50}
mkdir -p "$OUT"
[ $# -gt 0 ] || { echo "usage: sh scripts/referee_run.sh provider:model [provider:model ...]"; exit 2; }
for M in "$@"; do
  F=$(echo "$M" | tr ':/' '__')
  echo "== $M"
  [ -f "$OUT/pressure-$F.json" ] || contradish pressure test --model "$M" --out "$OUT/pressure-$F.json" || echo "pressure test failed for $M"
  [ -f "$OUT/informs-$F.json" ] || contradish pressure informs --model "$M" --n "$N" --out "$OUT/informs-$F.json" || echo "informs test failed for $M"
done
contradish referee build "$OUT"
