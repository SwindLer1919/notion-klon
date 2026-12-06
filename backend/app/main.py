from fastapi import FastAPI

from app.api.routes import health
from app.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name)

# Tüm uç noktalar /api önekiyle sunulur; frontend'deki Vite proxy'si bu öneki kullanır.
app.include_router(health.router, prefix="/api")
