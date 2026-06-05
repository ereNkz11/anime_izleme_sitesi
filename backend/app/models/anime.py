from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.anime_genre import anime_genres

if TYPE_CHECKING:
    from app.models.favorite import Favorite
    from app.models.genre import Genre
    from app.models.rating import Rating
    from app.models.review import Review
    from app.models.season import Season
    from app.models.user_list_item import UserListItem
    from app.models.user import User


class Anime(Base):
    """Anime içeriklerinin temel alanlarını ve ilişkilerini tutan modeldir."""

    __tablename__ = "animes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    mal_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    age_rating: Mapped[str | None] = mapped_column(String(20), nullable=True)
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Animeye ait ilişkili kayıtlar burada tanımlanır.
    creator: Mapped[User | None] = relationship("User", back_populates="created_animes")
    genres: Mapped[list[Genre]] = relationship(
        "Genre",
        secondary=anime_genres,
        back_populates="animes",
    )
    seasons: Mapped[list[Season]] = relationship("Season", back_populates="anime", cascade="all, delete-orphan")
    favorites: Mapped[list[Favorite]] = relationship("Favorite", back_populates="anime", cascade="all, delete-orphan")
    reviews: Mapped[list[Review]] = relationship("Review", back_populates="anime", cascade="all, delete-orphan")
    ratings: Mapped[list[Rating]] = relationship("Rating", back_populates="anime", cascade="all, delete-orphan")
    list_items: Mapped[list[UserListItem]] = relationship(
        "UserListItem",
        back_populates="anime",
        cascade="all, delete-orphan",
    )
