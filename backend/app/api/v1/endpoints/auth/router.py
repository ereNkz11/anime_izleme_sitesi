from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.v1.deps import get_auth_service, get_current_user
from app.models.user import User
from app.schemas.auth import AvatarUpdateRequest, LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService


# Kimlik doğrulama uç noktaları bu router altında toplanır.
router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni kullanıcı kaydı oluşturur",
)
def register(
    payload: RegisterRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserResponse:
    """Yeni kullanıcı kaydını oluşturup güvenli kullanıcı bilgisini döndürür."""
    user = auth_service.register_user(payload)
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Kullanıcı girişi yapar ve JWT access token döndürür",
)
def login(
    payload: LoginRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenResponse:
    """Başarılı giriş sonrası access token ve kullanıcı bilgisini döndürür."""
    return auth_service.login_user(payload)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Giriş yapan kullanıcının profil bilgisini döndürür",
)
def me(current_user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    """JWT içindeki kullanıcıya ait güvenli profil bilgisini döndürür."""
    return UserResponse.model_validate(current_user)


@router.put(
    "/me/avatar",
    response_model=UserResponse,
    summary="Giriş yapan kullanıcının avatarını günceller",
)
def update_my_avatar(
    payload: AvatarUpdateRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    """Kullanıcının avatarını URL/data URL formatında günceller."""
    return auth_service.update_avatar(payload, current_user)
