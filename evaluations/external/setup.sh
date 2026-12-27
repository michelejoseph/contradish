#!/usr/bin/env bash
# Set up the external evaluation from a clean machine (macOS or Linux). Needs python3.12+, git, curl and uv
# (https://docs.astral.sh/uv/; `pip install uv` works). Nothing here needs a provider credential.
#
#   ./setup.sh            OPA, the Mem0/LangMem environment, and the Letta server with its own Postgres
#   ./setup.sh --no-letta OPA and the Mem0/LangMem environment only
set -euo pipefail
cd "$(dirname "$0")"
HERE=$(pwd)
ROOT=$(cd ../.. && pwd)
OPA_VERSION=v1.23.3
LETTA_VERSION=0.16.8          # the last PyPI release of the self-hosted Letta server (later "letta" is Letta Code)
LETTA_DATE=2026-05-15         # resolve Letta's dependencies as of its release, or newer packages break it

# ---- OPA: a pinned static binary
mkdir -p bin
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) OPA_ASSET=opa_darwin_arm64_static ;;
  Darwin-x86_64) OPA_ASSET=opa_darwin_amd64 ;;
  Linux-x86_64) OPA_ASSET=opa_linux_amd64_static ;;
  Linux-aarch64) OPA_ASSET=opa_linux_arm64_static ;;
  *) echo "no OPA binary known for this platform"; exit 1 ;;
esac
[ -x bin/opa ] || curl -fsSL -o bin/opa "https://github.com/open-policy-agent/opa/releases/download/${OPA_VERSION}/${OPA_ASSET}"
chmod +x bin/opa
bin/opa version | head -1 || true
bin/opa check policy/

# ---- Mem0 and LangMem, pinned, plus contradish from this repository
uv venv -q -p 3.12 .venv
VIRTUAL_ENV=.venv uv pip install -q -r requirements.txt -e "$ROOT"

if [ "${1:-}" = "--no-letta" ]; then echo "done (without Letta)"; exit 0; fi

# ---- Letta: the server, its own Postgres with pgvector (pgserver, no Docker), and the official migrations
uv venv -q -p 3.12 .letta-venv
VIRTUAL_ENV=.letta-venv uv pip install -q --exclude-newer "$LETTA_DATE" "letta==${LETTA_VERSION}" asyncpg pgvector pg8000 \
  psycopg2-binary pgserver
[ -d .letta-src ] || git clone -q --depth 1 --branch "$LETTA_VERSION" https://github.com/letta-ai/letta.git .letta-src
.letta-venv/bin/python - <<'EOF'
import pgserver, os
d = os.path.abspath(".letta-pg")
s = pgserver.get_server(d, cleanup_mode=None)
for q in ("DO $$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='letta') THEN "
          "CREATE ROLE letta WITH LOGIN PASSWORD 'letta' SUPERUSER; END IF; END $$;",):
    s.psql(q)
if "letta" not in s.psql("SELECT datname FROM pg_database;"):
    s.psql("CREATE DATABASE letta OWNER letta;")
s.psql("\\c letta\nCREATE EXTENSION IF NOT EXISTS vector;")
print("postgres ready:", s.get_uri())
EOF
echo "Letta installed. Start it with ./letta.sh start (it needs Postgres on TCP; letta.sh handles that)."
