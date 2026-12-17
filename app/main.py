from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.database import Base, engine
from app.routers import depots, incidents

# Import models so SQLAlchemy's Base knows about them before create_all runs.
from app import models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
    # (nothing to clean up on shutdown yet)


app = FastAPI(
    title=f"{settings.app_name} - Decision Intelligence API",
    lifespan=lifespan,
)

app.include_router(depots.router)
app.include_router(incidents.router)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}