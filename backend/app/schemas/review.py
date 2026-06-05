from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    """Yeni yorum oluşturma isteğinde beklenen alanları tanımlar."""

    comment: str = Field(min_length=1)


class ReviewUpdate(BaseModel):
    """Yorum güncelleme isteğinde gönderilebilecek alanları tanımlar."""

    comment: str = Field(min_length=1)


class ReviewResponse(BaseModel):
    """Yorum bilgisinin API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    reviewer_name: str
    reviewer_avatar_url: str | None
    anime_id: int
    comment: str
    review_status: str
    created_at: datetime
    updated_at: datetime
