from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class GenreCreate(BaseModel):
    """Yeni tür ekleme isteğinde beklenen alanları tanımlar."""

    name: str = Field(min_length=2, max_length=100)


class GenreUpdate(BaseModel):
    """Tür güncelleme isteğinde beklenen alanları tanımlar."""

    name: str = Field(min_length=2, max_length=100)


class GenreResponse(BaseModel):
    """Tür bilgisinin API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
