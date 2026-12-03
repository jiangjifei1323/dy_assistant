from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings


class Base(DeclarativeBase):
    pass


def _resolve_database_url(url: str) -> str:
    # sqlite 相对路径落到 api 目录，避免 cwd 变化找不到库
    if url.startswith("sqlite+aiosqlite:///./"):
        db_path = Path(__file__).resolve().parents[1] / url.replace("sqlite+aiosqlite:///./", "")
        return f"sqlite+aiosqlite:///{db_path.as_posix()}"

    # 项目使用异步引擎：把常见同步 Postgres URL 转成 asyncpg
    # 例如 postgresql+psycopg://... / postgresql://... → postgresql+asyncpg://...
    for prefix in (
        "postgresql+psycopg://",
        "postgresql+psycopg2://",
        "postgres://",
        "postgresql://",
    ):
        if url.startswith(prefix):
            return "postgresql+asyncpg://" + url[len(prefix) :]
    return url


settings = get_settings()
engine = create_async_engine(_resolve_database_url(settings.database_url), echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


async def init_db() -> None:
    from app import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
