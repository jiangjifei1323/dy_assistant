from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db
from app.routers import accounts, content, projects, publish, renders
from app.schemas.common import HealthOut
from app.services.storage import storage_root


@asynccontextmanager
async def lifespan(_: FastAPI):
    storage_root()
    await init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    prefix = settings.api_prefix
    app.include_router(accounts.router, prefix=prefix)
    app.include_router(projects.router, prefix=prefix)
    app.include_router(content.router, prefix=prefix)
    app.include_router(renders.router, prefix=prefix)
    app.include_router(publish.router, prefix=prefix)

    media_dir = storage_root()
    app.mount("/storage", StaticFiles(directory=str(media_dir)), name="storage")

    @app.get("/health", response_model=HealthOut)
    async def health():
        return HealthOut(status="ok", app=settings.app_name)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
