# ========================================
# Persona 단독 개발용 FastAPI 진입점
# ----------------------------------------
# shomnu-ai/backend/main.py에서 Persona 관리에 필요한 부분만 옮긴 개발 셸이다.
# - /login        : Supabase 이메일·비밀번호 로그인 (shomnu-ai main.py와 같은 동작)
# - /auth/session : 관리자 세션 확인 (shared/auth)
# - /persona/*    : Persona 기능별 API (spokes/guest/persona) ← shomnu-ai로 merge 하는 대상
# 이 파일은 shomnu-ai로 merge 하지 않는다.
# ========================================

import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

if __package__:
    from .shared.auth.controller.auth_controller import router as auth_router
    from .shared.auth.service.auth_service import is_admin_email, is_lounge_email
    from .spokes.guest.persona.adapter.inbound.api.v1.router import (
        career_router,
        compatibility_router,
        dream_router,
        horoscope_router,
        mbti_router,
        numerology_router,
        saju_router,
        self_discovery_router,
        tarot_router,
    )
else:
    from shared.auth.controller.auth_controller import router as auth_router
    from shared.auth.service.auth_service import is_admin_email, is_lounge_email
    from spokes.guest.persona.adapter.inbound.api.v1.router import (
        career_router,
        compatibility_router,
        dream_router,
        horoscope_router,
        mbti_router,
        numerology_router,
        saju_router,
        self_discovery_router,
        tarot_router,
    )

KST = timezone(timedelta(hours=9))
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger("shomnu-ai")

app = FastAPI(
    title="SHOMNU PERSONA ADMIN (dev)",
    description="Persona 관리 기능 단독 개발 서버",
    version="1.0.0",
)
app.include_router(auth_router)
app.include_router(career_router.router)
app.include_router(compatibility_router.router)
app.include_router(dream_router.router)
app.include_router(horoscope_router.router)
app.include_router(mbti_router.router)
app.include_router(numerology_router.router)
app.include_router(saju_router.router)
app.include_router(self_discovery_router.router)
app.include_router(tarot_router.router)

FRONTEND_ORIGINS = ["http://127.0.0.1:5173", "http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/login")
async def login(data: LoginRequest):
    """Supabase 비밀번호 로그인. 승인된 경우에만 토큰을 돌려준다 (Fail-Closed)."""
    email = data.email.strip()
    password = data.password

    if not email or not password:
        raise HTTPException(status_code=400, detail="이메일과 비밀번호를 모두 입력해 주세요.")

    logger.info("로그인 인증 요청 | 진입시간: %s (KST)", datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"))

    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.error("Supabase 환경 변수가 설정되지 않았습니다.")
        raise HTTPException(status_code=500, detail="Supabase 환경 변수가 설정되지 않았습니다.")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
                headers={"apikey": SUPABASE_KEY, "Content-Type": "application/json"},
                json={"email": email, "password": password},
            )
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="인증 서버의 응답 시간이 초과되었습니다.")
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Supabase 인증 서버에 연결할 수 없습니다.")

    if response.status_code != 200:
        if response.status_code == 429:
            raise HTTPException(status_code=429, detail="로그인 요청이 너무 많습니다. 잠시 후 다시 시도해 주세요.")
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    try:
        payload = response.json()
    except ValueError:
        raise HTTPException(status_code=502, detail="인증 서버 응답을 확인할 수 없습니다.")

    access_token = payload.get("access_token")
    user_email = (payload.get("user") or {}).get("email")
    if not isinstance(access_token, str) or not access_token or not isinstance(user_email, str) or not user_email:
        raise HTTPException(status_code=502, detail="Supabase 로그인 승인 정보를 확인할 수 없습니다.")

    return {
        "email": user_email,
        "access_token": access_token,
        "is_admin": is_admin_email(user_email),
        "lounge_access": is_lounge_email(user_email),
    }


@app.get("/health", tags=["System"])
async def health():
    return {"status": "healthy"}
