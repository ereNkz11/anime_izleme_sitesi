from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.anime_genre import anime_genres

if TYPE_CHECKING:
    from app.models.anime import Anime


class Genre(Base):
    """Animelerin tür bilgisini saklayan modeldir."""

    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    # Türe bağlı tüm anime kayıtları çoktan çoğa ilişki ile bağlanır.
    animes: Mapped[list[Anime]] = relationship(
        "Anime",
        secondary=anime_genres,
        back_populates="genres",
    )
