from fastapi import APIRouter, Header, HTTPException

from ..model.auth_model import AuthModel, LoungeAccessModel
from ..service.auth_service import AuthError, AuthService

router = APIRouter(prefix="/auth", tags=["auth"])
service = AuthService()


def _bearer_token(authorization: str) -> str:
    # Bearer 이외 방식은 토큰으로 취급하지 않는다.
    scheme, _, token = authorization.partition(" ")
    return token.strip() if scheme.lower() == "bearer" else ""


async def require_admin(authorization: str = Header(default="")) -> str:
    """관리자 인증 의존성: 토큰을 백엔드가 다시 확인해 관리자일 때만 통과시키고 이메일을 돌려준다 (Fail-Closed).

    관리자 API(admin, mailbox, persona)는 Depends(require_admin)으로 이 인증을 거친 뒤에만 실행된다.
    """
    try:
        return await service.verify_admin(_bearer_token(authorization))
    except AuthError as error:
        raise HTTPException(status_code=error.status_code, detail=str(error)) from error


@router.get("/session", response_model=AuthModel)
async def get_admin_session(authorization: str = Header(default="")) -> dict:
    email = await require_admin(authorization)
    return {"email": email, "is_admin": True}


@router.get("/lounge", response_model=LoungeAccessModel)
async def get_lounge_access(authorization: str = Header(default="")) -> dict:
    """라운지 입장 확인: 초대된 회원(LOUNGE_EMAILS)이 아니면 403 (Fail-Closed)."""
    try:
        email = await service.verify_lounge_member(_bearer_token(authorization))
    except AuthError as error:
        raise HTTPException(status_code=error.status_code, detail=str(error)) from error
    return {"email": email, "lounge_access": True}
