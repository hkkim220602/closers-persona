import logging
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

logger = logging.getLogger("shomnu-ai")


class AuthRepositoryError(Exception):
    """인증 서버(Supabase Auth)에 연결하지 못함"""


class AuthRepository:
    """Supabase Auth 접근: 액세스 토큰으로 사용자 정보를 조회한다 (판단은 서비스가 한다)."""

    TIMEOUT = 10.0

    def __init__(self, supabase_url: str | None = None, supabase_key: str | None = None):
        url = supabase_url if supabase_url is not None else os.getenv("SUPABASE_URL", "")
        key = supabase_key if supabase_key is not None else os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
        self.supabase_url = url.strip().rstrip("/")
        self.supabase_key = key.strip()

    @property
    def configured(self) -> bool:
        return bool(self.supabase_url and self.supabase_key)

    async def fetch_user(self, access_token: str) -> dict | None:
        """토큰이 유효하면 사용자 정보(dict)를, Supabase가 거부하거나 응답이 올바르지 않으면 None을 돌려준다."""
        try:
            async with httpx.AsyncClient(timeout=self.TIMEOUT) as client:
                response = await client.get(
                    f"{self.supabase_url}/auth/v1/user",
                    headers={"apikey": self.supabase_key, "Authorization": f"Bearer {access_token}"},
                )
        except httpx.HTTPError as error:
            logger.error("Supabase 사용자 확인 요청 실패")
            raise AuthRepositoryError("인증 서버에 연결할 수 없습니다.") from error
        if response.status_code != 200:
            return None
        try:
            payload = response.json()
        except ValueError:
            return None
        return payload if isinstance(payload, dict) else None
