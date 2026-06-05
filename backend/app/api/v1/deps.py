from __future__ import annotations

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import JWTError, decode_token
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenPayload
from app.services.auth_service import AuthService


# Bearer token akışı için ortak güvenlik şeması burada tanımlanır.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")
oauth2_optional_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_PREFIX}/auth/login",
    auto_error=False,
)


# Servis katmanını dependency olarak üretir.
def get_auth_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    return AuthService(db)


# JWT token içinden kullanıcıyı çözerek aktif hesap kontrolü ile geri döndürür.
def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    token: Annotated[str, Depends(oauth2_scheme)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Oturum doğrulanamadı.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = TokenPayload.model_validate(decode_token(token))
    except (JWTError, ValueError):
        raise credentials_exception from None

    user = UserRepository(db).get_by_id(payload.user_id)
    if user is None:
        raise credentials_exception

    if user.account_status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hesabınız aktif olmadığı için bu işlemi yapamazsınız.",
        )

    return user


# Token varsa kullanıcıyı çözer, yoksa anonim erişim için None döndürür.
def get_current_user_optional(
    db: Annotated[Session, Depends(get_db)],
    token: Annotated[str | None, Depends(oauth2_optional_scheme)],
) -> User | None:
    if token is None:
        return None

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Oturum doğrulanamadı.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = TokenPayload.model_validate(decode_token(token))
    except (JWTError, ValueError):
        raise credentials_exception from None

    user = UserRepository(db).get_by_id(payload.user_id)
    if user is None:
        raise credentials_exception

    if user.account_status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hesabınız aktif olmadığı için bu işlemi yapamazsınız.",
        )

    return user


# Kullanıcının izin verilen rollerden birine sahip olup olmadığını kontrol eder.
def ensure_user_has_role(current_user: User, *allowed_roles: str) -> User:
    allowed_role_set = {role.strip().lower() for role in allowed_roles}
    user_role = current_user.role.name.lower() if current_user.role is not None else ""
    if user_role not in allowed_role_set:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu işlem için yetkiniz bulunmuyor.",
        )
    return current_user


# Belirli roller için yeniden kullanılabilir erişim kontrol dependency'si üretir.
def require_roles(*allowed_roles: str) -> Callable[..., User]:
    def dependency(current_user: Annotated[User, Depends(get_current_user)]) -> User:
        return ensure_user_has_role(current_user, *allowed_roles)

    return dependency


# Sadece admin rolüne sahip kullanıcıların erişebileceği dependency tanımıdır.
def get_current_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return ensure_user_has_role(current_user, "admin")
