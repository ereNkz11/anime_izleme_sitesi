from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class SubscriptionResponse(BaseModel):
    """Abonelik bilgisinin API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    plan_name: str
    start_date: date
    end_date: date
    created_at: datetime


class SubscriptionMeResponse(BaseModel):
    """Kullanıcının mevcut abonelik durumunu döndürür."""

    has_active_subscription: bool
    subscription: SubscriptionResponse | None
