from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.rating import RatingCreate, RatingResponse, RatingSummaryResponse
from app.services.rating_service import RatingService


# Puan uç noktaları bu router altında toplanır.
router = APIRouter()


# Rating service nesnesini dependency olarak üretir.
def get_rating_service(db: Annotated[Session, Depends(get_db)]) -> RatingService:
    return RatingService(db)


@router.post("/{anime_id}", response_model=RatingResponse, summary="Animeye puan verir veya günceller")
def upsert_rating(
    anime_id: int,
    payload: RatingCreate,
    rating_service: Annotated[RatingService, Depends(get_rating_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> RatingResponse:
    """Kullanıcının anime puanını oluşturur veya mevcut kaydı günceller."""
    return rating_service.upsert_rating(anime_id, payload, current_user)


@router.get("/anime/{anime_id}", response_model=RatingSummaryResponse, summary="Anime puan özetini döndürür")
def get_rating_summary(
    anime_id: int,
    rating_service: Annotated[RatingService, Depends(get_rating_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> RatingSummaryResponse:
    """Anime puan ortalamasını ve kullanıcının puanını birlikte döndürür."""
    return rating_service.get_rating_summary(anime_id, current_user)
