from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_admin, require_roles
from app.core.database import get_db
from app.models.user import User
from app.schemas.admin import (
    AdminCommentResponse,
    AdminCommentStatusUpdate,
    AdminDashboardResponse,
    AdminSubscriptionResponse,
    AdminUserResponse,
    AdminUserRoleUpdate,
    AdminUserStatusUpdate,
)
from app.services.admin_service import AdminService


# Admin uç noktaları bu router altında toplanır.
router = APIRouter()


# Admin service nesnesini dependency olarak üretir.
def get_admin_service(db: Annotated[Session, Depends(get_db)]) -> AdminService:
    return AdminService(db)


@router.get("/users", response_model=list[AdminUserResponse], summary="Kullanıcı listesini döndürür")
def list_users(
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    _: Annotated[User, Depends(get_current_admin)],
) -> list[AdminUserResponse]:
    """Yalnızca admin rolü ile tüm kullanıcı listesini döndürür."""
    return admin_service.list_users()


@router.put("/users/{user_id}/role", response_model=AdminUserResponse, summary="Kullanıcı rolünü günceller")
def update_user_role(
    user_id: int,
    payload: AdminUserRoleUpdate,
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    current_admin: Annotated[User, Depends(get_current_admin)],
) -> AdminUserResponse:
    """Yalnızca admin rolü ile kullanıcı rolünü günceller."""
    return admin_service.update_user_role(user_id, payload, current_admin)


@router.put("/users/{user_id}/status", response_model=AdminUserResponse, summary="Kullanıcı durumunu günceller")
def update_user_status(
    user_id: int,
    payload: AdminUserStatusUpdate,
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    _: Annotated[User, Depends(get_current_admin)],
) -> AdminUserResponse:
    """Yalnızca admin rolü ile kullanıcı hesap durumunu günceller."""
    return admin_service.update_user_status(user_id, payload)


@router.delete("/users/{user_id}", summary="Kullanıcıyı siler")
def delete_user(
    user_id: int,
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    current_admin: Annotated[User, Depends(get_current_admin)],
) -> dict[str, str]:
    """Yalnızca admin rolü ile kullanıcı kaydını siler."""
    admin_service.delete_user(user_id, current_admin)
    return {"message": "Kullanıcı başarıyla silindi."}


@router.get("/comments", response_model=list[AdminCommentResponse], summary="Yorum listesini döndürür")
def list_comments(
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> list[AdminCommentResponse]:
    """Admin veya içerik yöneticisi rolü ile tüm yorum kayıtlarını döndürür."""
    return admin_service.list_comments()


@router.put(
    "/comments/{comment_id}/status",
    response_model=AdminCommentResponse,
    summary="Yorum durumunu günceller",
)
def update_comment_status(
    comment_id: int,
    payload: AdminCommentStatusUpdate,
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> AdminCommentResponse:
    """Admin veya içerik yöneticisi rolü ile yorum moderasyon durumunu günceller."""
    return admin_service.update_comment_status(comment_id, payload)


@router.get("/dashboard", response_model=AdminDashboardResponse, summary="Dashboard istatistiklerini döndürür")
def get_dashboard(
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    _: Annotated[User, Depends(get_current_admin)],
) -> AdminDashboardResponse:
    """Yalnızca admin rolü ile dashboard metriklerini döndürür."""
    return admin_service.get_dashboard()


@router.get(
    "/subscriptions",
    response_model=list[AdminSubscriptionResponse],
    summary="Abonelik listesini döndürür",
)
def list_subscriptions(
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    _: Annotated[User, Depends(get_current_admin)],
) -> list[AdminSubscriptionResponse]:
    """Yalnızca admin rolü ile tüm abonelik kayıtlarını döndürür."""
    return admin_service.list_subscriptions()
