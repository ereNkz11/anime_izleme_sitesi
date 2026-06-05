from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.season import Season
    from app.models.watch_history import WatchHistory


class Episode(Base):
    """Sezonlara bağlı bölüm bilgilerini saklayan modeldir."""

    __tablename__ = "episodes"
    __table_args__ = (
        CheckConstraint("duration_seconds >= 0", name="ck_episodes_duration_seconds_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    season_id: Mapped[int] = mapped_column(ForeignKey("seasons.id", ondelete="CASCADE"), nullable=False, index=True)
    episode_number: Mapped[int] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    video_url: Mapped[str] = mapped_column(String(500), nullable=False)
    is_premium: Mapped[bool] = mapped_column(nullable=False, default=False, server_default="false")
    duration_seconds: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Bölümün ait olduğu sezon ve izleme geçmişi kayıtları tanımlanır.
    season: Mapped[Season] = relationship("Season", back_populates="episodes")
    watch_history_records: Mapped[list[WatchHistory]] = relationship(
        "WatchHistory",
        back_populates="episode",
        cascade="all, delete-orphan",
    )
