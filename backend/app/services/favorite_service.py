from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.favorite import Favorite
from app.models.user import User
from app.repositories.anime_repository import AnimeRepository
from app.repositories.favorite_repository import FavoriteRepository
from app.schemas.favorite import FavoriteResponse


class FavoriteService:
    """Favori modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.favorite_repository = FavoriteRepository(db)
        self.anime_repository = AnimeRepository(db)

    # Giriş yapan kullanıcının favori listesini döndürür.
    def list_my_favorites(self, current_user: User) -> list[FavoriteResponse]:
        favorites = self.favorite_repository.list_by_user(current_user.id)
        return [FavoriteResponse.model_validate(item) for item in favorites]

    # Animeyi kullanıcının favorilerine ekler.
    def add_favorite(self, anime_id: int, current_user: User) -> FavoriteResponse:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anime bulunamadı.")

        existing = self.favorite_repository.get_by_user_and_anime(current_user.id, anime_id)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu anime zaten favorilerinizde mevcut.",
            )

        favorite = Favorite(user_id=current_user.id, anime_id=anime_id)
        created = self.favorite_repository.create(favorite)
        return FavoriteResponse.model_validate(created)

    # Animeyi kullanıcının favorilerinden siler.
    def remove_favorite(self, anime_id: int, current_user: User) -> None:
        existing = self.favorite_repository.get_by_user_and_anime(current_user.id, anime_id)
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Favori kaydı bulunamadı.",
            )

        self.favorite_repository.delete(existing)
