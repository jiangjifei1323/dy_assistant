from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "dy_assistant"
    api_prefix: str = "/api"
    database_url: str = "postgresql+psycopg://postgres:123456@127.0.0.1:5432/fastapi_db"
    redis_url: str = "redis://localhost:6379"
    storage_dir: str = "../../storage"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-chat"

    volc_access_key: str = ""
    volc_secret_key: str = ""
    jimeng_req_key: str = "jimeng_t2v_v30"
    jimeng_i2v_req_key: str = "jimeng_i2v_first_v30"
    jimeng_default_frames: int = 121
    jimeng_default_aspect_ratio: str = "9:16"

    douyin_client_key: str = ""
    douyin_client_secret: str = ""

    notify_email_to: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
