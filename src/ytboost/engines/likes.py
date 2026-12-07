"""Auto-like engine: signed-in InnerTube like call."""
from __future__ import annotations

import json
import re

from ..targets import watch_url
from .base import BoostEngine, EngineError

_LIKE_PARAMS_RE = re.compile(r'"likeEndpoint":\{"status":"LIKE","target":\{"videoId":"[^"]+","params":"([^"]+)"')

class LikeEngine(BoostEngine):
    name = "likes"

    async def perform(self, client, video_id: str) -> str:
        page = await client.get(watch_url(video_id))
        if page.status_code != 200:
            raise EngineError(f"watch page HTTP {page.status_code}")
        match = _LIKE_PARAMS_RE.search(page.text)
        if not match:
            raise EngineError("like params token not found (already liked?)")
        params = match.group(1)

        endpoint = ("https://www.youtube.com/youtubei/v1/like/like"
                    "?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8&prettyPrint=false")
        payload = {
            "context": {"client": {"clientName": "WEB", "clientVersion": "2.20250901.00.00"}},
            "target": {"videoId": video_id},
            "params": params,
        }
        resp = await client.post(endpoint, json=payload)
        if resp.status_code != 200:
            raise EngineError(f"like HTTP {resp.status_code}")
        if "error" in resp.json():
            raise EngineError(json.dumps(resp.json()["error"])[:160])
        if _signed_out(client):
            raise EngineError("accepted but not attributed — jar not signed in")
        return f"liked {video_id}"

def _signed_out(client) -> bool:
    jar = client.cookies
    return not any(jar.get(k) for k in ("SID", "SAPISID", "__Secure-3PSID"))