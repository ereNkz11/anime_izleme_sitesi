from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.subscription import SubscriptionMeResponse, SubscriptionResponse
from app.services.subscription_service import SubscriptionService


# Abonelik uç noktaları bu router altında toplanır.
router = APIRouter()


# Subscription service nesnesini dependency olarak üretir.
def get_subscription_service(db: Annotated[Session, Depends(get_db)]) -> SubscriptionService:
    return SubscriptionService(db)


@router.get("/me", response_model=SubscriptionMeResponse, summary="Kullanıcının abonelik durumunu döndürür")
def get_my_subscription(
    subscription_service: Annotated[SubscriptionService, Depends(get_subscription_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> SubscriptionMeResponse:
    """Giriş yapan kullanıcının abonelik durumunu döndürür."""
    return subscription_service.get_my_subscription(current_user)


@router.post(
    "/mock-buy",
    response_model=SubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Demo abonelik oluşturur",
)
def mock_buy(
    subscription_service: Annotated[SubscriptionService, Depends(get_subscription_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> SubscriptionResponse:
    """Test amaçlı demo premium abonelik kaydı oluşturur."""
    return subscription_service.mock_buy(current_user)
