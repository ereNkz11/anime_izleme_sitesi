from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FavoriteResponse(BaseModel):
    """Favori kaydının istemciye dönen güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    anime_id: int
    created_at: datetime
