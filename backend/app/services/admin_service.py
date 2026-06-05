from __future__ import annotations

from datetime import date
from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.admin_repository import AdminRepository
from app.schemas.admin import (
    AdminCommentResponse,
    AdminCommentStatusUpdate,
    AdminDashboardResponse,
    AdminSubscriptionResponse,
    AdminUserResponse,
    AdminUserRoleUpdate,
    AdminUserStatusUpdate,
    TopFavoritedAnimeResponse,
    TopReviewedAnimeResponse,
    TopRatedAnimeResponse,
    DailyMetricPoint,
)


class AdminService:
    """Admin modülüne ait iş kuralları, doğrulamalar ve dashboard hesaplarını yönetir."""

    VALID_ROLES = {"member", "content_manager", "admin"}
    VALID_ACCOUNT_STATUS = {"active", "inactive", "banned"}
    VALID_COMMENT_STATUS = {"pending", "approved", "rejected"}

    def __init__(self, db: Session) -> None:
        self.admin_repository = AdminRepository(db)

    # Tüm kullanıcıları admin görünümünde listeler.
    def list_users(self) -> list[AdminUserResponse]:
        users = self.admin_repository.list_users()
        return [
            AdminUserResponse(
                id=user.id,
                name=user.name,
                surname=user.surname,
                email=user.email,
                role=user.role.name,
                account_status=user.account_status,
                created_at=user.created_at,
            )
            for user in users
        ]

    # Kullanıcının rolünü günceller.
    def update_user_role(
        self,
        user_id: int,
        payload: AdminUserRoleUpdate,
        current_admin: User,
    ) -> AdminUserResponse:
        requested_role = payload.role_name.strip().lower()
        if requested_role not in self.VALID_ROLES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Rol yalnızca member, content_manager veya admin olabilir.",
            )

        user = self.admin_repository.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kullanıcı bulunamadı.")

        if user.id == current_admin.id and requested_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Admin kendi rolünü düşüremez.",
            )

        role = self.admin_repository.get_role_by_name(requested_role)
        if role is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rol kaydı bulunamadı.")

        user.role_id = role.id
        updated_user = self.admin_repository.update_user(user)
        return AdminUserResponse(
            id=updated_user.id,
            name=updated_user.name,
            surname=updated_user.surname,
            email=updated_user.email,
            role=updated_user.role.name,
            account_status=updated_user.account_status,
            created_at=updated_user.created_at,
        )

    # Kullanıcının hesap durumunu günceller.
    def update_user_status(self, user_id: int, payload: AdminUserStatusUpdate) -> AdminUserResponse:
        requested_status = payload.account_status.strip().lower()
        if requested_status not in self.VALID_ACCOUNT_STATUS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Kullanıcı durumu yalnızca active, inactive veya banned olabilir.",
            )

        user = self.admin_repository.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kullanıcı bulunamadı.")

        user.account_status = requested_status
        updated_user = self.admin_repository.update_user(user)
        return AdminUserResponse(
            id=updated_user.id,
            name=updated_user.name,
            surname=updated_user.surname,
            email=updated_user.email,
            role=updated_user.role.name,
            account_status=updated_user.account_status,
            created_at=updated_user.created_at,
        )

    # Kullanıcı kaydını siler.
    def delete_user(self, user_id: int, current_admin: User) -> None:
        user = self.admin_repository.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kullanıcı bulunamadı.")

        if user.id == current_admin.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Admin kendi hesabını silemez.",
            )

        self.admin_repository.delete_user(user)

    # Tüm yorumları admin görünümünde listeler.
    def list_comments(self) -> list[AdminCommentResponse]:
        comments = self.admin_repository.list_comments()
        return [
            AdminCommentResponse(
                id=comment.id,
                user_id=comment.user_id,
                anime_id=comment.anime_id,
                comment=comment.comment,
                review_status=comment.review_status,
                created_at=comment.created_at,
                updated_at=comment.updated_at,
            )
            for comment in comments
        ]

    # Yorum durumunu günceller.
    def update_comment_status(self, comment_id: int, payload: AdminCommentStatusUpdate) -> AdminCommentResponse:
        requested_status = payload.review_status.strip().lower()
        if requested_status not in self.VALID_COMMENT_STATUS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Yorum durumu yalnızca pending, approved veya rejected olabilir.",
            )

        comment = self.admin_repository.get_comment_by_id(comment_id)
        if comment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Yorum bulunamadı.")

        comment.review_status = requested_status
        updated_comment = self.admin_repository.update_comment(comment)
        return AdminCommentResponse(
            id=updated_comment.id,
            user_id=updated_comment.user_id,
            anime_id=updated_comment.anime_id,
            comment=updated_comment.comment,
            review_status=updated_comment.review_status,
            created_at=updated_comment.created_at,
            updated_at=updated_comment.updated_at,
        )

    # Dashboard istatistiklerini topluca döndürür.
    def get_dashboard(self) -> AdminDashboardResponse:
        today = date.today()
        since_7_days = today - timedelta(days=6)
        top_favorited_raw = self.admin_repository.get_top_favorited_animes()
        top_rated_raw = self.admin_repository.get_top_rated_animes()
        top_reviewed_raw = self.admin_repository.get_top_reviewed_animes()

        daily_users_map = {metric_date: value for metric_date, value in self.admin_repository.get_daily_new_users(since_7_days)}
        daily_watch_map = {
            metric_date: value for metric_date, value in self.admin_repository.get_daily_watch_minutes(since_7_days)
        }
        date_series = [since_7_days + timedelta(days=offset) for offset in range(7)]

        return AdminDashboardResponse(
            total_users=self.admin_repository.count_users(),
            total_animes=self.admin_repository.count_animes(),
            total_episodes=self.admin_repository.count_episodes(),
            total_comments=self.admin_repository.count_comments(),
            premium_users=self.admin_repository.count_premium_users(today),
            active_users_last_7_days=self.admin_repository.count_active_watch_users_since(since_7_days),
            watch_minutes_last_7_days=self.admin_repository.sum_watch_minutes_since(since_7_days),
            top_favorited_animes=[
                TopFavoritedAnimeResponse(
                    anime_id=anime_id,
                    title=title,
                    slug=slug,
                    favorite_count=favorite_count,
                )
                for anime_id, title, slug, favorite_count in top_favorited_raw
            ],
            top_rated_animes=[
                TopRatedAnimeResponse(
                    anime_id=anime_id,
                    title=title,
                    slug=slug,
                    average_rating=round(average_rating, 2),
                    rating_count=rating_count,
                )
                for anime_id, title, slug, average_rating, rating_count in top_rated_raw
            ],
            top_reviewed_animes=[
                TopReviewedAnimeResponse(
                    anime_id=anime_id,
                    title=title,
                    slug=slug,
                    review_count=review_count,
                )
                for anime_id, title, slug, review_count in top_reviewed_raw
            ],
            daily_new_users=[
                DailyMetricPoint(date=series_date, value=daily_users_map.get(series_date, 0))
                for series_date in date_series
            ],
            daily_watch_minutes=[
                DailyMetricPoint(date=series_date, value=daily_watch_map.get(series_date, 0))
                for series_date in date_series
            ],
        )

    # Tüm abonelikleri admin görünümünde listeler.
    def list_subscriptions(self) -> list[AdminSubscriptionResponse]:
        subscriptions = self.admin_repository.list_subscriptions()
        return [
            AdminSubscriptionResponse(
                id=subscription.id,
                user_id=subscription.user_id,
                user_email=subscription.user.email,
                plan_name=subscription.plan_name,
                start_date=subscription.start_date,
                end_date=subscription.end_date,
                created_at=subscription.created_at,
            )
            for subscription in subscriptions
        ]
