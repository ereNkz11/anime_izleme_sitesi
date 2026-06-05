from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AvatarUpdateRequest, LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse


class AuthService:
    """Kayıt, giriş ve kimlik doğrulama iş kurallarını yönetir."""

    def __init__(self, db: Session) -> None:
        self.user_repository = UserRepository(db)

    # Yeni kullanıcı kaydı oluşturur ve varsayılan olarak member rolü atar.
    def register_user(self, payload: RegisterRequest) -> User:
        existing_user = self.user_repository.get_by_email(payload.email)
        if existing_user is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu e-posta adresi zaten kullanılıyor.",
            )

        member_role = self.user_repository.get_or_create_role("member")
        return self.user_repository.create_user(
            name=payload.name,
            surname=payload.surname,
            email=payload.email,
            password_hash=get_password_hash(payload.password),
            role_id=member_role.id,
        )

    # Kullanıcı bilgilerini doğrular ve başarılıysa JWT access token üretir.
    def login_user(self, payload: LoginRequest) -> TokenResponse:
        user = self.user_repository.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="E-posta veya şifre hatalı.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if user.account_status != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Hesabınız aktif olmadığı için giriş yapamazsınız.",
            )

        role_name = user.role.name if user.role is not None else "member"
        access_token = create_access_token(
            {
                "sub": str(user.id),
                "user_id": user.id,
                "role": role_name,
            }
        )
        return TokenResponse(
            access_token=access_token,
            user=UserResponse.model_validate(user),
        )

    # Giriş yapan kullanıcının avatar bilgisini günceller.
    def update_avatar(self, payload: AvatarUpdateRequest, current_user: User) -> UserResponse:
        current_user.avatar_url = payload.avatar_url.strip() if payload.avatar_url else None
        updated_user = self.user_repository.update_user(current_user)
        return UserResponse.model_validate(updated_user)
