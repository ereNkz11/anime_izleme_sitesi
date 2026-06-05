from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.v1.deps import require_roles
from app.core.database import get_db
from app.models.user import User
from app.schemas.genre import GenreCreate, GenreResponse, GenreUpdate
from app.services.genre_service import GenreService


# Tür uç noktaları bu router altında toplanır.
router = APIRouter()


# Genre service nesnesini dependency olarak üretir.
def get_genre_service(db: Annotated[Session, Depends(get_db)]) -> GenreService:
    return GenreService(db)


@router.get("", response_model=list[GenreResponse], summary="Tür listesini döndürür")
def list_genres(
    genre_service: Annotated[GenreService, Depends(get_genre_service)],
) -> list[GenreResponse]:
    """Sistemde tanımlı tüm türleri listeler."""
    return genre_service.list_genres()


@router.post(
    "",
    response_model=GenreResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni tür kaydı oluşturur",
)
def create_genre(
    payload: GenreCreate,
    genre_service: Annotated[GenreService, Depends(get_genre_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> GenreResponse:
    """Yeni tür kaydını yalnızca yetkili roller için oluşturur."""
    return genre_service.create_genre(payload)


@router.put("/{genre_id}", response_model=GenreResponse, summary="Tür kaydını günceller")
def update_genre(
    genre_id: int,
    payload: GenreUpdate,
    genre_service: Annotated[GenreService, Depends(get_genre_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> GenreResponse:
    """Tür kaydını yalnızca yetkili roller için günceller."""
    return genre_service.update_genre(genre_id, payload)


@router.delete("/{genre_id}", summary="Tür kaydını siler")
def delete_genre(
    genre_id: int,
    genre_service: Annotated[GenreService, Depends(get_genre_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> dict[str, str]:
    """Tür kaydını yalnızca yetkili roller için siler."""
    genre_service.delete_genre(genre_id)
    return {"message": "Tür başarıyla silindi."}
