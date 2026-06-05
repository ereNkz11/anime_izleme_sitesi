from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Tüm SQLAlchemy modellerinin türeyeceği temel sınıf."""


# Veritabanı motoru, ileride Alembic ve ORM modelleri ile ortak kullanılacaktır.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
)

# Her istek için bağımsız oturum üretmek amacıyla session factory tanımlanır.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """API isteklerinde kullanılacak veritabanı oturumunu sağlar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
