from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.watch_history import WatchHistory


class WatchHistoryRepository:
    """İzleme geçmişi kayıtlarına ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Kullanıcıya ait tüm izleme geçmişini son izlenme zamanına göre döndürür.
    def list_by_user(self, user_id: int) -> list[WatchHistory]:
        statement = (
            select(WatchHistory)
            .where(WatchHistory.user_id == user_id)
            .order_by(WatchHistory.last_watched_at.desc())
        )
        return list(self.db.scalars(statement).all())

    # Kullanıcı ve bölüm kimliğine göre izleme geçmişi kaydını döndürür.
    def get_by_user_and_episode(self, user_id: int, episode_id: int) -> WatchHistory | None:
        statement = select(WatchHistory).where(
            WatchHistory.user_id == user_id,
            WatchHistory.episode_id == episode_id,
        )
        return self.db.scalar(statement)

    # Yeni izleme geçmişi kaydı oluşturur.
    def create(self, history: WatchHistory) -> WatchHistory:
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        return history

    # İzleme geçmişi kaydını günceller.
    def update(self, history: WatchHistory) -> WatchHistory:
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        return history
