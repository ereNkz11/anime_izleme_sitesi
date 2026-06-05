from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User
from app.schemas.anime import AnimeCreate, AnimeListResponse, AnimeResponse, AnimeUpdate
from app.services.anime_service import AnimeService


# Anime uç noktaları bu router altında toplanır.
router = APIRouter()


# Anime service nesnesini dependency olarak üretir.
def get_anime_service(db: Annotated[Session, Depends(get_db)]) -> AnimeService:
    return AnimeService(db)


@router.get("", response_model=AnimeListResponse, summary="Anime listesini döndürür")
def list_animes(
    anime_service: Annotated[AnimeService, Depends(get_anime_service)],
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    genre_id: int | None = Query(default=None, ge=1),
) -> AnimeListResponse:
    """Sayfalı, arama destekli ve tür filtreli anime listesi döndürür."""
    return anime_service.list_animes(page=page, limit=limit, search=search, genre_id=genre_id)


@router.get("/{slug}", response_model=AnimeResponse, summary="Slug ile anime detayını döndürür")
def get_anime_detail(
    slug: str,
    anime_service: Annotated[AnimeService, Depends(get_anime_service)],
) -> AnimeResponse:
    """Slug parametresine göre tek anime detayını döndürür."""
    return anime_service.get_anime_by_slug(slug)


@router.post(
    "",
    response_model=AnimeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni anime kaydı oluşturur",
)
def create_anime(
    payload: AnimeCreate,
    anime_service: Annotated[AnimeService, Depends(get_anime_service)],
    current_user: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> AnimeResponse:
    """Yeni anime kaydı oluşturur, slug değerini otomatik ve benzersiz üretir."""
    return anime_service.create_anime(payload, current_user)


@router.put("/{anime_id}", response_model=AnimeResponse, summary="Anime kaydını günceller")
def update_anime(
    anime_id: int,
    payload: AnimeUpdate,
    anime_service: Annotated[AnimeService, Depends(get_anime_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> AnimeResponse:
    """Anime kaydını kimliğine göre günceller."""
    return anime_service.update_anime(anime_id, payload)


@router.delete("/{anime_id}", summary="Anime kaydını siler")
def delete_anime(
    anime_id: int,
    anime_service: Annotated[AnimeService, Depends(get_anime_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> dict[str, str]:
    """Anime kaydını kimliğine göre siler."""
    anime_service.delete_anime(anime_id)
    return {"message": "Anime başarıyla silindi."}
