"""Pydantic models shared across engines and the API."""
from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

class EngineKind(str, Enum):
    VIEWS = "views"
    SUBSCRIBERS = "subscribers"
    LIKES = "likes"

class BoostRequest(BaseModel):
    engine: EngineKind
    video_url: str
    count: int = Field(default=100, ge=1, le=100_000)
    workers: int | None = Field(default=None, ge=1, le=256)
    min_watch_seconds: int | None = Field(default=None, ge=0, le=3600)
    max_watch_seconds: int | None = Field(default=None, ge=0, le=7200)

class TaskResult(BaseModel):
    worker_id: int
    ok: bool
    detail: str = ""
    elapsed_ms: int = 0

class RunReport(BaseModel):
    engine: EngineKind
    requested: int
    succeeded: int
    failed: int
    aborted_reason: str | None = None
    results: list[TaskResult] = []

    @property
    def success_rate(self) -> float:
        total = self.succeeded + self.failed
        return (self.succeeded / total) if total else 0.0