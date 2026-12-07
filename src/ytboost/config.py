"""Runtime configuration loaded from environment variables."""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="YTBOOST_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    default_workers: int = 8
    request_timeout: float = 25.0
    max_retries: int = 3
    user_agent_file: Path | None = None

    view_min_watch_seconds: int = 15
    view_max_watch_seconds: int = 45
    invidious_instances: str = "https://inv.nadeko.net,https://yewtu.be"

    cookie_file: Path = Path("cookies.json")
    proxy_file: Path = Path("proxies.txt")

    like_enabled: bool = True
    subscribe_enabled: bool = True

    def invidious_list(self) -> list[str]:
        return [u.strip().rstrip("/") for u in self.invidious_instances.split(",") if u.strip()]

settings = Settings()