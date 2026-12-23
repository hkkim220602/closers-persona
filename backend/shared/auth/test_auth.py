import asyncio

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from spokes.admin.mail.adapter.inbound.api.v1.router import mail_router
from shared.auth.controller import auth_controller as controller
from shared.auth.repository import auth_repository
from shared.auth.repository.auth_repository import AuthRepository
from shared.auth.service.auth_service import (
    AuthError,
    AuthService,
    admin_emails,
    is_admin_email,
    is_lounge_email,
    lounge_emails,
)

ADMIN = "admin@example.com"
LOUNGE_MEMBER = "member@example.com"


@pytest.fixture(autouse=True)
def admin_env(monkeypatch):
    # 실제 .env 값과 무관하게 테스트 전용 관리자 목록을 사용한다.
    monkeypatch.setenv("ADMIN_EMAILS", f" {ADMIN} , second@example.com ,")
    monkeypatch.setenv("LOUNGE_EMAILS", f" {LOUNGE_MEMBER} , Guest@Example.com ,")


# --- 관리자 이메일 판정 ---


def test_admin_emails_parsing():
    assert admin_emails() == frozenset({ADMIN, "second@example.com"})


@pytest.mark.parametrize(
    "email, expected",
    [
        (ADMIN, True),
        ("Admin@Example.COM", True),  # 대소문자 무시
        ("  admin@example.com ", True),  # 공백 무시
        ("user@example.com", False),
        ("admin@example.com.evil", False),
        ("", False),
    ],
)
def test_is_admin_email(email, expected):
    assert is_admin_email(email) is expected


def test_empty_admin_list_grants_nobody(monkeypatch):
    monkeypatch.setenv("ADMIN_EMAILS", "")
    assert is_admin_email(ADMIN) is False


# --- 토큰 재검증 (저장소 + 서비스) ---


def make_service(monkeypatch, response: httpx.Response | Exception) -> AuthService:
    """Supabase 대신 정해진 응답(또는 연결 오류)을 돌려주는 가짜 HTTP 클라이언트로 저장소를 만든다."""

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

        async def get(self, url, headers):
            assert url == "https://example.supabase.co/auth/v1/user"
            assert headers["Authorization"] == "Bearer token"
            if isinstance(response, Exception):
                raise response
            return response

    monkeypatch.setattr(auth_repository.httpx, "AsyncClient", FakeClient)
    return AuthService(
        AuthRepository(
            supabase_url="https://example.supabase.co", supabase_key="publishable-key"
        )
    )


def test_verify_admin_success(monkeypatch):
    service = make_service(monkeypatch, httpx.Response(200, json={"id": "user-1", "email": ADMIN}))
    assert asyncio.run(service.verify_admin("token")) == ADMIN


@pytest.mark.parametrize(
    "token, response, status",
    [
        ("", httpx.Response(200, json={"id": "user-1", "email": ADMIN}), 401),  # 토큰 없음
        ("token", httpx.Response(401, json={}), 401),  # Supabase가 거부
        ("token", httpx.Response(200, content=b"not-json"), 401),  # 응답 형식 오류
        ("token", httpx.Response(200, json={}), 401),  # 이메일 없음
        (
            "token",
            httpx.Response(200, json={"id": "user-1", "email": "user@example.com"}),
            403,
        ),  # 관리자 아님
        ("token", httpx.ConnectError("down"), 502),  # 통신 실패
    ],
)
def test_verify_admin_fails_closed(monkeypatch, token, response, status):
    with pytest.raises(AuthError) as info:
        asyncio.run(make_service(monkeypatch, response).verify_admin(token))
    assert info.value.status_code == status


def test_missing_supabase_config_fails_closed():
    with pytest.raises(AuthError) as info:
        asyncio.run(
            AuthService(AuthRepository(supabase_url="", supabase_key="")).verify_admin(
                "token"
            )
        )
    assert info.value.status_code == 500


def test_service_uses_injected_repository():
    class FakeRepository:
        configured = True

        async def fetch_user(self, token):
            return {"id": "user-1", "email": ADMIN} if token == "ok" else None

    service = AuthService(FakeRepository())
    assert asyncio.run(service.verify_admin("ok")) == ADMIN
    with pytest.raises(AuthError) as info:
        asyncio.run(service.verify_admin("expired"))
    assert info.value.status_code == 401


# --- /auth/session 엔드포인트 ---


@pytest.fixture
def client(monkeypatch):
    seen: list[str] = []

    class FakeService:
        async def verify_admin(self, token):
            seen.append(token)
            if token == "admin-token":
                return ADMIN
            if token == "user-token":
                raise AuthError(403, "관리자 권한이 없습니다.")
            raise AuthError(401, "로그인이 필요합니다.")

    monkeypatch.setattr(controller, "service", FakeService())
    app = FastAPI()
    app.include_router(controller.router)
    app.include_router(mail_router.router)
    test_client = TestClient(app)
    test_client.seen = seen
    return test_client


def test_admin_session_ok(client):
    response = client.get(
        "/auth/session", headers={"Authorization": "Bearer admin-token"}
    )
    assert response.status_code == 200
    assert response.json() == {"email": ADMIN, "is_admin": True}


@pytest.mark.parametrize(
    "headers, status",
    [
        ({}, 401),
        ({"Authorization": "Bearer user-token"}, 403),
        (
            {"Authorization": "Basic admin-token"},
            401,
        ),  # Bearer 이외 방식은 토큰으로 취급하지 않는다
    ],
)
def test_admin_session_rejected(client, headers, status):
    assert client.get("/auth/session", headers=headers).status_code == status


# --- 관리자 기능(/admin)은 auth 인증을 통과해야만 실행된다 ---


@pytest.mark.parametrize(
    "headers, status",
    [
        ({}, 401),  # 토큰 없음
        ({"Authorization": "Bearer user-token"}, 403),  # 관리자 아님
        (
            {"Authorization": "Bearer admin-token"},
            422,
        ),  # 인증 통과 → 요청 본문 검증 단계까지 진행
    ],
)
def test_admin_routes_require_auth(client, headers, status):
    assert client.post("/admin/emails", json={}, headers=headers).status_code == status


def test_admin_upload_requires_auth(client):
    url = "/admin/emails/uploads/00000000-0000-4000-8000-000000000000/0"
    assert client.put(url, content=b"x").status_code == 401
    assert (
        client.put(
            url, content=b"x", headers={"Authorization": "Bearer user-token"}
        ).status_code
        == 403
    )


# --- 라운지 입장 회원 판정 (LOUNGE_EMAILS) ---


def test_lounge_emails_parsing():
    assert lounge_emails() == frozenset({LOUNGE_MEMBER, "guest@example.com"})


@pytest.mark.parametrize(
    "email, expected",
    [
        (LOUNGE_MEMBER, True),
        ("MEMBER@example.com", True),  # 대소문자 무시
        ("guest@example.com", True),
        (ADMIN, False),  # 관리자라도 목록에 없으면 들어갈 수 없다
        ("member@example.com.evil", False),
        ("", False),
    ],
)
def test_is_lounge_email(email, expected):
    assert is_lounge_email(email) is expected


def test_empty_lounge_list_grants_nobody(monkeypatch):
    monkeypatch.setenv("LOUNGE_EMAILS", "")
    assert is_lounge_email(LOUNGE_MEMBER) is False


def test_verify_lounge_member_success(monkeypatch):
    service = make_service(monkeypatch, httpx.Response(200, json={"id": "user-1", "email": LOUNGE_MEMBER}))
    assert asyncio.run(service.verify_lounge_member("token")) == LOUNGE_MEMBER


@pytest.mark.parametrize(
    "token, response, status",
    [
        ("", httpx.Response(200, json={"id": "user-1", "email": LOUNGE_MEMBER}), 401),  # 토큰 없음
        ("token", httpx.Response(401, json={}), 401),  # Supabase가 거부
        ("token", httpx.Response(200, json={"id": "user-1", "email": "user@example.com"}), 403),  # 초대되지 않은 회원
        ("token", httpx.ConnectError("down"), 502),  # 통신 실패
    ],
)
def test_verify_lounge_member_fails_closed(monkeypatch, token, response, status):
    with pytest.raises(AuthError) as info:
        asyncio.run(make_service(monkeypatch, response).verify_lounge_member(token))
    assert info.value.status_code == status


# --- /auth/lounge 엔드포인트 ---


@pytest.fixture
def lounge_client(monkeypatch):
    class FakeService:
        async def verify_lounge_member(self, token):
            if token == "member-token":
                return LOUNGE_MEMBER
            if token == "user-token":
                raise AuthError(403, "라운지는 초대된 회원만 입장할 수 있습니다.")
            raise AuthError(401, "로그인이 필요합니다.")

    monkeypatch.setattr(controller, "service", FakeService())
    app = FastAPI()
    app.include_router(controller.router)
    return TestClient(app)


def test_lounge_access_ok(lounge_client):
    response = lounge_client.get("/auth/lounge", headers={"Authorization": "Bearer member-token"})
    assert response.status_code == 200
    assert response.json() == {"email": LOUNGE_MEMBER, "lounge_access": True}


@pytest.mark.parametrize(
    "headers, status",
    [
        ({}, 401),
        ({"Authorization": "Bearer user-token"}, 403),
        ({"Authorization": "Basic member-token"}, 401),
    ],
)
def test_lounge_access_rejected(lounge_client, headers, status):
    assert lounge_client.get("/auth/lounge", headers=headers).status_code == status
