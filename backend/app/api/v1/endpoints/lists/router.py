from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.user_list import UserListCreate, UserListItemCreate, UserListResponse, UserListUpdate
from app.services.user_list_service import UserListService


router = APIRouter(prefix="/lists")


def get_user_list_service(db: Annotated[Session, Depends(get_db)]) -> UserListService:
    return UserListService(db)


@router.get("/me", response_model=list[UserListResponse], summary="Kullanıcının özel listelerini döndürür")
def list_my_lists(
    list_service: Annotated[UserListService, Depends(get_user_list_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[UserListResponse]:
    return list_service.list_my_lists(current_user)


@router.post("", response_model=UserListResponse, status_code=status.HTTP_201_CREATED, summary="Özel liste oluşturur")
def create_list(
    payload: UserListCreate,
    list_service: Annotated[UserListService, Depends(get_user_list_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserListResponse:
    return list_service.create_list(payload, current_user)


@router.put("/{list_id}", response_model=UserListResponse, summary="Özel listeyi günceller")
def update_list(
    list_id: int,
    payload: UserListUpdate,
    list_service: Annotated[UserListService, Depends(get_user_list_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserListResponse:
    return list_service.update_list(list_id, payload, current_user)


@router.delete("/{list_id}", summary="Özel listeyi siler")
def delete_list(
    list_id: int,
    list_service: Annotated[UserListService, Depends(get_user_list_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict[str, str]:
    list_service.delete_list(list_id, current_user)
    return {"message": "Liste silindi."}


@router.post("/{list_id}/items", response_model=UserListResponse, summary="Özel listeye anime ekler")
def add_item(
    list_id: int,
    payload: UserListItemCreate,
    list_service: Annotated[UserListService, Depends(get_user_list_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserListResponse:
    return list_service.add_item(list_id, payload, current_user)


@router.delete("/{list_id}/items/{item_id}", response_model=UserListResponse, summary="Özel listeden anime kaldırır")
def remove_item(
    list_id: int,
    item_id: int,
    list_service: Annotated[UserListService, Depends(get_user_list_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserListResponse:
    return list_service.remove_item(list_id, item_id, current_user)
