from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.episode import Episode
    from app.models.user import User


class WatchHistory(Base):
    """Kullanıcının bölüm bazlı izleme ilerlemesini saklayan modeldir."""

    __tablename__ = "watch_history"
    __table_args__ = (
        UniqueConstraint("user_id", "episode_id", name="uq_watch_history_user_id_episode_id"),
        CheckConstraint("watched_duration >= 0", name="ck_watch_history_watched_duration_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    episode_id: Mapped[int] = mapped_column(ForeignKey("episodes.id", ondelete="CASCADE"), nullable=False, index=True)
    watched_duration: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    completed_flag: Mapped[bool] = mapped_column(nullable=False, default=False, server_default="false")
    last_watched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # İzleme geçmişinin kullanıcı ve bölüm ilişkileri burada tutulur.
    user: Mapped[User] = relationship("User", back_populates="watch_history")
    episode: Mapped[Episode] = relationship("Episode", back_populates="watch_history_records")
