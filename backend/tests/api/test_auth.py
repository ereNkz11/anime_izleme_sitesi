from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def test_register_creates_member_user(client: TestClient, db_session: Session) -> None:
    payload = {
        "name": "Eren",
        "surname": "Kuzu",
        "email": "eren@example.com",
        "password": "password123",
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == payload["email"]
    assert body["role"]["name"] == "member"

    created_user = db_session.scalar(select(User).where(User.email == payload["email"]))
    assert created_user is not None
    assert created_user.password_hash != payload["password"]


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    payload = {
        "name": "Eren",
        "surname": "Kuzu",
        "email": "duplicate@example.com",
        "password": "password123",
    }

    first_response = client.post("/api/v1/auth/register", json=payload)
    second_response = client.post("/api/v1/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Bu e-posta adresi zaten kullanılıyor."


def test_login_returns_access_token_for_active_user(
    client: TestClient,
    create_user: Callable[..., User],
) -> None:
    user = create_user(email="login@example.com", password="password123")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "password123"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)
    assert body["user"]["email"] == user.email


def test_login_rejects_inactive_user(
    client: TestClient,
    create_user: Callable[..., User],
) -> None:
    user = create_user(
        email="inactive@example.com",
        password="password123",
        account_status="inactive",
    )

    response = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "password123"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Hesabınız aktif olmadığı için giriş yapamazsınız."


def test_me_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_me_returns_authenticated_user_profile(
    client: TestClient,
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    user = create_user(email="profile@example.com", role_name="member")

    response = client.get("/api/v1/auth/me", headers=auth_headers(user))

    assert response.status_code == 200
    assert response.json()["email"] == user.email
    assert response.json()["role"]["name"] == "member"


def test_update_avatar_trims_and_persists_url(
    client: TestClient,
    db_session: Session,
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    user = create_user(email="avatar@example.com")

    response = client.put(
        "/api/v1/auth/me/avatar",
        headers=auth_headers(user),
        json={"avatar_url": "  https://cdn.example.com/avatar.png  "},
    )

    assert response.status_code == 200
    assert response.json()["avatar_url"] == "https://cdn.example.com/avatar.png"

    updated_user = db_session.scalar(select(User).where(User.id == user.id))
    assert updated_user is not None
    assert updated_user.avatar_url == "https://cdn.example.com/avatar.png"