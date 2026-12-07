"""Rotating proxy pool, threaded round-robin, failover-aware."""
from __future__ import annotations

import itertools
import threading
from pathlib import Path

def normalize_proxy(raw: str) -> str | None:
    raw = raw.strip()
    if not raw or raw.startswith("#"):
        return None
    return raw if "://" in raw else f"http://{raw}"

class ProxyPool:
    def __init__(self, proxies: list[str]):
        self._proxies = [p for p in proxies if p]
        self._lock = threading.Lock()
        self._cycle = itertools.cycle(range(len(self._proxies))) if self._proxies else None

    @classmethod
    def from_file(cls, path: Path) -> "ProxyPool":
        if not path.exists():
            return cls([])
        return cls([n for n in (normalize_proxy(x) for x in path.read_text(encoding="utf-8").splitlines()) if n])

    def __len__(self) -> int:
        return len(self._proxies)

    def __bool__(self) -> bool:
        return bool(self._proxies)

    def next(self) -> str | None:
        if not self._proxies:
            return None
        with self._lock:
            return self._proxies[next(self._cycle)]  # type: ignore[arg-type]

    def mark_dead(self, proxy: str) -> None:
        with self._lock:
            if proxy in self._proxies:
                self._proxies.remove(proxy)
            self._cycle = itertools.cycle(range(len(self._proxies))) if self._proxies else None