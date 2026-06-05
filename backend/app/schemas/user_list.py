from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserListCreate(BaseModel):
    """Özel liste oluşturma isteğini temsil eder."""

    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=300)


class UserListUpdate(BaseModel):
    """Özel liste güncelleme isteğini temsil eder."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=300)


class UserListItemCreate(BaseModel):
    """Özel listeye anime ekleme isteğini temsil eder."""

    anime_id: int


class UserListAnimeSummary(BaseModel):
    """Liste öğesindeki anime özetini taşır."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    cover_image_url: str | None


class UserListItemResponse(BaseModel):
    """Özel liste öğesinin istemciye dönen temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    list_id: int
    anime_id: int
    created_at: datetime
    anime: UserListAnimeSummary


class UserListResponse(BaseModel):
    """Özel liste yanıtını temsil eder."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime
    items: list[UserListItemResponse]
