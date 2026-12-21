from fastapi import FastAPI
from app.core.config import settings
from app.routers import api_keys

from app.routers.health import router as health_router
from app.routers.tasks import router as tasks_router


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)

app.include_router(health_router)
app.include_router(tasks_router)
app.include_router(api_keys.router)