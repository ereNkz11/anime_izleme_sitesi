from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WatchHistoryUpsert(BaseModel):
    """İzleme geçmişi oluşturma/güncelleme isteğinde beklenen alanları tanımlar."""

    watched_duration: int = Field(ge=0)
    completed_flag: bool = False


class WatchHistoryResponse(BaseModel):
    """İzleme geçmişi bilgisinin API yanıtındaki güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    episode_id: int
    watched_duration: int
    completed_flag: bool
    last_watched_at: datetime
