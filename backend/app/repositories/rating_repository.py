from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.rating import Rating


class RatingRepository:
    """Puan kayıtlarına ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Kullanıcı ve anime kimliğine göre puan kaydını döndürür.
    def get_by_user_and_anime(self, user_id: int, anime_id: int) -> Rating | None:
        statement = select(Rating).where(Rating.user_id == user_id, Rating.anime_id == anime_id)
        return self.db.scalar(statement)

    # Animeye ait puanların ortalamasını ve toplam adedini döndürür.
    def get_anime_rating_summary(self, anime_id: int) -> tuple[float, int]:
        statement = select(func.avg(Rating.rating_value), func.count(Rating.id)).where(Rating.anime_id == anime_id)
        average, count = self.db.execute(statement).one()
        average_value = float(average) if average is not None else 0.0
        total_count = int(count or 0)
        return average_value, total_count

    # Yeni puan kaydı oluşturur.
    def create(self, rating: Rating) -> Rating:
        self.db.add(rating)
        self.db.commit()
        self.db.refresh(rating)
        return rating

    # Puan kaydını günceller.
    def update(self, rating: Rating) -> Rating:
        self.db.add(rating)
        self.db.commit()
        self.db.refresh(rating)
        return rating
