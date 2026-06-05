from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.genre import GenreResponse


class AnimeCreate(BaseModel):
    """Yeni anime oluşturma isteğinde gönderilen alanları tanımlar."""

    mal_id: int | None = Field(default=None, gt=0)
    title: str = Field(min_length=1, max_length=255)
    slug: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    release_year: int | None = Field(default=None, ge=1900, le=2100)
    age_rating: str | None = Field(default=None, max_length=20)
    cover_image_url: str | None = Field(default=None, max_length=500)
    genre_ids: list[int] = Field(default_factory=list)


class AnimeUpdate(BaseModel):
    """Anime güncelleme isteğinde gönderilebilecek alanları tanımlar."""

    mal_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    slug: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    release_year: int | None = Field(default=None, ge=1900, le=2100)
    age_rating: str | None = Field(default=None, max_length=20)
    cover_image_url: str | None = Field(default=None, max_length=500)
    genre_ids: list[int] | None = None


class AnimeResponse(BaseModel):
    """Anime bilgisinin API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    mal_id: int | None
    title: str
    slug: str
    description: str | None
    release_year: int | None
    age_rating: str | None
    cover_image_url: str | None
    created_by: int | None
    created_at: datetime
    updated_at: datetime
    genres: list[GenreResponse]


class AnimeListResponse(BaseModel):
    """Sayfalı anime listeleme sonuçlarını taşır."""

    page: int
    limit: int
    total: int
    total_pages: int
    items: list[AnimeResponse]
