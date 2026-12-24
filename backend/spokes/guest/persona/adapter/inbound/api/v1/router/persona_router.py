import logging

from fastapi import APIRouter, Header, HTTPException

from ..schema.persona_schema import (
    PersonaFeatureListResponse,
    PersonaFeatureUpdate,
    PersonaHealthResponse,
    PersonaModel,
)
from ......use_cases.interactors.persona_interactor import (
    PersonaConfigError,
    PersonaInputError,
    PersonaNotFoundError,
    PersonaInteractor,
    PersonaStoreError,
)

# backend 패키지로 실행할 때(...)와 backend 폴더에서 실행할 때(최상위) 모두 관리자 인증을 가져온다.
try:
    from .........shared.auth.controller.auth_controller import require_admin
except ImportError:
    from shared.auth.controller.auth_controller import require_admin

router = APIRouter(prefix="/persona", tags=["persona"])
service = PersonaInteractor()
logger = logging.getLogger("shomnu-ai")


def _raise_http(error: Exception) -> None:
    if isinstance(error, PersonaInputError):
        raise HTTPException(status_code=400, detail=str(error)) from error
    if isinstance(error, PersonaNotFoundError):
        raise HTTPException(status_code=404, detail=str(error)) from error
    if isinstance(error, PersonaConfigError):
        logger.error("Persona admin is not configured: %s", error)
        raise HTTPException(
            status_code=503, detail="Persona 관리 설정을 확인해야 합니다."
        ) from error
    raise HTTPException(status_code=502, detail=str(error)) from error


@router.get("/status", response_model=PersonaHealthResponse)
async def get_persona_status(authorization: str = Header(default="")) -> dict:
    await require_admin(authorization)
    return service.check_health()


@router.get("/features", response_model=PersonaFeatureListResponse)
async def list_persona_features(authorization: str = Header(default="")) -> dict:
    await require_admin(authorization)
    try:
        return {"items": service.list_features(), "site_url": service.site_url}
    except (PersonaConfigError, PersonaStoreError) as error:
        _raise_http(error)


@router.patch("/features/{slug}", response_model=PersonaModel)
async def update_persona_feature(
    slug: str, body: PersonaFeatureUpdate, authorization: str = Header(default="")
) -> dict:
    await require_admin(authorization)
    try:
        return service.update_feature(slug, body.model_dump())
    except (
        PersonaInputError,
        PersonaNotFoundError,
        PersonaConfigError,
        PersonaStoreError,
    ) as error:
        _raise_http(error)
