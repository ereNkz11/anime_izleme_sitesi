from __future__ import annotations

from collections.abc import Callable, Generator
from itertools import count

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.core.security import create_access_token, get_password_hash
from app.db.base import Base
from app.main import app
from app.models.anime import Anime
from app.models.genre import Genre
from app.models.role import Role
from app.models.season import Season
from app.models.user import User


_user_counter = count(1)
_genre_counter = count(1)
_anime_counter = count(1)


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Her test için izole bir SQLite oturumu üretir."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)

    Base.metadata.create_all(bind=engine)
    session = testing_session_local()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Test istemcisine test veritabanını enjekte eder."""

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def create_role(db_session: Session) -> Callable[[str], Role]:
    """Test içinde istenen rolü üretir veya mevcut rolü döndürür."""

    def factory(name: str) -> Role:
        existing = db_session.scalar(select(Role).where(Role.name == name))
        if existing is not None:
            return existing

        role = Role(name=name)
        db_session.add(role)
        db_session.commit()
        db_session.refresh(role)
        return role

    return factory


@pytest.fixture
def create_user(db_session: Session, create_role: Callable[[str], Role]) -> Callable[..., User]:
    """Özelleştirilebilir kullanıcı kayıtları üretir."""

    def factory(
        *,
        role_name: str = "member",
        password: str = "password123",
        account_status: str = "active",
        email: str | None = None,
        name: str = "Test",
        surname: str = "User",
    ) -> User:
        role = create_role(role_name)
        index = next(_user_counter)
        user = User(
            name=name,
            surname=surname,
            email=email or f"user{index}@example.com",
            password_hash=get_password_hash(password),
            role_id=role.id,
            account_status=account_status,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return db_session.scalar(select(User).where(User.id == user.id)) or user

    return factory


@pytest.fixture
def create_genre(db_session: Session) -> Callable[[str | None], Genre]:
    """Anime testlerinde kullanılacak tür kayıtlarını üretir."""

    def factory(name: str | None = None) -> Genre:
        genre = Genre(name=name or f"Genre {next(_genre_counter)}")
        db_session.add(genre)
        db_session.commit()
        db_session.refresh(genre)
        return genre

    return factory


@pytest.fixture
def create_anime(db_session: Session, create_user: Callable[..., User]) -> Callable[..., Anime]:
    """Listeleme ve filtreleme testleri için anime kayıtları üretir."""

    def factory(
        *,
        title: str | None = None,
        slug: str | None = None,
        genres: list[Genre] | None = None,
        created_by: int | None = None,
    ) -> Anime:
        owner = create_user(role_name="admin") if created_by is None else None
        index = next(_anime_counter)
        anime = Anime(
            title=title or f"Anime {index}",
            slug=slug or f"anime-{index}",
            description="Test açıklaması",
            release_year=2024,
            age_rating="13+",
            cover_image_url="https://example.com/cover.jpg",
            created_by=created_by or (owner.id if owner is not None else None),
        )
        anime.genres = genres or []
        db_session.add(anime)
        db_session.commit()
        db_session.refresh(anime)
        return db_session.scalar(select(Anime).where(Anime.id == anime.id)) or anime

    return factory


@pytest.fixture
def auth_headers() -> Callable[[User, str | None], dict[str, str]]:
    """İstenen kullanıcı için Bearer token başlığı üretir."""

    def factory(user: User, role_name: str | None = None) -> dict[str, str]:
        token = create_access_token(
            {
                "sub": str(user.id),
                "user_id": user.id,
                "role": role_name or (user.role.name if user.role is not None else "member"),
            }
        )
        return {"Authorization": f"Bearer {token}"}

    return factory


@pytest.fixture
def default_seasons(db_session: Session) -> Callable[[int], list[Season]]:
    """Bir animeye bağlı sezon kayıtlarını test içinde hızlıca sorgular."""

    def factory(anime_id: int) -> list[Season]:
        return list(db_session.scalars(select(Season).where(Season.anime_id == anime_id)).all())

    return factory