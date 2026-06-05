from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.anime import Anime
from app.models.anime_genre import anime_genres
from app.models.genre import Genre


class AnimeRepository:
    """Anime ve tür tablolarına ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Arama ve tür filtresi destekli sayfalı anime listesi döndürür.
    def list_animes(
        self,
        *,
        page: int,
        limit: int,
        search: str | None,
        genre_id: int | None,
    ) -> tuple[list[Anime], int]:
        statement = select(Anime)

        if search:
            statement = statement.where(func.lower(Anime.title).like(f"%{search.strip().lower()}%"))

        if genre_id is not None:
            statement = statement.join(anime_genres, anime_genres.c.anime_id == Anime.id).where(
                anime_genres.c.genre_id == genre_id
            )

        statement = statement.distinct()
        total_statement = select(func.count()).select_from(statement.order_by(None).subquery())
        total = self.db.scalar(total_statement) or 0

        items_statement = (
            statement.options(selectinload(Anime.genres))
            .order_by(Anime.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        items = list(self.db.scalars(items_statement).all())
        return items, total

    # Slug değerine göre anime kaydını tür ilişkileri ile birlikte döndürür.
    def get_by_slug(self, slug: str) -> Anime | None:
        statement = (
            select(Anime)
            .options(selectinload(Anime.genres))
            .where(Anime.slug == slug.strip().lower())
        )
        return self.db.scalar(statement)

    # Kimliğe göre anime kaydını tür ilişkileri ile birlikte döndürür.
    def get_by_id(self, anime_id: int) -> Anime | None:
        statement = select(Anime).options(selectinload(Anime.genres)).where(Anime.id == anime_id)
        return self.db.scalar(statement)

    # Slug değerinin kullanımda olup olmadığını kontrol eder.
    def get_by_slug_value(self, slug: str) -> Anime | None:
        statement = select(Anime).where(Anime.slug == slug.strip().lower())
        return self.db.scalar(statement)

    # İlgili tür kimliklerine göre tür kayıtlarını topluca getirir.
    def get_genres_by_ids(self, genre_ids: list[int]) -> list[Genre]:
        if not genre_ids:
            return []

        statement = select(Genre).where(Genre.id.in_(genre_ids))
        return list(self.db.scalars(statement).all())

    # Türleri isim sıralı şekilde listeler.
    def list_genres(self) -> list[Genre]:
        statement = select(Genre).order_by(Genre.name.asc())
        return list(self.db.scalars(statement).all())

    # Tür adını büyük-küçük harf duyarsız biçimde arar.
    def get_genre_by_name(self, name: str) -> Genre | None:
        statement = select(Genre).where(func.lower(Genre.name) == name.strip().lower())
        return self.db.scalar(statement)

    # Kimliğe göre tek tür kaydını döndürür.
    def get_genre_by_id(self, genre_id: int) -> Genre | None:
        statement = select(Genre).where(Genre.id == genre_id)
        return self.db.scalar(statement)

    # Yeni tür kaydı oluşturur.
    def create_genre(self, name: str) -> Genre:
        genre = Genre(name=name.strip())
        self.db.add(genre)
        self.db.commit()
        self.db.refresh(genre)
        return genre

    # Mevcut tür kaydını günceller.
    def update_genre(self, genre: Genre) -> Genre:
        self.db.add(genre)
        self.db.commit()
        self.db.refresh(genre)
        return genre

    # Tür kaydını kalıcı olarak siler.
    def delete_genre(self, genre: Genre) -> None:
        self.db.delete(genre)
        self.db.commit()

    # Yeni anime kaydı oluşturur ve tür ilişkilerini ekler.
    def create_anime(self, anime: Anime, genres: list[Genre]) -> Anime:
        anime.genres = genres
        self.db.add(anime)
        self.db.commit()
        self.db.refresh(anime)
        return self.get_by_id(anime.id) or anime

    # Anime kaydını günceller ve tür ilişkilerini yeniler.
    def update_anime(self, anime: Anime, genres: list[Genre] | None = None) -> Anime:
        if genres is not None:
            anime.genres = genres

        self.db.add(anime)
        self.db.commit()
        self.db.refresh(anime)
        return self.get_by_id(anime.id) or anime

    # Anime kaydını kalıcı olarak siler.
    def delete_anime(self, anime: Anime) -> None:
        self.db.delete(anime)
        self.db.commit()
