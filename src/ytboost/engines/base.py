"""Shared engine contract: one unit of work == one rotated identity hit."""
from __future__ import annotations

import abc
import asyncio
import time

from tenacity import AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

from ..config import settings
from ..cookies import CookiePool
from ..models import TaskResult
from ..proxy_pool import ProxyPool
from ..session_factory import UserAgentRotator, build_client

class EngineError(RuntimeError):
    """A single boost attempt failed unrecoverably."""

class BoostEngine(abc.ABC):
    name: str = "base"

    def __init__(self, proxy_pool: ProxyPool, cookie_pool: CookiePool):
        self.proxies = proxy_pool
        self.cookies = cookie_pool
        self.ua = UserAgentRotator()

    @abc.abstractmethod
    async def perform(self, client, video_id: str) -> str:
        ...

    async def run_once(self, worker_id: int, video_id: str) -> TaskResult:
        started = time.perf_counter()
        proxy = self.proxies.next() if self.proxies else None
        account = self.cookies.next() if self.cookies else None
        try:
            async for attempt in AsyncRetrying(
                stop=stop_after_attempt(settings.max_retries),
                wait=wait_exponential_jitter(initial=1, max=8),
                retry=retry_if_exception_type(Exception),
                reraise=True,
            ):
                with attempt:
                    client = build_client(proxy, account, self.ua.pick())
                    try:
                        detail = await self.perform(client, video_id)
                    finally:
                        await client.aclose()
            return TaskResult(worker_id=worker_id, ok=True, detail=detail,
                              elapsed_ms=int((time.perf_counter() - started) * 1000))
        except Exception as exc:  # noqa: BLE001
            if proxy:
                self.proxies.mark_dead(proxy)
            return TaskResult(worker_id=worker_id, ok=False, detail=f"{type(exc).__name__}: {exc}",
                              elapsed_ms=int((time.perf_counter() - started) * 1000))

    async def run_batch(self, video_id: str, count: int, workers: int) -> list[TaskResult]:
        semaphore = asyncio.Semaphore(max(1, workers))

        async def guarded(i: int) -> TaskResult:
            async with semaphore:
                return await self.run_once(i, video_id)

        return await asyncio.gather(*(guarded(i) for i in range(count)))