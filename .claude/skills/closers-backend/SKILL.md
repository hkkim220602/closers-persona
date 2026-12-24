---
name: closers-backend
description: FastAPI 백엔드 서버 실행
disable-model-invocation: true
---

# Backend Server

## 1. 실행 여부 확인

PowerShell 도구로 다음 명령만 사용한다. 미실행 상태에서도 exit 0으로 끝나므로 실패로 표시되지 않는다.
`Get-NetTCPConnection`을 단독으로 쓰지 않는다(결과가 없으면 exit 1이 되어 "failed"로 표시된다).

```powershell
try { $c = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction Stop; "RUNNING pid=$($c[0].OwningProcess)" } catch { "FREE" }
```

- `RUNNING`이면 중복 실행하지 않는다. 재시작 요청인 경우에만 기존 프로세스를 종료한 뒤 다시 실행한다.
- `FREE`이면 2단계로 진행한다.

## 2. 서버 실행

Bash 도구로 다음 명령을 백그라운드(`run_in_background: true`)에서 실행한다.

```bash
cd /d/dev/persona/backend && PYTHONUNBUFFERED=1 ./venv/Scripts/watchfiles.exe --filter python --ignore-paths venv --sigint-timeout 3 "./venv/Scripts/python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000" .
```

- `backend/`에서 `main:app`으로 실행한다(`start.sh`와 동일). `main.py`는 `__package__`가 없을 때 `shared.`·`spokes.` 절대 import를 사용한다.
- 8000 포트를 다른 프로젝트의 백엔드가 쓰고 있으면 중복 실행하지 않고 사용자에게 알린다. 프론트엔드는 `BACKEND_URL`이 없으면 `http://127.0.0.1:8000`으로 프록시한다(`frontend/next.config.ts`).

- `uvicorn --reload`를 쓰지 않는다. Windows에서 uvicorn 리로더는 `CTRL_C_EVENT`로 워커를 종료하는데, 콘솔이 없는 백그라운드 실행에서는 이 신호가 전달되지 않아 첫 리로드에서 멈추고 이후 변경이 반영되지 않는다.
- `watchfiles`(uvicorn 의존성, 추가 설치 불필요)는 프로세스를 직접 종료하므로 콘솔 없이도 `.py` 저장 시 자동 재시작된다.

## 3. 기동 확인

PowerShell 도구로 다음 명령을 실행해 응답과 로그를 확인한다. 성공·실패와 무관하게 exit 0으로 끝난다.

```powershell
$s = "NOT READY"; for ($i = 0; $i -lt 20; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/docs -TimeoutSec 2; $s = "docs: $($r.StatusCode)"; break } catch { Start-Sleep -Milliseconds 750 } }; $s
```

- 접속 주소: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- 실행 결과를 보고한다.
