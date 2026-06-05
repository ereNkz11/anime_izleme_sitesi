from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.v1.deps import get_auth_service, get_current_user
from app.models.user import User
from app.schemas.auth import AvatarUpdateRequest
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService


# Kullanıcı profil uç noktaları bu router altında toplanır.
router = APIRouter()


@router.get(
    "/users/me",
    response_model=UserResponse,
    summary="Giriş yapan kullanıcının profil bilgisini döndürür",
)
def get_my_profile(current_user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    """JWT ile doğrulanan kullanıcının profil kaydını döndürür."""
    return UserResponse.model_validate(current_user)


@router.put(
    "/users/me/avatar",
    response_model=UserResponse,
    summary="Giriş yapan kullanıcının avatarını günceller",
)
def update_my_profile_avatar(
    payload: AvatarUpdateRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    """Kullanıcının avatarını URL/data URL formatında günceller."""
    return auth_service.update_avatar(payload, current_user)
