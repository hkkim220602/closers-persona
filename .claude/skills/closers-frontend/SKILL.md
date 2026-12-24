---
name: closers-frontend
description: Next.js 프론트엔드 서버 실행
disable-model-invocation: true
---

# Frontend Server

## 1. 실행 여부 확인

PowerShell 도구로 다음 명령만 사용한다. 미실행 상태에서도 exit 0으로 끝난다.

```powershell
try { $c = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction Stop; "RUNNING pid=$($c[0].OwningProcess)" } catch { "FREE" }
```

- `RUNNING`이면 중복 실행하지 않는다. 재시작 요청인 경우에만 기존 프로세스를 종료한 뒤 다시 실행한다.
- `FREE`이면 2단계로 진행한다.

## 2. 서버 실행

Bash 도구로 다음 명령을 백그라운드(`run_in_background: true`)에서 실행한다.

```bash
cd /d/dev/persona/frontend && { [ -d node_modules ] || npm ci; } && npm run dev
```

- `npm run dev`는 `predev`(`styles:dev`)로 `.postcss`를 먼저 컴파일한 뒤 `concurrently`로 `styles:watch`(PostCSS watch)와 `next dev --hostname 127.0.0.1 --port 5173`을 함께 실행한다.
- `/api/*` 요청은 Next.js rewrite로 백엔드(기본 `http://127.0.0.1:8000`)에 전달되므로 백엔드(`/closers-backend`)도 실행되어 있어야 한다.

## 3. 기동 확인

PowerShell 도구로 다음 명령을 실행한다. 성공·실패와 무관하게 exit 0으로 끝난다.

```powershell
$s = "NOT READY"; for ($i = 0; $i -lt 40; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5173 -TimeoutSec 5; $s = "frontend: $($r.StatusCode)"; break } catch { Start-Sleep -Milliseconds 750 } }; $s
```

- 접속 주소: http://127.0.0.1:5173
- 실행 결과를 보고한다.
