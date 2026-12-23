#!/usr/bin/env bash
# Persona 단독 개발 서버 실행 (Backend 127.0.0.1:8000 / Frontend 127.0.0.1:5173)
# shomnu-ai 백엔드가 8000을 쓰고 있으면: BACKEND_PORT=8001 ./start.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$ROOT/backend/venv/Scripts/python.exe"
[[ -x "$PY" ]] || PY="$ROOT/backend/venv/bin/python"
[[ -x "$PY" ]] || { echo "backend/venv가 없습니다. README의 설치 단계를 먼저 실행하세요." >&2; exit 1; }
[[ -d "$ROOT/frontend/node_modules" ]] || (cd "$ROOT/frontend" && npm ci)

cleanup() { trap - EXIT INT TERM; kill $(jobs -p) 2>/dev/null || true; }
trap cleanup EXIT INT TERM

BACKEND_PORT="${BACKEND_PORT:-8000}"
export BACKEND_URL="http://127.0.0.1:$BACKEND_PORT"
(cd "$ROOT/backend" && exec "$PY" -m uvicorn main:app --host 127.0.0.1 --port "$BACKEND_PORT" --reload) &
(cd "$ROOT/frontend" && exec npm run dev) &
echo "Backend : $BACKEND_URL/docs"
echo "Frontend: http://127.0.0.1:5173"
wait -n
