"""Builds httpx clients wired with UA rotation, proxy, and cookies."""
from __future__ import annotations

import random
from pathlib import Path

import httpx

from .config import settings
from .cookies import Account

_FALLBACK_UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
]

def _load_uas(path: Path | None) -> list[str]:
    if path and path.exists():
        uas = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if uas:
            return uas
    return _FALLBACK_UAS

class UserAgentRotator:
    def __init__(self, path: Path | None = settings.user_agent_file):
        self._uas = _load_uas(path)

    def pick(self) -> str:
        return random.choice(self._uas)

def build_client(proxy: str | None, account: Account | None, ua: str) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        timeout=settings.request_timeout,
        follow_redirects=True,
        headers={"User-Agent": ua, "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.youtube.com/"},
        cookies=dict(account.jar) if account else None,
        proxy=proxy,
    )