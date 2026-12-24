from typing import Literal

from pydantic import BaseModel, Field

PersonaStatusValue = Literal["open", "coming_soon", "hidden"]


class PersonaModel(BaseModel):
    """Persona 홈 화면 기능 카드 1개 (Supabase public.persona_features)"""

    id: str
    slug: str
    title: str
    description: str
    thumbnail: str
    link_path: str
    status: PersonaStatusValue
    sort_order: int
    updated_at: str


class PersonaFeatureUpdate(BaseModel):
    """카드 수정 요청 (PATCH /persona/features/{slug}). 보낸 값만 바꾼다."""

    title: str | None = Field(default=None, min_length=1, max_length=60)
    description: str | None = Field(default=None, max_length=200)
    status: PersonaStatusValue | None = None
    sort_order: int | None = Field(default=None, ge=0, le=999)


class PersonaFeatureListResponse(BaseModel):
    items: list[PersonaModel]
    site_url: str


class PersonaHealthResponse(BaseModel):
    """Persona 서버 상태 (GET /persona/status)"""

    site_url: str
    healthy: bool
    http_status: int | None
    response_ms: int | None
    checked_at: str
