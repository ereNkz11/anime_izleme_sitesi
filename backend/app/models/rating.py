from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.anime import Anime
    from app.models.user import User


class Rating(Base):
    """Kullanıcıların anime puanlarını tutan modeldir."""

    __tablename__ = "ratings"
    __table_args__ = (
        UniqueConstraint("user_id", "anime_id", name="uq_ratings_user_id_anime_id"),
        CheckConstraint("rating_value BETWEEN 1 AND 10", name="ck_ratings_rating_value_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    anime_id: Mapped[int] = mapped_column(ForeignKey("animes.id", ondelete="CASCADE"), nullable=False, index=True)
    rating_value: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Puan kaydının kullanıcı ve anime ilişkileri burada tanımlanır.
    user: Mapped[User] = relationship("User", back_populates="ratings")
    anime: Mapped[Anime] = relationship("Anime", back_populates="ratings")
