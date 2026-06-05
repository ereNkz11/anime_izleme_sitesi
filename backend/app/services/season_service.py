from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.season import Season
from app.repositories.anime_repository import AnimeRepository
from app.repositories.season_repository import SeasonRepository
from app.schemas.season import SeasonCreate, SeasonResponse


class SeasonService:
    """Sezon modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.anime_repository = AnimeRepository(db)
        self.season_repository = SeasonRepository(db)

    # Animeye bağlı sezon listesini döndürür.
    def list_seasons_by_anime(self, anime_id: int) -> list[SeasonResponse]:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Anime bulunamadı.",
            )

        seasons = self.season_repository.list_by_anime_id(anime_id)
        return [SeasonResponse.model_validate(season) for season in seasons]

    # Yeni sezon kaydı oluşturur.
    def create_season(self, payload: SeasonCreate) -> SeasonResponse:
        anime = self.anime_repository.get_by_id(payload.anime_id)
        if anime is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Anime bulunamadı.",
            )

        existing = self.season_repository.get_by_anime_and_number(
            payload.anime_id,
            payload.season_number,
        )
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu anime için aynı sezon numarası zaten mevcut.",
            )

        season = Season(
            anime_id=payload.anime_id,
            season_number=payload.season_number,
            title=payload.title.strip(),
        )
        created = self.season_repository.create_season(season)
        return SeasonResponse.model_validate(created)
