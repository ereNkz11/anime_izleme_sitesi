from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class SeasonCreate(BaseModel):
    """Yeni sezon oluşturma isteğinde gönderilen alanları tanımlar."""

    anime_id: int = Field(gt=0)
    season_number: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=255)


class SeasonResponse(BaseModel):
    """Sezon bilgisinin istemciye dönen güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    anime_id: int
    season_number: int
    title: str
