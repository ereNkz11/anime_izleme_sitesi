from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.review import Review
from app.models.user import User
from app.repositories.anime_repository import AnimeRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ReviewCreate, ReviewResponse, ReviewUpdate


class ReviewService:
    """Yorum modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.review_repository = ReviewRepository(db)
        self.anime_repository = AnimeRepository(db)

    # Animeye ait yorum listesini döndürür.
    def list_reviews_by_anime(self, anime_id: int) -> list[ReviewResponse]:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anime bulunamadı.")

        reviews = self.review_repository.list_approved_by_anime(anime_id)
        return [self._to_review_response(item) for item in reviews]

    # Kullanıcı adına yeni yorum kaydı oluşturur.
    def create_review(self, anime_id: int, payload: ReviewCreate, current_user: User) -> ReviewResponse:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anime bulunamadı.")

        existing = self.review_repository.get_by_user_and_anime(current_user.id, anime_id)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Bu anime için zaten yorum yaptınız.",
            )

        review = Review(
            user_id=current_user.id,
            anime_id=anime_id,
            comment=payload.comment.strip(),
            review_status="pending",
        )
        created = self.review_repository.create(review)
        return self._to_review_response(created)

    # Kullanıcının kendi yorum kaydını günceller.
    def update_review(self, review_id: int, payload: ReviewUpdate, current_user: User) -> ReviewResponse:
        review = self.review_repository.get_by_id(review_id)
        if review is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Yorum bulunamadı.")

        if review.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sadece kendi yorumunuzu güncelleyebilirsiniz.",
            )

        review.comment = payload.comment.strip()
        updated = self.review_repository.update(review)
        return self._to_review_response(updated)

    # Kullanıcının kendi yorum kaydını siler.
    def delete_review(self, review_id: int, current_user: User) -> None:
        review = self.review_repository.get_by_id(review_id)
        if review is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Yorum bulunamadı.")

        if review.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sadece kendi yorumunuzu silebilirsiniz.",
            )

        self.review_repository.delete(review)

    def _to_review_response(self, review: Review) -> ReviewResponse:
        reviewer_name = "Kullanıcı"
        reviewer_avatar_url = None
        if review.user is not None:
            reviewer_name = f"{review.user.name} {review.user.surname}".strip()
            reviewer_avatar_url = review.user.avatar_url

        return ReviewResponse(
            id=review.id,
            user_id=review.user_id,
            reviewer_name=reviewer_name,
            reviewer_avatar_url=reviewer_avatar_url,
            anime_id=review.anime_id,
            comment=review.comment,
            review_status=review.review_status,
            created_at=review.created_at,
            updated_at=review.updated_at,
        )
