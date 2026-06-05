# Model paketi dışarı açılırken tüm tablo sınıfları tek yerden toplanır.
from app.models.anime import Anime
from app.models.anime_genre import anime_genres
from app.models.episode import Episode
from app.models.favorite import Favorite
from app.models.genre import Genre
from app.models.rating import Rating
from app.models.review import Review
from app.models.role import Role
from app.models.season import Season
from app.models.subscription import Subscription
from app.models.user import User
from app.models.user_list import UserList
from app.models.user_list_item import UserListItem
from app.models.watch_history import WatchHistory

__all__ = [
    "Anime",
    "anime_genres",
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
]
