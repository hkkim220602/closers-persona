import logging
import os

from ..repository.auth_repository import AuthRepository, AuthRepositoryError

logger = logging.getLogger("shomnu-ai")


def admin_emails() -> frozenset[str]:
    # 관리자 이메일은 서버 환경 변수(ADMIN_EMAILS, 쉼표 구분)로만 관리한다. 프론트엔드 번들에 포함하지 않는다.
    raw = os.getenv("ADMIN_EMAILS", "")
    return frozenset(email.strip().lower() for email in raw.split(",") if email.strip())


def is_admin_email(email: str) -> bool:
    return bool(email) and email.strip().lower() in admin_emails()


def lounge_emails() -> frozenset[str]:
    # 라운지 입장 회원 이메일도 서버 환경 변수(LOUNGE_EMAILS, 쉼표 구분)로만 관리한다. 비어 있으면 아무도 들어갈 수 없다.
    raw = os.getenv("LOUNGE_EMAILS", "")
    return frozenset(email.strip().lower() for email in raw.split(",") if email.strip())


def is_lounge_email(email: str) -> bool:
    return bool(email) and email.strip().lower() in lounge_emails()


class AuthError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code


class AuthService:
    """액세스 토큰을 서버에서 재검증하고 관리자·라운지 회원 이메일인지 판정한다 (Fail-Closed)."""

    def __init__(self, repository: AuthRepository | None = None):
        self._repository = repository or AuthRepository()

    async def verify_admin(self, access_token: str) -> str:
        email = await self._verified_email(access_token)
        if not is_admin_email(email):
            logger.warning("관리자 권한이 없는 계정의 관리자 페이지 접근 시도")
            raise AuthError(403, "관리자 권한이 없습니다.")
        return email

    async def verify_lounge_member(self, access_token: str) -> str:
        return (await self.verify_lounge_user(access_token))["email"]

    async def verify_lounge_user(self, access_token: str) -> dict[str, str]:
        """라운지 입장 회원이면 로그인 계정 id와 이메일을 돌려준다 (라운지 API가 회원을 찾는 데 쓴다)."""
        user = await self._verified_user(access_token)
        if not is_lounge_email(user["email"]):
            logger.warning("라운지 입장 권한이 없는 계정의 라운지 접근 시도")
            raise AuthError(403, "라운지는 초대된 회원만 입장할 수 있습니다.")
        return user

    async def _verified_email(self, access_token: str) -> str:
        return (await self._verified_user(access_token))["email"]

    async def _verified_user(self, access_token: str) -> dict[str, str]:
        """토큰을 Supabase Auth로 다시 확인해 로그인한 사용자의 id·이메일을 돌려준다."""
        if not self._repository.configured:
            logger.error("Supabase 환경 변수가 설정되지 않았습니다.")
            raise AuthError(500, "Supabase 환경 변수가 설정되지 않았습니다.")
        if not access_token:
            raise AuthError(401, "로그인이 필요합니다.")

        try:
            user = await self._repository.fetch_user(access_token)
        except AuthRepositoryError as error:
            raise AuthError(502, str(error)) from error
        if user is None:
            raise AuthError(401, "로그인 세션이 만료되었거나 올바르지 않습니다.")

        email = user.get("email")
        user_id = user.get("id")
        if not isinstance(email, str) or not email or not isinstance(user_id, str) or not user_id:
            raise AuthError(401, "사용자 정보를 확인할 수 없습니다.")
        return {"id": user_id, "email": email}
