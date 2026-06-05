from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.anime import Anime
    from app.models.user_list import UserList


class UserListItem(Base):
    """Özel liste içindeki anime üyelik kaydını temsil eder."""

    __tablename__ = "user_list_items"
    __table_args__ = (
        UniqueConstraint("list_id", "anime_id", name="uq_user_list_items_list_id_anime_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    list_id: Mapped[int] = mapped_column(ForeignKey("user_lists.id", ondelete="CASCADE"), index=True, nullable=False)
    anime_id: Mapped[int] = mapped_column(ForeignKey("animes.id", ondelete="CASCADE"), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user_list: Mapped[UserList] = relationship("UserList", back_populates="items")
    anime: Mapped[Anime] = relationship("Anime", back_populates="list_items")
