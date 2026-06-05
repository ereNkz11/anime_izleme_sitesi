from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EpisodeCreate(BaseModel):
    """Yeni bölüm oluşturma isteğinde beklenen alanları tanımlar."""

    season_id: int = Field(gt=0)
    episode_number: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=255)
    video_url: str = Field(min_length=1, max_length=500)
    is_premium: bool = False
    duration_seconds: int = Field(ge=0)


class EpisodeResponse(BaseModel):
    """Bölüm bilgisinin API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    season_id: int
    episode_number: int
    title: str
    video_url: str
    is_premium: bool
    duration_seconds: int
    created_at: datetime


class LatestEpisodeResponse(BaseModel):
    """Son eklenen bölüm duyurularında kullanılacak bölüm özetini taşır."""

    episode_id: int
    anime_id: int
    anime_title: str
    anime_slug: str
    season_id: int
    season_number: int
    season_title: str
    episode_number: int
    episode_title: str
    is_premium: bool
    created_at: datetime
