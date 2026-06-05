from functools import lru_cache

from pydantic import AnyHttpUrl, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Uygulamanın tüm ortam değişkenlerini merkezi olarak yönetir."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    PROJECT_NAME: str = "Anime İzleme Platformu API"
    APP_VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000

    POSTGRES_SERVER: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "anime_user"
    POSTGRES_PASSWORD: str = "anime_password"
    POSTGRES_DB: str = "anime_platform"

    JWT_SECRET_KEY: str = "change-this-secret-key-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Geliştirme aşamasında frontend adresleri buradan yönetilir.
    BACKEND_CORS_ORIGINS: list[AnyHttpUrl | str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def DATABASE_URL(self) -> str:
        """PostgreSQL bağlantı adresini merkezi bir ortam değeri gibi üretir."""
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        """Mevcut kod uyumluluğu için veritabanı adresini aynı içerikle döndürür."""
        return self.DATABASE_URL


@lru_cache
def get_settings() -> Settings:
    """Ayar nesnesini önbelleğe alarak tekrar tekrar oluşturulmasını önler."""
    return Settings()


settings = get_settings()
