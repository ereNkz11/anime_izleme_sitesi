from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.user_list import UserList
from app.models.user_list_item import UserListItem


class UserListRepository:
    """Özel liste modülüne ait veri erişim işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(self, user_id: int) -> list[UserList]:
        statement = (
            select(UserList)
            .where(UserList.user_id == user_id)
            .options(selectinload(UserList.items).selectinload(UserListItem.anime))
            .order_by(UserList.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    def get_by_id_for_user(self, list_id: int, user_id: int) -> UserList | None:
        statement = (
            select(UserList)
            .where(UserList.id == list_id, UserList.user_id == user_id)
            .options(selectinload(UserList.items).selectinload(UserListItem.anime))
        )
        return self.db.scalar(statement)

    def get_by_user_and_name(self, user_id: int, name: str) -> UserList | None:
        statement = select(UserList).where(UserList.user_id == user_id, UserList.name == name)
        return self.db.scalar(statement)

    def create_list(self, user_list: UserList) -> UserList:
        self.db.add(user_list)
        self.db.commit()
        self.db.refresh(user_list)
        return self.get_by_id_for_user(user_list.id, user_list.user_id) or user_list

    def update_list(self, user_list: UserList) -> UserList:
        self.db.add(user_list)
        self.db.commit()
        self.db.refresh(user_list)
        return self.get_by_id_for_user(user_list.id, user_list.user_id) or user_list

    def delete_list(self, user_list: UserList) -> None:
        self.db.delete(user_list)
        self.db.commit()

    def get_item(self, list_id: int, anime_id: int) -> UserListItem | None:
        statement = select(UserListItem).where(UserListItem.list_id == list_id, UserListItem.anime_id == anime_id)
        return self.db.scalar(statement)

    def get_item_by_id(self, item_id: int, list_id: int) -> UserListItem | None:
        statement = select(UserListItem).where(UserListItem.id == item_id, UserListItem.list_id == list_id)
        return self.db.scalar(statement)

    def create_item(self, item: UserListItem) -> UserListItem:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete_item(self, item: UserListItem) -> None:
        self.db.delete(item)
        self.db.commit()
