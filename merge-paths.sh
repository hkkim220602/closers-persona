# shomnu-ai로 merge 하는 경로 (두 저장소에서 같은 상대 경로)
MERGE_PATHS=(
    "backend/spokes/guest/persona"
    "frontend/app/(site)/admin/AdminPersona.tsx"
)
# 단독 실행에 필요해 shomnu-ai에서 가져오기만 하는 경로 (되돌려 놓지 않는다)
SUPPORT_PATHS=(
    "backend/shared/auth"
    "frontend/styles/src"
    "frontend/stores/session-store.ts"
    "frontend/stores/theme-store.ts"
    "frontend/components/layout/site-theme.tsx"
    "frontend/components/style/dev-style-reloader.tsx"
)
