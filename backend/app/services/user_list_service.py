from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user_list import UserList
from app.models.user_list_item import UserListItem
from app.repositories.anime_repository import AnimeRepository
from app.repositories.user_list_repository import UserListRepository
from app.schemas.user_list import UserListCreate, UserListItemCreate, UserListResponse, UserListUpdate


class UserListService:
    """Kullanıcı özel listeleri için iş kurallarını yönetir."""

    def __init__(self, db: Session) -> None:
        self.user_list_repository = UserListRepository(db)
        self.anime_repository = AnimeRepository(db)

    def list_my_lists(self, current_user: User) -> list[UserListResponse]:
        lists = self.user_list_repository.list_by_user(current_user.id)
        return [UserListResponse.model_validate(item) for item in lists]

    def create_list(self, payload: UserListCreate, current_user: User) -> UserListResponse:
        normalized_name = payload.name.strip()
        if not normalized_name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Liste adı boş olamaz.")

        existing = self.user_list_repository.get_by_user_and_name(current_user.id, normalized_name)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Aynı isimde bir listeniz zaten mevcut.",
            )

        user_list = UserList(
            user_id=current_user.id,
            name=normalized_name,
            description=payload.description,
        )
        created = self.user_list_repository.create_list(user_list)
        return UserListResponse.model_validate(created)

    def update_list(self, list_id: int, payload: UserListUpdate, current_user: User) -> UserListResponse:
        user_list = self.user_list_repository.get_by_id_for_user(list_id, current_user.id)
        if user_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Liste bulunamadı.")

        if payload.name is not None:
            normalized_name = payload.name.strip()
            if not normalized_name:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Liste adı boş olamaz.")

            duplicate = self.user_list_repository.get_by_user_and_name(current_user.id, normalized_name)
            if duplicate is not None and duplicate.id != user_list.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Aynı isimde bir listeniz zaten mevcut.",
                )
            user_list.name = normalized_name

        if payload.description is not None:
            user_list.description = payload.description

        updated = self.user_list_repository.update_list(user_list)
        return UserListResponse.model_validate(updated)

    def delete_list(self, list_id: int, current_user: User) -> None:
        user_list = self.user_list_repository.get_by_id_for_user(list_id, current_user.id)
        if user_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Liste bulunamadı.")
        self.user_list_repository.delete_list(user_list)

    def add_item(self, list_id: int, payload: UserListItemCreate, current_user: User) -> UserListResponse:
        user_list = self.user_list_repository.get_by_id_for_user(list_id, current_user.id)
        if user_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Liste bulunamadı.")

        anime = self.anime_repository.get_by_id(payload.anime_id)
        if anime is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anime bulunamadı.")

        existing = self.user_list_repository.get_item(list_id, payload.anime_id)
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Anime bu listede zaten mevcut.")

        item = UserListItem(list_id=list_id, anime_id=payload.anime_id)
        self.user_list_repository.create_item(item)

        refreshed = self.user_list_repository.get_by_id_for_user(list_id, current_user.id)
        if refreshed is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Liste yenilenemedi.")

        return UserListResponse.model_validate(refreshed)

    def remove_item(self, list_id: int, item_id: int, current_user: User) -> UserListResponse:
        user_list = self.user_list_repository.get_by_id_for_user(list_id, current_user.id)
        if user_list is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Liste bulunamadı.")

        item = self.user_list_repository.get_item_by_id(item_id, list_id)
        if item is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Liste öğesi bulunamadı.")

        self.user_list_repository.delete_item(item)
        refreshed = self.user_list_repository.get_by_id_for_user(list_id, current_user.id)
        if refreshed is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Liste yenilenemedi.")

        return UserListResponse.model_validate(refreshed)
