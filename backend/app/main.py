from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings


# FastAPI uygulamasını temel ayarlarla başlatır.
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.APP_VERSION,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
)

# İstemci uygulamalarının güvenli şekilde erişebilmesi için CORS ayarları eklenir.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sürüm bazlı API yönlendirmeleri ana uygulamaya eklenir.
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    """Uygulamanın çalıştığını gösteren basit kök uç noktası."""
    return {"message": f"{settings.PROJECT_NAME} backend servisi çalışıyor."}
