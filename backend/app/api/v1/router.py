from fastapi import APIRouter

from app.api.v1.endpoints.admin.router import router as admin_router
from app.api.v1.endpoints.auth.router import router as auth_router
from app.api.v1.endpoints.anime.router import router as anime_router
from app.api.v1.endpoints.episodes.router import router as episodes_router
from app.api.v1.endpoints.favorites.router import router as favorites_router
from app.api.v1.endpoints.genres.router import router as genres_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.history.router import router as history_router
from app.api.v1.endpoints.lists.router import router as lists_router
from app.api.v1.endpoints.ratings.router import router as ratings_router
from app.api.v1.endpoints.reviews.router import router as reviews_router
from app.api.v1.endpoints.seasons.router import router as seasons_router
from app.api.v1.endpoints.subscriptions.router import router as subscriptions_router
from app.api.v1.endpoints.users.router import router as users_router


# v1 sürümüne ait tüm endpoint grupları bu yönlendirici altında toplanır.
api_router = APIRouter()
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(anime_router, prefix="/anime", tags=["anime"])
api_router.include_router(genres_router, prefix="/genres", tags=["genres"])
api_router.include_router(seasons_router, tags=["seasons"])
api_router.include_router(episodes_router, tags=["episodes"])
api_router.include_router(favorites_router, prefix="/favorites", tags=["favorites"])
api_router.include_router(reviews_router, prefix="/reviews", tags=["reviews"])
api_router.include_router(ratings_router, prefix="/ratings", tags=["ratings"])
api_router.include_router(history_router, prefix="/history", tags=["history"])
api_router.include_router(lists_router, tags=["lists"])
api_router.include_router(subscriptions_router, prefix="/subscriptions", tags=["subscriptions"])
api_router.include_router(users_router, tags=["users"])
api_router.include_router(health_router, prefix="/health", tags=["health"])
