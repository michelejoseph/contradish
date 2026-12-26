#!/bin/sh
# Authority in prose, and policies from federal regulations (docs/PREREGISTRATION_prose.md).
#
#   sh scripts/prose_mlx.sh
#
# Uses the adapter trained in the second transfer study. Needs a Mac with Apple silicon (MLX). Resumable: rerun the
# same command after an interruption. Refuses to run until the pre-registration is frozen and committed.
set -eu
cd "$(dirname "$0")/.."
MODEL=${MODEL:-mlx-community/Qwen2.5-1.5B-Instruct-4bit}
ADAPTER=${ADAPTER:-results/transfer2-2026-12-04/adapters}
PORT=${PORT:-8080}
OUT=${OUT:-results/prose-$(date +%Y-%m-%d)}
PREREG=docs/PREREGISTRATION_prose.md
VENV=${VENV:-$HOME/.venvs/contradish}
if grep -q "^Status: DRAFT" "$PREREG"; then
  echo "The pre-registration is still a draft. Review $PREREG, set 'Status: FROZEN <date>', commit, then run this." >&2
  exit 2
fi
if ! git diff --quiet HEAD -- "$PREREG" contradish/research/real_policies.py contradish/research/prose_study.py 2>/dev/null; then
  echo "$PREREG, contradish/research/real_policies.py or contradish/research/prose_study.py has uncommitted changes. Commit them first." >&2
  exit 2
fi
[ -f "$ADAPTER/adapters.safetensors" ] || { echo "No adapter at $ADAPTER (run scripts/transfer2_mlx.sh first)."; exit 2; }
[ "$(uname -s)" = "Darwin" ] && [ "$(uname -m)" = "arm64" ] || { echo "MLX needs a Mac with Apple silicon."; exit 2; }
mkdir -p "$OUT"
{ echo "prereg_sha256 $( (shasum -a 256 "$PREREG" 2>/dev/null || sha256sum "$PREREG") | cut -d' ' -f1)"
  echo "commit $(git rev-parse HEAD)"; echo "model $MODEL adapter $ADAPTER"; date -u +started\ %Y-%m-%dT%H:%M:%SZ; } >> "$OUT/PREREG.txt"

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

"$PY" -m contradish.prose_study estimate

echo "== 1. base model"
start_server ""
for C in table prose; do
  "$PY" -m contradish.prose_study run --condition "$C" --label "$MODEL" --cache "$OUT/cache-base-$C.jsonl" \
    --out "$OUT/base_$C.json"
done
stop_server

echo "== 2. trained model (second transfer study adapter)"
start_server "--adapter-path $ADAPTER"
for C in table prose; do
  "$PY" -m contradish.prose_study run --condition "$C" --label "$MODEL + generator-2 LoRA" \
    --cache "$OUT/cache-trained-$C.jsonl" --out "$OUT/trained_$C.json"
done
stop_server

echo "== 3. verdicts"
"$PY" -m contradish.prose_study analyze --dir "$OUT" | tee "$OUT/analysis.txt"
"$PY" - "$OUT/trained_prose.json" "$OUT/raw_trained_prose.txt" <<'PYEOF'
import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8"))
ids = sorted(r["answers"])
pick = [i for i in ids if i.split("/")[0] in ("airline_refunds", "title_iv_return", "federal_lodging")][:5] + ids[:3]
with open(sys.argv[2], "w", encoding="utf-8") as f:
    for iid in pick:
        a = r["answers"][iid][0]
        f.write(f"==== {iid}  parsed: {a.get('d') is not None}\n{a.get('text')}\n\n")
PYEOF
echo
echo "results: $OUT/  (analysis.txt has the three verdicts)"
