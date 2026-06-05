# SQLAlchemy metadata taramasında tüm modellerin görünmesi için merkezi import alanıdır.
from app.core.database import Base
from app.models import (
    Anime,
    Episode,
    Favorite,
    Genre,
    Rating,
    Review,
    Role,
    Season,
    Subscription,
    User,
    UserList,
    UserListItem,
    WatchHistory,
    anime_genres,
)

# Alembic ve metadata taraması sırasında tüm modellerin yüklenmesi sağlanır.
__all__ = [
    "Base",
    "Anime",
    "Episode",
    "Favorite",
    "Genre",
    "Rating",
    "Review",
    "Role",
    "Season",
    "Subscription",
    "User",
    "UserList",
    "UserListItem",
    "WatchHistory",
    "anime_genres",
]
