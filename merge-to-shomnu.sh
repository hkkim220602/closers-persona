#!/usr/bin/env bash
# 이 저장소의 Persona 코드를 shomnu-ai로 되돌려 놓는다 (persona → shomnu-ai).
# MERGE_PATHS만 복사한다. 개발 셸(backend/main.py, frontend/app/(dev) 등)은 복사하지 않는다.
# 사용: ./merge-to-shomnu.sh [shomnu-ai 경로, 기본 ../shomnu-ai]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DST="$(cd "${1:-$ROOT/../shomnu-ai}" && pwd)"
source "$ROOT/merge-paths.sh"
for p in "${MERGE_PATHS[@]}"; do
    rm -rf "$DST/$p"
    mkdir -p "$(dirname "$DST/$p")"
    cp -r "$ROOT/$p" "$DST/$p"
done
find "$DST/backend/spokes/guest/persona" -name __pycache__ -type d -prune -exec rm -rf {} +
echo "복사 완료: $ROOT → $DST  (shomnu-ai에서 git diff로 확인 후 커밋하세요)"
