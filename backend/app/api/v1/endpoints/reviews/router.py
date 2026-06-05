from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewResponse, ReviewUpdate
from app.services.review_service import ReviewService


# Yorum uç noktaları bu router altında toplanır.
router = APIRouter()


# Review service nesnesini dependency olarak üretir.
def get_review_service(db: Annotated[Session, Depends(get_db)]) -> ReviewService:
    return ReviewService(db)


@router.post("/{anime_id}", response_model=ReviewResponse, summary="Anime için yorum oluşturur")
def create_review(
    anime_id: int,
    payload: ReviewCreate,
    review_service: Annotated[ReviewService, Depends(get_review_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ReviewResponse:
    """Giriş yapan kullanıcının animeye yorum yapmasını sağlar."""
    return review_service.create_review(anime_id, payload, current_user)


@router.get("/anime/{anime_id}", response_model=list[ReviewResponse], summary="Anime yorumlarını döndürür")
def list_reviews_by_anime(
    anime_id: int,
    review_service: Annotated[ReviewService, Depends(get_review_service)],
) -> list[ReviewResponse]:
    """Belirli bir animeye ait yalnızca onaylı yorum listesini döndürür."""
    return review_service.list_reviews_by_anime(anime_id)


@router.put("/{review_id}", response_model=ReviewResponse, summary="Kullanıcının yorumunu günceller")
def update_review(
    review_id: int,
    payload: ReviewUpdate,
    review_service: Annotated[ReviewService, Depends(get_review_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ReviewResponse:
    """Giriş yapan kullanıcıya ait yorum kaydını günceller."""
    return review_service.update_review(review_id, payload, current_user)


@router.delete("/{review_id}", summary="Kullanıcının yorumunu siler")
def delete_review(
    review_id: int,
    review_service: Annotated[ReviewService, Depends(get_review_service)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict[str, str]:
    """Giriş yapan kullanıcıya ait yorum kaydını siler."""
    review_service.delete_review(review_id, current_user)
    return {"message": "Yorum başarıyla silindi."}
