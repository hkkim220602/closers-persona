#!/usr/bin/env bash
# shomnu-ai의 최신 Persona 코드를 이 저장소로 가져온다 (shomnu-ai → persona).
# 사용: ./sync-from-shomnu.sh [shomnu-ai 경로, 기본 ../shomnu-ai]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$(cd "${1:-$ROOT/../shomnu-ai}" && pwd)"
source "$ROOT/merge-paths.sh"
for p in "${MERGE_PATHS[@]}" "${SUPPORT_PATHS[@]}"; do
    rm -rf "$ROOT/$p"
    mkdir -p "$(dirname "$ROOT/$p")"
    cp -r "$SRC/$p" "$ROOT/$p"
done
find "$ROOT/backend" -name __pycache__ -type d -prune -exec rm -rf {} +
echo "동기화 완료: $SRC → $ROOT"
