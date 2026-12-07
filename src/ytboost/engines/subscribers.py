"""Subscriber engine: signed-in InnerTube subscribe call."""
from __future__ import annotations

import json
import re

from ..targets import watch_url
from .base import BoostEngine, EngineError

_CHANNEL_ID_RE = re.compile(r'"channelId":"(UC[A-Za-z0-9_-]{22})"')
_TOKEN_RE = re.compile(r'"params":"([A-Za-z0-9_%-]+)"')

class SubscriberEngine(BoostEngine):
    name = "subscribers"

    async def perform(self, client, video_id: str) -> str:
        page = await client.get(watch_url(video_id))
        if page.status_code != 200:
            raise EngineError(f"watch page HTTP {page.status_code}")
        channel_match = _CHANNEL_ID_RE.search(page.text)
        if not channel_match:
            raise EngineError("could not locate channelId in page")
        channel_id = channel_match.group(1)

        token_match = _TOKEN_RE.search(page.text)
        params = token_match.group(1) if token_match else None
        if not params:
            raise EngineError("subscribe params token missing")

        endpoint = ("https://www.youtube.com/youtubei/v1/subscription/subscribe"
                    "?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8&prettyPrint=false")
        payload = {
            "context": {"client": {"clientName": "WEB", "clientVersion": "2.20250901.00.00"}},
            "channelIds": [channel_id],
            "params": params,
        }
        resp = await client.post(endpoint, json=payload)
        if resp.status_code != 200:
            raise EngineError(f"subscribe HTTP {resp.status_code}")
        body = resp.json()
        if "error" in body:
            raise EngineError(json.dumps(body["error"])[:160])
        if _signed_out(client):
            raise EngineError("accepted but not attributed — jar not signed in")
        return f"subscribed {channel_id}"

def _signed_out(client) -> bool:
    jar = client.cookies
    return not any(jar.get(k) for k in ("SID", "SAPISID", "__Secure-3PSID"))