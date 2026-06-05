from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RatingCreate(BaseModel):
    """Puan verme isteğinde beklenen alanları tanımlar."""

    rating_value: int = Field(ge=1, le=10)


class RatingResponse(BaseModel):
    """Puan kaydının API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    anime_id: int
    rating_value: int
    created_at: datetime


class RatingSummaryResponse(BaseModel):
    """Animeye ait puan özetini ve kullanıcının puanını taşır."""

    anime_id: int
    average_rating: float
    total_ratings: int
    my_rating: int | None
