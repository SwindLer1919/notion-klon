from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import auth, health
from app.config import get_settings
from app.database import init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # Uygulama açılırken eksik tabloları oluştur.
    init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# Tüm uç noktalar /api önekiyle sunulur; frontend'deki Vite proxy'si bu öneki kullanır.
app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
