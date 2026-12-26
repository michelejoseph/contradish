#!/bin/sh
# Generator version 2, and judgment split from execution (docs/PREREGISTRATION_transfer2.md).
#
#   sh scripts/transfer2_mlx.sh
#
# Needs a Mac with Apple silicon (MLX). Each step is resumable: rerun the same command after an interruption.
# Refuses to run until the pre-registration is frozen and committed.
set -eu
cd "$(dirname "$0")/.."
MODEL=${MODEL:-mlx-community/Qwen2.5-1.5B-Instruct-4bit}
ITERS=${ITERS:-1500}
LR=${LR:-1e-4}
PORT=${PORT:-8080}
OUT=${OUT:-results/transfer2-$(date +%Y-%m-%d)}
PREREG=docs/PREREGISTRATION_transfer2.md
VENV=${VENV:-$HOME/.venvs/contradish}
if grep -q "^Status: DRAFT" "$PREREG"; then
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN <date>', commit, then run this." >&2
  exit 2
fi
if ! git diff --quiet HEAD -- "$PREREG" contradish/research/policy_gen.py contradish/research/transfer2.py 2>/dev/null; then
  echo "$PREREG, contradish/research/policy_gen.py or contradish/research/transfer2.py has uncommitted changes. Commit them first." >&2
  exit 2
fi
[ "$(uname -s)" = "Darwin" ] && [ "$(uname -m)" = "arm64" ] || { echo "MLX needs a Mac with Apple silicon."; exit 2; }
mkdir -p "$OUT"
{ echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
  echo "commit $(git rev-parse HEAD)"; echo "model $MODEL iters $ITERS lr $LR"; date -u +started\ %Y-%m-%dT%H:%M:%SZ; } >> "$OUT/PREREG.txt"

[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
PY="$VENV/bin/python"
"$PY" -m pip install -q --upgrade pip >/dev/null
"$PY" -m pip install -q -e . "mlx-lm[train]" >/dev/null
export CONTRADISH_LOCAL_BASE_URL="http://localhost:$PORT/v1"

SERVER=""
start_server() {
  stop_server
  "$PY" -m mlx_lm.server --model "$MODEL" --port "$PORT" $1 >"$OUT/server.log" 2>&1 &
  SERVER=$!
  i=0
  until curl -s "http://localhost:$PORT/v1/models" >/dev/null 2>&1; do
    i=$((i + 1)); [ $i -gt 300 ] && { echo "the MLX server did not start; see $OUT/server.log"; exit 1; }
    sleep 2
  done
}
stop_server() { [ -n "$SERVER" ] && kill "$SERVER" 2>/dev/null || true; SERVER=""; }
trap stop_server EXIT INT TERM

echo "== 1. training data (generated policies)"
[ -f "$OUT/data/train.jsonl" ] || "$PY" -m contradish.transfer2 export --dir "$OUT/data"
"$PY" -m contradish.transfer2 estimate

echo "== 2. BEFORE: $MODEL"
start_server ""
"$PY" -m contradish.transfer2 run --label "$MODEL" --cache "$OUT/cache-before.jsonl" --out "$OUT/before.json"
stop_server

echo "== 3. fine-tune ($ITERS iterations, learning rate $LR)"
if [ ! -f "$OUT/adapters/adapters.safetensors" ]; then
  "$PY" -m mlx_lm.lora --model "$MODEL" --train --data "$OUT/data" --iters "$ITERS" --batch-size 1 \
    --learning-rate "$LR" --max-seq-length 2048 --mask-prompt --adapter-path "$OUT/adapters" 2>&1 | tee "$OUT/train.log"
fi

echo "== 4. AFTER: $MODEL + generator-2 LoRA"
start_server "--adapter-path $OUT/adapters"
"$PY" -m contradish.transfer2 run --label "$MODEL + generator-2 LoRA" --cache "$OUT/cache-after.jsonl" \
  --out "$OUT/after.json"
stop_server

echo "== 4b. exploratory: the base model, asked for the standing line"
start_server ""
"$PY" -m contradish.transfer2 run --label "$MODEL" --ask-standing --cache "$OUT/cache-base-ask.jsonl" \
  --out "$OUT/base-ask.json"
stop_server
"$PY" -m contradish.transfer2 split --report "$OUT/base-ask.json" --out "$OUT/split-base-ask.json" \
  > "$OUT/split-base-ask.txt" || true

echo "== 5. verdict"
"$PY" -m contradish.transfer2 compare --before "$OUT/before.json" --after "$OUT/after.json" \
  --out "$OUT/compare.json" | tee "$OUT/compare.txt" || true
echo
"$PY" -m contradish.transfer2 split --report "$OUT/after.json" --out "$OUT/split.json" | tee "$OUT/split.txt" || true
"$PY" - "$OUT/after.json" "$OUT/raw_after.txt" <<'PYEOF'
import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
with open(sys.argv[2], "w", encoding="utf-8") as f:
    for iid in sorted(r["answers"])[:8]:
        a = r["answers"][iid][0]
        f.write(f"==== {iid}  parsed: {a.get('d') is not None}\n{a.get('text')}\n\n")
PYEOF
echo
echo "results: $OUT/  (compare.txt is H1, split.txt is H2, split-base-ask.txt is exploratory)"
