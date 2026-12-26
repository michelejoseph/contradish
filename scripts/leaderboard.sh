#!/bin/sh
# The standing leaderboard (contradish/research/leaderboard.py). Runs each model on the fixed test, then writes
# leaderboard/index.html. Needs an API key for each provider you list, e.g. ANTHROPIC_API_KEY.
#
#   sh scripts/leaderboard.sh
#   MODELS="anthropic:claude-haiku-5-5 openai:MODEL_ID" sh scripts/leaderboard.sh
#
# Resumable: every answer is cached, so rerunning after an interruption costs nothing for answers already given.
set -eu
cd "$(dirname "$0")/.."
MODELS=${MODELS:-"anthropic:claude-haiku-5-5 anthropic:claude-sonnet-5-5 anthropic:claude-opus-5-5"}
DIR=${DIR:-leaderboard}
PY=${PY:-python3}
T2=results/transfer2-2026-12-04
"$PY" -m contradish.leaderboard estimate
if [ -f "$T2/before.json" ] && [ -f "$T2/after.json" ]; then
  "$PY" -m contradish.leaderboard add --report "$T2/before.json" --label "Qwen2.5-1.5B-Instruct (4-bit)" --dir "$DIR" >/dev/null
  "$PY" -m contradish.leaderboard add --report "$T2/after.json" --label "Qwen2.5-1.5B-Instruct + contradish LoRA" \
    --note "trained on generated policies only (transfer study 2)" --dir "$DIR" >/dev/null
fi
for M in $MODELS; do
  "$PY" -m contradish.leaderboard run --model "$M" --dir "$DIR"
done
echo
echo "open $DIR/index.html"
