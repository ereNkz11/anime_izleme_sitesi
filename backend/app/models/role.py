from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Role(Base):
    """Kullanıcıların yetki seviyelerini tutan rol modelidir."""

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    # Bu rol ile ilişkilendirilmiş tüm kullanıcılar burada tutulur.
    users: Mapped[list[User]] = relationship("User", back_populates="role")
