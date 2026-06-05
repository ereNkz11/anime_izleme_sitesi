from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.v1.deps import require_roles
from app.core.database import get_db
from app.models.user import User
from app.schemas.season import SeasonCreate, SeasonResponse
from app.services.season_service import SeasonService


# Sezon uç noktaları bu router altında toplanır.
router = APIRouter()


# Season service nesnesini dependency olarak üretir.
def get_season_service(db: Annotated[Session, Depends(get_db)]) -> SeasonService:
    return SeasonService(db)


@router.get(
    "/anime/{anime_id}/seasons",
    response_model=list[SeasonResponse],
    summary="Animeye bağlı sezon listesini döndürür",
)
def list_seasons_by_anime(
    anime_id: int,
    season_service: Annotated[SeasonService, Depends(get_season_service)],
) -> list[SeasonResponse]:
    """Belirli bir animeye bağlı tüm sezon kayıtlarını döndürür."""
    return season_service.list_seasons_by_anime(anime_id)


@router.post(
    "/seasons",
    response_model=SeasonResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni sezon kaydı oluşturur",
)
def create_season(
    payload: SeasonCreate,
    season_service: Annotated[SeasonService, Depends(get_season_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> SeasonResponse:
    """Yeni sezon kaydını yalnızca yetkili roller için oluşturur."""
    return season_service.create_season(payload)
