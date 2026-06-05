from fastapi import APIRouter

from app.core.config import settings


router = APIRouter()


@router.get("", summary="Servis sağlık durumunu döndürür")
def health_check() -> dict[str, str]:
    """Backend servisinin ayakta olup olmadığını kontrol eder."""
    return {
        "status": "ok",
        "service": settings.PROJECT_NAME,
        "version": settings.APP_VERSION,
    }
