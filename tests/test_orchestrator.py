from __future__ import annotations

import pytest

from ytboost.cookies import Account, CookiePool
from ytboost.models import BoostRequest, EngineKind
from ytboost.orchestrator import Orchestrator

VID = "https://youtu.be/dQw4w9WgXcQ"

@pytest.mark.asyncio
async def test_no_cookies_aborts(proxy_pool):
    r = await Orchestrator(proxy_pool, CookiePool([])).run(
        BoostRequest(engine=EngineKind.LIKES, video_url=VID, count=3))
    assert r.aborted_reason and r.succeeded == 0

@pytest.mark.asyncio
async def test_signed_out_aborts(proxy_pool):
    r = await Orchestrator(proxy_pool, CookiePool([Account("p", {"FOO": "bar"})])).run(
        BoostRequest(engine=EngineKind.SUBSCRIBERS, video_url=VID, count=2))
    assert "signed-out" in (r.aborted_reason or "")

@pytest.mark.asyncio
async def test_auth_passes(monkeypatch, proxy_pool):
    from ytboost.engines.likes import LikeEngine
    async def fake(self, c, v): return "liked"
    class FC:
        cookies = {"SID": "x"}
        async def aclose(self): ...
    monkeypatch.setattr(LikeEngine, "perform", fake)
    monkeypatch.setattr("ytboost.engines.base.build_client", lambda *a, **k: FC())
    r = await Orchestrator(proxy_pool, CookiePool([Account("a", {"SID": "x"})])).run(
        BoostRequest(engine=EngineKind.LIKES, video_url=VID, count=2, workers=2))
    assert r.aborted_reason is None and r.succeeded == 2