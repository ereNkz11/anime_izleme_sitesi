from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.rating import Rating
from app.models.user import User
from app.repositories.anime_repository import AnimeRepository
from app.repositories.rating_repository import RatingRepository
from app.schemas.rating import RatingCreate, RatingResponse, RatingSummaryResponse


class RatingService:
    """Puan modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.rating_repository = RatingRepository(db)
        self.anime_repository = AnimeRepository(db)

    # Kullanıcının anime puanını oluşturur, varsa günceller.
    def upsert_rating(self, anime_id: int, payload: RatingCreate, current_user: User) -> RatingResponse:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anime bulunamadı.")

        rating = self.rating_repository.get_by_user_and_anime(current_user.id, anime_id)
        if rating is None:
            rating = Rating(
                user_id=current_user.id,
                anime_id=anime_id,
                rating_value=payload.rating_value,
            )
            rating = self.rating_repository.create(rating)
        else:
            rating.rating_value = payload.rating_value
            rating = self.rating_repository.update(rating)

        return RatingResponse.model_validate(rating)

    # Animeye ait puan özetini ve kullanıcının puanını döndürür.
    def get_rating_summary(self, anime_id: int, current_user: User) -> RatingSummaryResponse:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anime bulunamadı.")

        average_rating, total_ratings = self.rating_repository.get_anime_rating_summary(anime_id)
        my_rating_record = self.rating_repository.get_by_user_and_anime(current_user.id, anime_id)

        return RatingSummaryResponse(
            anime_id=anime_id,
            average_rating=round(average_rating, 2),
            total_ratings=total_ratings,
            my_rating=my_rating_record.rating_value if my_rating_record is not None else None,
        )
