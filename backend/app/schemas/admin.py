from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class AdminUserRoleUpdate(BaseModel):
    """Kullanıcı rol güncelleme isteğinde beklenen alanı tanımlar."""

    role_name: str = Field(min_length=1, max_length=50)


class AdminUserStatusUpdate(BaseModel):
    """Kullanıcı durum güncelleme isteğinde beklenen alanı tanımlar."""

    account_status: str = Field(min_length=1, max_length=30)


class AdminUserResponse(BaseModel):
    """Admin kullanıcı listeleme yanıtındaki kullanıcı temsilidir."""

    id: int
    name: str
    surname: str
    email: str
    role: str
    account_status: str
    created_at: datetime


class AdminCommentStatusUpdate(BaseModel):
    """Yorum durum güncelleme isteğinde beklenen alanı tanımlar."""

    review_status: str = Field(min_length=1, max_length=30)


class AdminCommentResponse(BaseModel):
    """Admin yorum listeleme yanıtındaki yorum temsilidir."""

    id: int
    user_id: int
    anime_id: int
    comment: str
    review_status: str
    created_at: datetime
    updated_at: datetime


class TopFavoritedAnimeResponse(BaseModel):
    """En çok favorilenen anime özet kaydını temsil eder."""

    anime_id: int
    title: str
    slug: str
    favorite_count: int


class TopRatedAnimeResponse(BaseModel):
    """En yüksek puanlı anime özet kaydını temsil eder."""

    anime_id: int
    title: str
    slug: str
    average_rating: float
    rating_count: int


class TopReviewedAnimeResponse(BaseModel):
    """En çok yorum alan anime özet kaydını temsil eder."""

    anime_id: int
    title: str
    slug: str
    review_count: int


class DailyMetricPoint(BaseModel):
    """Zaman serisi metrik noktasını temsil eder."""

    date: date
    value: int


class AdminDashboardResponse(BaseModel):
    """Admin dashboard istatistik yanıtını temsil eder."""

    total_users: int
    total_animes: int
    total_episodes: int
    total_comments: int
    premium_users: int
    active_users_last_7_days: int
    watch_minutes_last_7_days: int
    top_favorited_animes: list[TopFavoritedAnimeResponse]
    top_rated_animes: list[TopRatedAnimeResponse]
    top_reviewed_animes: list[TopReviewedAnimeResponse]
    daily_new_users: list[DailyMetricPoint]
    daily_watch_minutes: list[DailyMetricPoint]


class AdminSubscriptionResponse(BaseModel):
    """Admin abonelik listeleme yanıtındaki abonelik temsilidir."""

    id: int
    user_id: int
    user_email: str
    plan_name: str
    start_date: date
    end_date: date
    created_at: datetime
