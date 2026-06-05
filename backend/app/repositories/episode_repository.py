from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.anime import Anime
from app.models.episode import Episode
from app.models.season import Season


class EpisodeRepository:
    """Bölüm verilerine ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Sezona bağlı bölümleri bölüm numarasına göre listeler.
    def list_by_season_id(self, season_id: int) -> list[Episode]:
        statement = (
            select(Episode)
            .where(Episode.season_id == season_id)
            .order_by(Episode.episode_number.asc())
        )
        return list(self.db.scalars(statement).all())

    # Kimliğe göre bölüm kaydını döndürür.
    def get_by_id(self, episode_id: int) -> Episode | None:
        statement = select(Episode).where(Episode.id == episode_id)
        return self.db.scalar(statement)

    # Aynı sezon ve bölüm numarasına sahip kaydı kontrol eder.
    def get_by_season_and_number(self, season_id: int, episode_number: int) -> Episode | None:
        statement = select(Episode).where(
            Episode.season_id == season_id,
            Episode.episode_number == episode_number,
        )
        return self.db.scalar(statement)

    # Yeni bölüm kaydı oluşturur.
    def create_episode(self, episode: Episode) -> Episode:
        self.db.add(episode)
        self.db.commit()
        self.db.refresh(episode)
        return episode

    # Son eklenen bölümleri anime ve sezon bilgileriyle birlikte listeler.
    def list_latest_with_context(self, limit: int) -> list[tuple[Episode, Season, Anime]]:
        statement = (
            select(Episode, Season, Anime)
            .join(Season, Season.id == Episode.season_id)
            .join(Anime, Anime.id == Season.anime_id)
            .order_by(Episode.created_at.desc(), Episode.id.desc())
            .limit(limit)
        )
        rows = self.db.execute(statement).all()
        return [(episode, season, anime) for episode, season, anime in rows]
