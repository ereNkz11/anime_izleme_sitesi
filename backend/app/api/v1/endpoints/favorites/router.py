from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.favorite import FavoriteResponse
from app.services.favorite_service import FavoriteService


# Favori uç noktaları bu router altında toplanır.
router = APIRouter()


# Favorite service nesnesini dependency olarak üretir.
def get_favorite_service(db: Annotated[Session, Depends(get_db)]) -> FavoriteService:
    return FavoriteService(db)


@router.get("/me", response_model=list[FavoriteResponse], summary="Kullanıcının favorilerini döndürür")
def list_my_favorites(
    favorite_service: Annotated[FavoriteService, Depends(get_favorite_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[FavoriteResponse]:
    """Giriş yapan kullanıcının kendi favori listesini döndürür."""
    return favorite_service.list_my_favorites(current_user)


@router.post(
    "/{anime_id}",
    response_model=FavoriteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Animeyi favorilere ekler",
)
def add_favorite(
    anime_id: int,
    favorite_service: Annotated[FavoriteService, Depends(get_favorite_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> FavoriteResponse:
    """Animeyi giriş yapan kullanıcının favorilerine ekler."""
    return favorite_service.add_favorite(anime_id, current_user)


@router.delete("/{anime_id}", summary="Animeyi favorilerden çıkarır")
def remove_favorite(
    anime_id: int,
    favorite_service: Annotated[FavoriteService, Depends(get_favorite_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict[str, str]:
    """Animeyi giriş yapan kullanıcının favorilerinden kaldırır."""
    favorite_service.remove_favorite(anime_id, current_user)
    return {"message": "Favori kaydı başarıyla kaldırıldı."}
