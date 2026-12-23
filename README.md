# SHOMNU Persona (단독 개발 저장소)

`shomnu-ai/backend/spokes/guest/persona`(Persona 관리 API)와 관리자 화면
`shomnu-ai/frontend/app/(site)/admin/AdminPersona.tsx`를 shomnu-ai 밖에서 개발하기 위한 저장소다.
개발이 끝나면 **같은 상대 경로 그대로** shomnu-ai에 되돌려 merge 한다.

## 경로 구분

| 구분 | 경로 | shomnu-ai로 merge |
| --- | --- | --- |
| Persona API | `backend/spokes/guest/persona/` | O |
| Persona 관리 화면 | `frontend/app/(site)/admin/AdminPersona.tsx` | O |
| 인증 (관리자 확인) | `backend/shared/auth/` | X (shomnu-ai에서 가져오기만) |
| 스타일 원본 | `frontend/styles/src/` | X (`admin.postcss`를 고쳤다면 직접 반영) |
| 상태·테마·스타일 리로더 | `frontend/stores/*`, `frontend/components/**` | X |
| 개발 셸 | `backend/main.py`, `frontend/app/(dev)/`, `start.sh` | X |

목록의 원본은 `merge-paths.sh`이다.

## 설치

```bash
cd backend
python -m venv venv
./venv/Scripts/python.exe -m pip install -r requirements.txt   # macOS/Linux: ./venv/bin/python
cp .env.example .env   # SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, SUPABASE_SECRET_KEY, ADMIN_EMAILS
cd ../frontend && npm ci
```

## 실행

```bash
./start.sh                       # shomnu-ai 백엔드가 8000을 쓰는 중이면: BACKEND_PORT=8001 ./start.sh
```

- Frontend <http://127.0.0.1:5173> → 관리자 계정 로그인 → Persona 관리 화면
- Backend <http://127.0.0.1:8000/docs> (`/login`, `/auth/session`, `/persona/status`, `/persona/features`, `PATCH /persona/features/{slug}`)
- 프론트는 shomnu-ai와 같이 `/api/*`를 Next.js rewrite로 백엔드에 보낸다 (`next.config.ts`).

## 브랜치

- `main`: shomnu-ai와 동기화된 기준선. shomnu-ai로 merge 할 때 이 브랜치를 기준으로 한다.
- `develop`: 통합 개발 브랜치. 기능은 `feature/<이름>`을 `develop`에서 만들고 `develop`으로 합친다.
- 배포 준비가 되면 `develop` → `main`으로 합친 뒤 shomnu-ai에 반영한다.

## 동기화

```bash
./sync-from-shomnu.sh    # shomnu-ai → persona (MERGE_PATHS + SUPPORT_PATHS 덮어쓰기)
./merge-to-shomnu.sh     # persona → shomnu-ai (MERGE_PATHS만 덮어쓰기, 이후 shomnu-ai에서 git diff 확인)
```

두 스크립트 모두 기본 경로는 `../shomnu-ai`이며, 인자로 다른 경로를 줄 수 있다.
