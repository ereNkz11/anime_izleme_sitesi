from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.favorite import Favorite


class FavoriteRepository:
    """Favori kayıtlarına ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Kullanıcıya ait favori kayıtlarını oluşturulma zamanına göre döndürür.
    def list_by_user(self, user_id: int) -> list[Favorite]:
        statement = select(Favorite).where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc())
        return list(self.db.scalars(statement).all())

    # Kullanıcı ve anime kimliğine göre favori kaydını döndürür.
    def get_by_user_and_anime(self, user_id: int, anime_id: int) -> Favorite | None:
        statement = select(Favorite).where(Favorite.user_id == user_id, Favorite.anime_id == anime_id)
        return self.db.scalar(statement)

    # Yeni favori kaydı oluşturur.
    def create(self, favorite: Favorite) -> Favorite:
        self.db.add(favorite)
        self.db.commit()
        self.db.refresh(favorite)
        return favorite

    # Favori kaydını siler.
    def delete(self, favorite: Favorite) -> None:
        self.db.delete(favorite)
        self.db.commit()
