from __future__ import annotations

from typing import Annotated
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from fastapi import APIRouter, Depends, HTTPException, Query, Request as FastAPIRequest, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user_optional, require_roles
from app.core.database import get_db
from app.models.user import User
from app.schemas.episode import EpisodeCreate, EpisodeResponse, LatestEpisodeResponse
from app.services.episode_service import EpisodeService
from app.services.subscription_service import SubscriptionService


# Bölüm uç noktaları bu router altında toplanır.
router = APIRouter()


# Episode service nesnesini dependency olarak üretir.
def get_episode_service(db: Annotated[Session, Depends(get_db)]) -> EpisodeService:
    return EpisodeService(db)


def get_subscription_service(db: Annotated[Session, Depends(get_db)]) -> SubscriptionService:
    return SubscriptionService(db)


def _iter_upstream(upstream):
    try:
        while True:
            chunk = upstream.read(8192)
            if not chunk:
                break
            yield chunk
    finally:
        upstream.close()


@router.get(
    "/episodes/latest",
    response_model=list[LatestEpisodeResponse],
    summary="Son eklenen bölümleri döndürür",
)
def list_latest_episodes(
    episode_service: Annotated[EpisodeService, Depends(get_episode_service)],
    limit: int = Query(default=10, ge=1, le=50),
) -> list[LatestEpisodeResponse]:
    """Ana sayfadaki duyurular için son eklenen bölüm kayıtlarını döndürür."""
    return episode_service.list_latest_episodes(limit)


@router.get(
    "/episodes/{episode_id}/stream",
    summary="Bölüm videosunu proxy ederek akıtır",
)
def stream_episode_video(
    episode_id: int,
    request: FastAPIRequest,
    episode_service: Annotated[EpisodeService, Depends(get_episode_service)],
    subscription_service: Annotated[SubscriptionService, Depends(get_subscription_service)],
    current_user: Annotated[User | None, Depends(get_current_user_optional)],
) -> StreamingResponse:
    """Harici video bağlantılarını tarayıcı uyumluluğu için backend üzerinden akıtır."""
    episode = episode_service.get_episode_entity_by_id(episode_id)
    if episode.is_premium:
        if current_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Premium içerik için giriş yapmalısınız.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not subscription_service.has_premium_access(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Premium içerik için aktif abonelik gereklidir.",
            )

    source_url = episode.video_url.strip()
    parsed = urlparse(source_url)
    if parsed.scheme not in {"http", "https"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Geçersiz video kaynağı.")

    outbound_headers = {
        "User-Agent": request.headers.get("user-agent", "Mozilla/5.0"),
        "Accept": "*/*",
        "Connection": "keep-alive",
    }
    incoming_range = request.headers.get("range")
    if incoming_range:
        outbound_headers["Range"] = incoming_range

    try:
        upstream = urlopen(Request(source_url, headers=outbound_headers), timeout=30)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Video kaynağına erişilemedi ({exc.code}).",
        ) from exc
    except URLError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Video kaynağına bağlantı kurulamadı.",
        ) from exc

    response_headers: dict[str, str] = {}
    for header_name in ["Content-Type", "Content-Length", "Content-Range", "Accept-Ranges", "Cache-Control"]:
        value = upstream.headers.get(header_name)
        if value:
            response_headers[header_name] = value

    status_code = getattr(upstream, "status", 200) or 200
    return StreamingResponse(
        _iter_upstream(upstream),
        status_code=status_code,
        headers=response_headers,
        media_type=upstream.headers.get("Content-Type", "video/mp4"),
    )


@router.get(
    "/seasons/{season_id}/episodes",
    response_model=list[EpisodeResponse],
    summary="Sezona bağlı bölüm listesini döndürür",
)
def list_episodes_by_season(
    season_id: int,
    episode_service: Annotated[EpisodeService, Depends(get_episode_service)],
) -> list[EpisodeResponse]:
    """Belirli bir sezona bağlı bölüm kayıtlarını listeler."""
    return episode_service.list_episodes_by_season(season_id)


@router.get(
    "/episodes/{episode_id}",
    response_model=EpisodeResponse,
    summary="Bölüm detayını döndürür",
)
def get_episode_detail(
    episode_id: int,
    episode_service: Annotated[EpisodeService, Depends(get_episode_service)],
) -> EpisodeResponse:
    """Kimliğe göre tek bölüm detayını döndürür."""
    return episode_service.get_episode_by_id(episode_id)


@router.post(
    "/episodes",
    response_model=EpisodeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni bölüm kaydı oluşturur",
)
def create_episode(
    payload: EpisodeCreate,
    episode_service: Annotated[EpisodeService, Depends(get_episode_service)],
    _: Annotated[User, Depends(require_roles("admin", "content_manager"))],
) -> EpisodeResponse:
    """Yeni bölüm kaydını yalnızca yetkili roller için oluşturur."""
    return episode_service.create_episode(payload)
