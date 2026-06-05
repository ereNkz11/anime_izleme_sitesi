from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.anime import Anime
    from app.models.episode import Episode


class Season(Base):
    """Bir animeye bağlı sezon kayıtlarını tutan modeldir."""

    __tablename__ = "seasons"
    __table_args__ = (
        UniqueConstraint("anime_id", "season_number", name="uq_seasons_anime_id_season_number"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    anime_id: Mapped[int] = mapped_column(ForeignKey("animes.id", ondelete="CASCADE"), nullable=False, index=True)
    season_number: Mapped[int] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    # Sezonun ait olduğu anime ve bölüm listesi ilişki ile bağlanır.
    anime: Mapped[Anime] = relationship("Anime", back_populates="seasons")
    episodes: Mapped[list[Episode]] = relationship("Episode", back_populates="season", cascade="all, delete-orphan")
