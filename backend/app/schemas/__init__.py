# Şema paketinin dışarı açılan temel sınıfları burada toplanır.
from app.schemas.anime import AnimeCreate, AnimeListResponse, AnimeResponse, AnimeUpdate
from app.schemas.admin import (
    AdminCommentResponse,
    AdminCommentStatusUpdate,
    AdminDashboardResponse,
    AdminUserResponse,
    AdminUserRoleUpdate,
    AdminUserStatusUpdate,
    TopFavoritedAnimeResponse,
    TopRatedAnimeResponse,
)
from app.schemas.auth import LoginRequest, RegisterRequest, TokenPayload, TokenResponse
from app.schemas.episode import EpisodeCreate, EpisodeResponse
from app.schemas.favorite import FavoriteResponse
from app.schemas.genre import GenreCreate, GenreResponse
from app.schemas.rating import RatingCreate, RatingResponse, RatingSummaryResponse
from app.schemas.review import ReviewCreate, ReviewResponse, ReviewUpdate
from app.schemas.season import SeasonCreate, SeasonResponse
from app.schemas.subscription import SubscriptionMeResponse, SubscriptionResponse
from app.schemas.user import RoleResponse, UserResponse
from app.schemas.user_list import (
    UserListAnimeSummary,
    UserListCreate,
    UserListItemCreate,
    UserListItemResponse,
    UserListResponse,
    UserListUpdate,
)
from app.schemas.watch_history import WatchHistoryResponse, WatchHistoryUpsert

__all__ = [
    "AnimeCreate",
    "AnimeListResponse",
    "AnimeResponse",
    "AnimeUpdate",
    "AdminCommentResponse",
    "AdminCommentStatusUpdate",
    "AdminDashboardResponse",
    "AdminUserResponse",
    "AdminUserRoleUpdate",
    "AdminUserStatusUpdate",
    "EpisodeCreate",
    "EpisodeResponse",
    "FavoriteResponse",
    "GenreCreate",
    "GenreResponse",
    "LoginRequest",
    "RatingCreate",
    "RatingResponse",
    "RatingSummaryResponse",
    "RegisterRequest",
    "RoleResponse",
    "ReviewCreate",
    "ReviewResponse",
    "ReviewUpdate",
    "SeasonCreate",
    "SeasonResponse",
    "SubscriptionMeResponse",
    "SubscriptionResponse",
    "TokenPayload",
    "TokenResponse",
    "TopFavoritedAnimeResponse",
    "TopRatedAnimeResponse",
    "UserResponse",
    "UserListAnimeSummary",
    "UserListCreate",
    "UserListItemCreate",
    "UserListItemResponse",
    "UserListResponse",
    "UserListUpdate",
    "WatchHistoryResponse",
    "WatchHistoryUpsert",
]
