from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.watch_history import WatchHistoryResponse, WatchHistoryUpsert
from app.services.watch_history_service import WatchHistoryService


# İzleme geçmişi uç noktaları bu router altında toplanır.
router = APIRouter()


# Watch history service nesnesini dependency olarak üretir.
def get_watch_history_service(db: Annotated[Session, Depends(get_db)]) -> WatchHistoryService:
    return WatchHistoryService(db)


@router.post("/episodes/{episode_id}", response_model=WatchHistoryResponse, summary="Bölüm izleme geçmişini kaydeder")
def upsert_history(
    episode_id: int,
    payload: WatchHistoryUpsert,
    watch_history_service: Annotated[WatchHistoryService, Depends(get_watch_history_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> WatchHistoryResponse:
    """Kullanıcının bölüm bazlı izleme geçmişini oluşturur veya günceller."""
    return watch_history_service.upsert_history(episode_id, payload, current_user)


@router.get("/me", response_model=list[WatchHistoryResponse], summary="Kullanıcının izleme geçmişini döndürür")
def list_my_history(
    watch_history_service: Annotated[WatchHistoryService, Depends(get_watch_history_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[WatchHistoryResponse]:
    """Giriş yapan kullanıcının kendi izleme geçmişi kayıtlarını döndürür."""
    return watch_history_service.list_my_history(current_user)


@router.get("/episodes/{episode_id}", response_model=WatchHistoryResponse, summary="Kullanıcının bölüm geçmişini döndürür")
def get_my_episode_history(
    episode_id: int,
    watch_history_service: Annotated[WatchHistoryService, Depends(get_watch_history_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> WatchHistoryResponse:
    """Giriş yapan kullanıcının ilgili bölüm geçmiş kaydını döndürür."""
    return watch_history_service.get_my_episode_history(episode_id, current_user)
