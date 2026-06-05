from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.episode import Episode
from app.repositories.episode_repository import EpisodeRepository
from app.repositories.season_repository import SeasonRepository
from app.schemas.episode import EpisodeCreate, EpisodeResponse, LatestEpisodeResponse


class EpisodeService:
    """Bölüm modülüne ait iş kurallarını ve doğrulamaları yönetir."""

    def __init__(self, db: Session) -> None:
        self.episode_repository = EpisodeRepository(db)
        self.season_repository = SeasonRepository(db)

    # Sezona bağlı bölüm listesini döndürür.
    def list_episodes_by_season(self, season_id: int) -> list[EpisodeResponse]:
        season = self.season_repository.get_by_id(season_id)
        if season is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sezon bulunamadı.",
            )

        episodes = self.episode_repository.list_by_season_id(season_id)
        return [EpisodeResponse.model_validate(episode) for episode in episodes]

    # Kimliğe göre tek bölüm detayını döndürür.
    def get_episode_by_id(self, episode_id: int) -> EpisodeResponse:
        episode = self.get_episode_entity_by_id(episode_id)
        return EpisodeResponse.model_validate(episode)

    # Kimliğe göre tek bölüm model kaydını döndürür.
    def get_episode_entity_by_id(self, episode_id: int) -> Episode:
        episode = self.episode_repository.get_by_id(episode_id)
        if episode is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Bölüm bulunamadı.",
            )

        return episode

    # Yeni bölüm kaydı oluşturur.
    def create_episode(self, payload: EpisodeCreate) -> EpisodeResponse:
        season = self.season_repository.get_by_id(payload.season_id)
        if season is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sezon bulunamadı.",
            )

        existing = self.episode_repository.get_by_season_and_number(
            payload.season_id,
            payload.episode_number,
        )
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu sezon için aynı bölüm numarası zaten mevcut.",
            )

        episode = Episode(
            season_id=payload.season_id,
            episode_number=payload.episode_number,
            title=payload.title.strip(),
            video_url=payload.video_url.strip(),
            is_premium=payload.is_premium,
            duration_seconds=payload.duration_seconds,
        )
        created = self.episode_repository.create_episode(episode)
        return EpisodeResponse.model_validate(created)

    # Son eklenen bölümleri duyuru alanı için döndürür.
    def list_latest_episodes(self, limit: int = 10) -> list[LatestEpisodeResponse]:
        items = self.episode_repository.list_latest_with_context(limit)
        return [
            LatestEpisodeResponse(
                episode_id=episode.id,
                anime_id=anime.id,
                anime_title=anime.title,
                anime_slug=anime.slug,
                season_id=season.id,
                season_number=season.season_number,
                season_title=season.title,
                episode_number=episode.episode_number,
                episode_title=episode.title,
                is_premium=episode.is_premium,
                created_at=episode.created_at,
            )
            for episode, season, anime in items
        ]
