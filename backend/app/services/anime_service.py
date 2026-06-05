from __future__ import annotations

import math
import re
import unicodedata

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.anime import Anime
from app.models.season import Season
from app.models.user import User
from app.repositories.anime_repository import AnimeRepository
from app.repositories.season_repository import SeasonRepository
from app.schemas.anime import AnimeCreate, AnimeListResponse, AnimeResponse, AnimeUpdate


class AnimeService:
    """Anime modülüne ait iş kuralları ve doğrulama adımlarını yönetir."""

    def __init__(self, db: Session) -> None:
        self.anime_repository = AnimeRepository(db)
        self.season_repository = SeasonRepository(db)

    # Sayfalama, arama ve tür filtresi ile anime listesini döndürür.
    def list_animes(
        self,
        *,
        page: int,
        limit: int,
        search: str | None,
        genre_id: int | None,
    ) -> AnimeListResponse:
        items, total = self.anime_repository.list_animes(
            page=page,
            limit=limit,
            search=search,
            genre_id=genre_id,
        )

        total_pages = math.ceil(total / limit) if total > 0 else 0
        return AnimeListResponse(
            page=page,
            limit=limit,
            total=total,
            total_pages=total_pages,
            items=[AnimeResponse.model_validate(item) for item in items],
        )

    # Slug bilgisiyle anime detayını döndürür.
    def get_anime_by_slug(self, slug: str) -> AnimeResponse:
        anime = self.anime_repository.get_by_slug(slug)
        if anime is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Anime bulunamadı.",
            )

        return AnimeResponse.model_validate(anime)

    # Yeni anime kaydı oluşturur ve benzersiz slug üretir.
    def create_anime(self, payload: AnimeCreate, current_user: User) -> AnimeResponse:
        genre_records = self._validate_genres(payload.genre_ids)
        final_slug = self._generate_unique_slug(payload.slug or payload.title)

        anime = Anime(
            mal_id=payload.mal_id,
            title=payload.title.strip(),
            slug=final_slug,
            description=payload.description,
            release_year=payload.release_year,
            age_rating=payload.age_rating,
            cover_image_url=payload.cover_image_url,
            created_by=current_user.id,
        )

        created_anime = self.anime_repository.create_anime(anime, genre_records)

        default_season = self.season_repository.get_by_anime_and_number(created_anime.id, 1)
        if default_season is None:
            self.season_repository.create_season(
                Season(
                    anime_id=created_anime.id,
                    season_number=1,
                    title="1. Sezon",
                )
            )

        return AnimeResponse.model_validate(created_anime)

    # Anime kaydını günceller ve gerekli kontrolleri uygular.
    def update_anime(self, anime_id: int, payload: AnimeUpdate) -> AnimeResponse:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Anime bulunamadı.",
            )

        if payload.title is not None:
            anime.title = payload.title.strip()

        if payload.slug is not None:
            anime.slug = self._generate_unique_slug(payload.slug, exclude_anime_id=anime.id)

        if payload.mal_id is not None:
            anime.mal_id = payload.mal_id

        if payload.description is not None:
            anime.description = payload.description

        if payload.release_year is not None:
            anime.release_year = payload.release_year

        if payload.age_rating is not None:
            anime.age_rating = payload.age_rating

        if payload.cover_image_url is not None:
            anime.cover_image_url = payload.cover_image_url

        genres = None
        if payload.genre_ids is not None:
            genres = self._validate_genres(payload.genre_ids)

        updated_anime = self.anime_repository.update_anime(anime, genres)
        return AnimeResponse.model_validate(updated_anime)

    # Anime kaydını siler.
    def delete_anime(self, anime_id: int) -> None:
        anime = self.anime_repository.get_by_id(anime_id)
        if anime is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Anime bulunamadı.",
            )

        self.anime_repository.delete_anime(anime)

    # Tür kimliklerinin geçerli olduğunu kontrol edip kayıtları döndürür.
    def _validate_genres(self, genre_ids: list[int]) -> list:
        if not genre_ids:
            return []

        unique_ids = sorted(set(genre_ids))
        genres = self.anime_repository.get_genres_by_ids(unique_ids)
        if len(genres) != len(unique_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Seçilen türlerden biri veya birkaçı bulunamadı.",
            )
        return genres

    # Gönderilen metni URL dostu slug formatına dönüştürür.
    def _slugify(self, value: str) -> str:
        turkish_char_map = str.maketrans(
            {
                "ç": "c",
                "Ç": "c",
                "ğ": "g",
                "Ğ": "g",
                "ı": "i",
                "İ": "i",
                "ö": "o",
                "Ö": "o",
                "ş": "s",
                "Ş": "s",
                "ü": "u",
                "Ü": "u",
            }
        )
        normalized = unicodedata.normalize("NFKD", value.translate(turkish_char_map))
        ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_value).strip("-").lower()
        return slug or "anime"

    # Slug değerinin benzersiz olmasını sağlayarak son değeri üretir.
    def _generate_unique_slug(self, raw_value: str, exclude_anime_id: int | None = None) -> str:
        base_slug = self._slugify(raw_value)
        candidate_slug = base_slug
        counter = 1

        while True:
            existing = self.anime_repository.get_by_slug_value(candidate_slug)
            if existing is None or existing.id == exclude_anime_id:
                return candidate_slug

            counter += 1
            candidate_slug = f"{base_slug}-{counter}"
