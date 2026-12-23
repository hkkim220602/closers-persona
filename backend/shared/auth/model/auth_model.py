from pydantic import BaseModel


class AuthModel(BaseModel):
    """관리자 세션 확인 응답 (GET /auth/session)"""

    email: str
    is_admin: bool


class LoungeAccessModel(BaseModel):
    """라운지 입장 확인 응답 (GET /auth/lounge)"""

    email: str
    lounge_access: bool
