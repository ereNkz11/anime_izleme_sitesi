from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.role import Role
from app.models.user import User


class UserRepository:
    """Kullanıcı ve rol tablolarına erişim işlemlerini merkezi olarak yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # E-posta adresine göre kullanıcı kaydını ilişkili rol bilgisiyle birlikte bulur.
    def get_by_email(self, email: str) -> User | None:
        statement = (
            select(User)
            .options(selectinload(User.role))
            .where(func.lower(User.email) == email.strip().lower())
        )
        return self.db.scalar(statement)

    # Kimliğe göre kullanıcı kaydını ilişkili rol bilgisiyle birlikte döndürür.
    def get_by_id(self, user_id: int) -> User | None:
        statement = select(User).options(selectinload(User.role)).where(User.id == user_id)
        return self.db.scalar(statement)

    # İsim üzerinden rol kaydını bulur.
    def get_role_by_name(self, role_name: str) -> Role | None:
        statement = select(Role).where(func.lower(Role.name) == role_name.strip().lower())
        return self.db.scalar(statement)

    # Rol yoksa oluşturur, varsa mevcut kaydı döndürür.
    def get_or_create_role(self, role_name: str) -> Role:
        role = self.get_role_by_name(role_name)
        if role is not None:
            return role

        role = Role(name=role_name)
        self.db.add(role)
        self.db.commit()
        self.db.refresh(role)
        return role

    # Yeni kullanıcı kaydını oluşturup ilişkileriyle birlikte geri döndürür.
    def create_user(
        self,
        *,
        name: str,
        surname: str,
        email: str,
        password_hash: str,
        role_id: int,
        account_status: str = "active",
    ) -> User:
        user = User(
            name=name.strip(),
            surname=surname.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
            role_id=role_id,
            account_status=account_status,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id) or user

    # Kullanıcı kaydını günceller ve ilişkileriyle birlikte döndürür.
    def update_user(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id) or user
