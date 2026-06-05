from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.season import Season


class SeasonRepository:
    """Sezon verilerine ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Anime kimliğine bağlı sezonları sıralı şekilde listeler.
    def list_by_anime_id(self, anime_id: int) -> list[Season]:
        statement = (
            select(Season)
            .where(Season.anime_id == anime_id)
            .order_by(Season.season_number.asc())
        )
        return list(self.db.scalars(statement).all())

    # Kimliğe göre sezon kaydını döndürür.
    def get_by_id(self, season_id: int) -> Season | None:
        statement = select(Season).where(Season.id == season_id)
        return self.db.scalar(statement)

    # Aynı anime ve sezon numarasına sahip kaydı kontrol eder.
    def get_by_anime_and_number(self, anime_id: int, season_number: int) -> Season | None:
        statement = select(Season).where(
            Season.anime_id == anime_id,
            Season.season_number == season_number,
        )
        return self.db.scalar(statement)

    # Yeni sezon kaydı oluşturur.
    def create_season(self, season: Season) -> Season:
        self.db.add(season)
        self.db.commit()
        self.db.refresh(season)
        return season
