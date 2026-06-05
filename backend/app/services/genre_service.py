from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.anime_repository import AnimeRepository
from app.schemas.genre import GenreCreate, GenreResponse, GenreUpdate


class GenreService:
    """Tür modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.anime_repository = AnimeRepository(db)

    # Türleri alfabetik sırayla listeler.
    def list_genres(self) -> list[GenreResponse]:
        genres = self.anime_repository.list_genres()
        return [GenreResponse.model_validate(genre) for genre in genres]

    # Yeni tür kaydı oluşturur ve tekrar eden isimleri engeller.
    def create_genre(self, payload: GenreCreate) -> GenreResponse:
        existing_genre = self.anime_repository.get_genre_by_name(payload.name)
        if existing_genre is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu tür zaten mevcut.",
            )

        genre = self.anime_repository.create_genre(payload.name)
        return GenreResponse.model_validate(genre)

    # Mevcut tür kaydını günceller ve isim çakışmalarını engeller.
    def update_genre(self, genre_id: int, payload: GenreUpdate) -> GenreResponse:
        genre = self.anime_repository.get_genre_by_id(genre_id)
        if genre is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tür bulunamadı.",
            )

        existing_genre = self.anime_repository.get_genre_by_name(payload.name)
        if existing_genre is not None and existing_genre.id != genre_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu tür zaten mevcut.",
            )

        genre.name = payload.name.strip()
        updated_genre = self.anime_repository.update_genre(genre)
        return GenreResponse.model_validate(updated_genre)

    # Tür kaydını siler.
    def delete_genre(self, genre_id: int) -> None:
        genre = self.anime_repository.get_genre_by_id(genre_id)
        if genre is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tür bulunamadı.",
            )

        self.anime_repository.delete_genre(genre)
