from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.subscription import Subscription
from app.models.user import User
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.subscription import SubscriptionMeResponse, SubscriptionResponse


class SubscriptionService:
    """Abonelik modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.subscription_repository = SubscriptionRepository(db)

    # Kullanıcının aktif aboneliği olup olmadığını kontrol eden yardımcı fonksiyondur.
    def has_premium_access(self, user_id: int) -> bool:
        today = date.today()
        active_subscription = self.subscription_repository.get_active_by_user(user_id, today)
        return active_subscription is not None

    # Kullanıcının abonelik durumunu döndürür.
    def get_my_subscription(self, current_user: User) -> SubscriptionMeResponse:
        latest_subscription = self.subscription_repository.get_latest_by_user(current_user.id)
        return SubscriptionMeResponse(
            has_active_subscription=self.has_premium_access(current_user.id),
            subscription=SubscriptionResponse.model_validate(latest_subscription)
            if latest_subscription is not None
            else None,
        )

    # Demo amaçlı mock abonelik satın alma kaydı oluşturur.
    def mock_buy(self, current_user: User) -> SubscriptionResponse:
        start_date = date.today()
        end_date = start_date + timedelta(days=30)
        subscription = Subscription(
            user_id=current_user.id,
            plan_name="demo_premium",
            start_date=start_date,
            end_date=end_date,
        )
        created = self.subscription_repository.create(subscription)
        return SubscriptionResponse.model_validate(created)
