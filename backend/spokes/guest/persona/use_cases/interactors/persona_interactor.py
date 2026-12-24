import logging
import os
import re
import time
from datetime import datetime, timezone

import httpx

logger = logging.getLogger("shomnu-ai")

DEFAULT_SITE_URL = "https://persona.shomnu.com"
FEATURE_COLUMNS = "id,slug,title,description,thumbnail,link_path,status,sort_order,updated_at"
SLUG_PATTERN = re.compile(r"^[a-z0-9-]{1,60}$")
TIMEOUT = 10.0


class PersonaInputError(ValueError):
    """잘못된 입력 (400)"""


class PersonaConfigError(RuntimeError):
    """설정 누락 (503)"""


class PersonaStoreError(RuntimeError):
    """저장소(Supabase) 오류 (502)"""


class PersonaNotFoundError(LookupError):
    """없는 카드 (404)"""


class PersonaInteractor:
    """Persona(persona.shomnu.com) 관리: 기능 카드 조회·수정(Supabase public.persona_features)과 서버 상태 확인"""

    def __init__(self, site_url: str | None = None):
        self._site_url = site_url

    @property
    def site_url(self) -> str:
        return (self._site_url or os.getenv("PERSONA_SITE_URL", "").strip() or DEFAULT_SITE_URL).rstrip("/")

    # --- 기능 카드 ---

    def list_features(self) -> list[dict]:
        url, key = self._supabase()
        response = self._request(
            "GET",
            f"{url}/rest/v1/persona_features",
            key,
            params={"select": FEATURE_COLUMNS, "order": "sort_order.asc,title.asc"},
        )
        if response.status_code >= 400:
            logger.error("Persona features list failed: %s %s", response.status_code, response.text[:300])
            raise PersonaStoreError("Persona 카드 목록을 불러오지 못했습니다.")
        return response.json()

    def update_feature(self, slug: str, changes: dict) -> dict:
        if not SLUG_PATTERN.fullmatch(slug):
            raise PersonaNotFoundError("카드를 찾을 수 없습니다.")
        values = {key: value for key, value in changes.items() if value is not None}
        if "title" in values:
            values["title"] = " ".join(values["title"].split())
            if not values["title"]:
                raise PersonaInputError("제목을 입력해 주세요.")
        if "description" in values:
            values["description"] = " ".join(values["description"].split())
        if not values:
            raise PersonaInputError("바꿀 내용이 없습니다.")
        values["updated_at"] = datetime.now(timezone.utc).isoformat()

        url, key = self._supabase()
        response = self._request(
            "PATCH",
            f"{url}/rest/v1/persona_features",
            key,
            params={"slug": f"eq.{slug}", "select": FEATURE_COLUMNS},
            json=values,
            headers={"Prefer": "return=representation"},
        )
        if response.status_code >= 400:
            logger.error("Persona feature update failed: %s %s", response.status_code, response.text[:300])
            raise PersonaStoreError("Persona 카드를 저장하지 못했습니다.")
        rows = response.json()
        if not rows:
            raise PersonaNotFoundError("카드를 찾을 수 없습니다.")
        return rows[0]

    # --- 서버 상태 ---

    def check_health(self) -> dict:
        """Persona 서버의 /health를 호출해 응답 여부와 시간을 돌려준다. 연결 실패도 '비정상'으로 보고한다."""
        started = time.perf_counter()
        http_status: int | None = None
        healthy = False
        try:
            response = httpx.get(f"{self.site_url}/health", timeout=TIMEOUT)
            http_status = response.status_code
            healthy = response.status_code == 200 and response.json().get("status") == "healthy"
        except (httpx.HTTPError, ValueError) as error:
            logger.warning("Persona health check failed: %s", error)
        elapsed = round((time.perf_counter() - started) * 1000)
        return {
            "site_url": self.site_url,
            "healthy": healthy,
            "http_status": http_status,
            "response_ms": elapsed if http_status is not None else None,
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }

    # --- 내부 ---

    @staticmethod
    def _supabase() -> tuple[str, str]:
        url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
        key = os.getenv("SUPABASE_SECRET_KEY", "").strip()
        if not url or not key:
            raise PersonaConfigError("SUPABASE_URL, SUPABASE_SECRET_KEY가 필요합니다.")
        return url, key

    @staticmethod
    def _request(method: str, url: str, key: str, **kwargs) -> httpx.Response:
        headers = {"apikey": key, **kwargs.pop("headers", {})}
        try:
            return httpx.request(method, url, headers=headers, timeout=TIMEOUT, **kwargs)
        except httpx.HTTPError as error:
            raise PersonaStoreError("저장소에 연결하지 못했습니다.") from error
