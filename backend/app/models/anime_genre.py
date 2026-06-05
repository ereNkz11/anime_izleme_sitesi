from sqlalchemy import Column, ForeignKey, Table

from app.core.database import Base


# Anime ve türler arasındaki çoktan çoğa ilişkiyi taşıyan ara tablo tanımıdır.
anime_genres = Table(
    "anime_genres",
    Base.metadata,
    Column("anime_id", ForeignKey("animes.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True),
)
