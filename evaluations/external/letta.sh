#!/usr/bin/env bash
# Start or stop the self-hosted Letta server used by the evaluation (after ./setup.sh).
#   ./letta.sh start [--fake]   Postgres on 127.0.0.1:5432, the official migrations, then the server on :8283
#   ./letta.sh stop
# Real runs give the server your Anthropic credential from the key file (README), in its environment only.
# Agents use LETTA_EMBEDDING (default letta/letta-free, Letta's hosted embedding endpoint: memory text is sent there
# for embedding; set LETTA_EMBEDDING to an OpenAI or local embedding handle to avoid that).
set -euo pipefail
cd "$(dirname "$0")"
BIN=$(.letta-venv/bin/python -c "import pgserver, os; print(os.path.join(os.path.dirname(pgserver.__file__), 'pginstall', 'bin'))")
PGDATA=$(pwd)/.letta-pg
URI="postgresql://letta:letta@127.0.0.1:5432/letta"
KEYFILE=${EVAL_KEY_FILE:-$HOME/.config/contradish-eval/anthropic_key}
run_pg() { if [ "$(id -u)" = "0" ]; then su pgserver -s /bin/bash -c "$*"; else bash -c "$*"; fi; }

case "${1:-}" in
  start)
    run_pg "$BIN/pg_ctl -D $PGDATA stop -m fast" >/dev/null 2>&1 || true
    run_pg "$BIN/pg_ctl -D $PGDATA -l $PGDATA/server.log -o '-h 127.0.0.1 -p 5432 -k $PGDATA' start" >/dev/null
    sleep 2
    (cd .letta-src && LETTA_PG_URI=$URI ../.letta-venv/bin/alembic upgrade head >/dev/null)
    if [ "${2:-}" = "--fake" ]; then
      nohup python3 fake_openai.py --port 8399 >/dev/null 2>&1 &
      export OPENAI_API_KEY=unused OPENAI_API_BASE=http://127.0.0.1:8399/v1
    else
      export ANTHROPIC_API_KEY="$(cat "$KEYFILE")"
    fi
    LETTA_PG_URI=$URI nohup .letta-venv/bin/letta server --port 8283 > letta-server.log 2>&1 &
    for i in $(seq 1 120); do curl -sf localhost:8283/v1/health/ >/dev/null && break; sleep 1; done
    curl -s localhost:8283/v1/health/; echo
    ;;
  stop)
    pkill -f "letta server --port 8283" || true
    pkill -f "fake_openai.py --port 8399" || true
    run_pg "$BIN/pg_ctl -D $PGDATA stop -m fast" >/dev/null 2>&1 || true
    ;;
  *) echo "usage: ./letta.sh start [--fake] | stop"; exit 2 ;;
esac
