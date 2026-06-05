from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.anime import Anime
    from app.models.favorite import Favorite
    from app.models.rating import Rating
    from app.models.review import Review
    from app.models.role import Role
    from app.models.subscription import Subscription
    from app.models.user_list import UserList
    from app.models.watch_history import WatchHistory


class User(Base):
    """Platform kullanıcı bilgilerini ve ilişkilerini taşıyan modeldir."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False)
    account_status: Mapped[str] = mapped_column(String(30), nullable=False, default="active", server_default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Kullanıcının rol kaydı ile ilişkisi burada tanımlanır.
    role: Mapped[Role] = relationship("Role", back_populates="users")
    favorites: Mapped[list[Favorite]] = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    reviews: Mapped[list[Review]] = relationship("Review", back_populates="user", cascade="all, delete-orphan")
    ratings: Mapped[list[Rating]] = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
    watch_history: Mapped[list[WatchHistory]] = relationship(
        "WatchHistory",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    subscriptions: Mapped[list[Subscription]] = relationship(
        "Subscription",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    created_animes: Mapped[list[Anime]] = relationship("Anime", back_populates="creator")
    lists: Mapped[list[UserList]] = relationship("UserList", back_populates="user", cascade="all, delete-orphan")
