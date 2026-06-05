from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.subscription import Subscription


class SubscriptionRepository:
    """Abonelik kayıtlarına ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Kullanıcının güncel aktif abonelik kaydını döndürür.
    def get_active_by_user(self, user_id: int, today: date) -> Subscription | None:
        statement = (
            select(Subscription)
            .where(
                Subscription.user_id == user_id,
                Subscription.start_date <= today,
                Subscription.end_date >= today,
            )
            .order_by(Subscription.end_date.desc())
        )
        return self.db.scalar(statement)

    # Kullanıcıya ait son oluşturulan abonelik kaydını döndürür.
    def get_latest_by_user(self, user_id: int) -> Subscription | None:
        statement = (
            select(Subscription)
            .where(Subscription.user_id == user_id)
            .order_by(Subscription.created_at.desc())
        )
        return self.db.scalar(statement)

    # Yeni abonelik kaydı oluşturur.
    def create(self, subscription: Subscription) -> Subscription:
        self.db.add(subscription)
        self.db.commit()
        self.db.refresh(subscription)
        return subscription
