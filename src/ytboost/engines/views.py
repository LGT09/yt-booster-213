"""View engine: embed player + randomized watch hold."""
from __future__ import annotations

import asyncio
import random

from ..config import settings
from ..targets import embed_url
from .base import BoostEngine, EngineError

class ViewEngine(BoostEngine):
    name = "views"

    async def perform(self, client, video_id: str) -> str:
        resp = await client.get(embed_url(video_id))
        if resp.status_code != 200:
            raise EngineError(f"embed returned HTTP {resp.status_code}")
        if "playabilityStatus" in resp.text and '"ERROR"' in resp.text:
            raise EngineError("player reported playback ERROR")
        low = settings.view_min_watch_seconds
        high = max(low + 1, settings.view_max_watch_seconds)
        await asyncio.sleep(random.uniform(low, high))
        return f"watched {low}-{high}s via embed"