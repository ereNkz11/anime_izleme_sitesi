from __future__ import annotations

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.user import UserResponse


class RegisterRequest(BaseModel):
    """Yeni kullanıcı kayıt isteğinde beklenen alanları tanımlar."""

    name: str = Field(min_length=2, max_length=100)
    surname: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    """Kullanıcı giriş isteğinde gönderilen kimlik bilgilerini tanımlar."""

    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError("Geçerli bir e-posta adresi giriniz.")
        return normalized


class TokenPayload(BaseModel):
    """JWT içinden çözülen temel kullanıcı bilgisini temsil eder."""

    model_config = ConfigDict(extra="ignore")

    sub: str
    user_id: int
    role: str


class TokenResponse(BaseModel):
    """Başarılı giriş sonrası dönen erişim belirtecini temsil eder."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class AvatarUpdateRequest(BaseModel):
    """Kullanıcının avatar bilgisini güncellemek için gönderdiği payload."""

    avatar_url: str | None = Field(default=None, max_length=2_000_000)
