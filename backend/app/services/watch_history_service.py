from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.watch_history import WatchHistory
from app.repositories.episode_repository import EpisodeRepository
from app.repositories.watch_history_repository import WatchHistoryRepository
from app.schemas.watch_history import WatchHistoryResponse, WatchHistoryUpsert


class WatchHistoryService:
    """İzleme geçmişi modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.watch_history_repository = WatchHistoryRepository(db)
        self.episode_repository = EpisodeRepository(db)

    # Kullanıcının izleme geçmişini döndürür.
    def list_my_history(self, current_user: User) -> list[WatchHistoryResponse]:
        history_items = self.watch_history_repository.list_by_user(current_user.id)
        return [WatchHistoryResponse.model_validate(item) for item in history_items]

    # Kullanıcının belirli bölüm için izleme geçmişini döndürür.
    def get_my_episode_history(self, episode_id: int, current_user: User) -> WatchHistoryResponse:
        history = self.watch_history_repository.get_by_user_and_episode(current_user.id, episode_id)
        if history is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İzleme geçmişi bulunamadı.")

        return WatchHistoryResponse.model_validate(history)

    # Belirli bölüm için izleme geçmişini oluşturur veya günceller.
    def upsert_history(
        self,
        episode_id: int,
        payload: WatchHistoryUpsert,
        current_user: User,
    ) -> WatchHistoryResponse:
        episode = self.episode_repository.get_by_id(episode_id)
        if episode is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bölüm bulunamadı.")

        history = self.watch_history_repository.get_by_user_and_episode(current_user.id, episode_id)
        if history is None:
            history = WatchHistory(
                user_id=current_user.id,
                episode_id=episode_id,
                watched_duration=payload.watched_duration,
                completed_flag=payload.completed_flag,
            )
            history = self.watch_history_repository.create(history)
        else:
            history.watched_duration = payload.watched_duration
            history.completed_flag = payload.completed_flag
            history = self.watch_history_repository.update(history)

        return WatchHistoryResponse.model_validate(history)
