from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.review import Review


class ReviewRepository:
    """Yorum kayıtlarına ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Animeye ait yorumları oluşturulma zamanına göre döndürür.
    def list_by_anime(self, anime_id: int) -> list[Review]:
        statement = select(Review).where(Review.anime_id == anime_id).order_by(Review.created_at.desc())
        return list(self.db.scalars(statement).all())

    # Animeye ait onaylı yorumları oluşturulma zamanına göre döndürür.
    def list_approved_by_anime(self, anime_id: int) -> list[Review]:
        statement = (
            select(Review)
            .options(selectinload(Review.user))
            .where(Review.anime_id == anime_id, Review.review_status == "approved")
            .order_by(Review.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    # Animeye ait ve kullanıcıya özel yorumları döndürür.
    def list_by_anime_and_user(self, anime_id: int, user_id: int) -> list[Review]:
        statement = (
            select(Review)
            .where(Review.anime_id == anime_id, Review.user_id == user_id)
            .order_by(Review.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    # Kimliğe göre yorum kaydını döndürür.
    def get_by_id(self, review_id: int) -> Review | None:
        statement = select(Review).where(Review.id == review_id)
        return self.db.scalar(statement)

    # Kullanıcı ve anime kimliğine göre yorum kaydını döndürür.
    def get_by_user_and_anime(self, user_id: int, anime_id: int) -> Review | None:
        statement = select(Review).where(Review.user_id == user_id, Review.anime_id == anime_id)
        return self.db.scalar(statement)

    # Yeni yorum kaydı oluşturur.
    def create(self, review: Review) -> Review:
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)
        return self.get_by_id(review.id) or review

    # Yorum kaydını günceller.
    def update(self, review: Review) -> Review:
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)
        return review

    # Yorum kaydını siler.
    def delete(self, review: Review) -> None:
        self.db.delete(review)
        self.db.commit()
