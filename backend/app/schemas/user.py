from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RoleResponse(BaseModel):
    """API yanıtlarında rol bilgisini güvenli şekilde taşır."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserResponse(BaseModel):
    """Kullanıcı bilgisinin istemciye dönen güvenli temsilidir."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    surname: str
    email: str
    avatar_url: str | None
    account_status: str
    role: RoleResponse
    created_at: datetime
    updated_at: datetime
