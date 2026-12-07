"""Cookie pool: each entry is a signed-in account."""
from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class Account:
    label: str
    jar: dict[str, str] = field(default_factory=dict)

def _parse_netscape(text: str) -> list[Account]:
    current: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) >= 7:
            current[parts[5]] = parts[6]
    return [Account(label="netscape", jar=current)] if current else []

def _parse_json(text: str) -> list[Account]:
    data = json.loads(text)
    if isinstance(data, dict):
        data = [data]
    accounts: list[Account] = []
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            continue
        jar = {k: v for k, v in entry.items() if k != "label" and isinstance(v, str)}
        if jar:
            accounts.append(Account(label=entry.get("label", f"acct{i}"), jar=jar))
    return accounts

class CookiePool:
    def __init__(self, accounts: list[Account]):
        self._accounts = accounts
        self._lock = threading.Lock()
        self._cursor = 0

    @classmethod
    def from_file(cls, path: Path) -> "CookiePool":
        if not path.exists():
            return cls([])
        text = path.read_text(encoding="utf-8")
        return cls(_parse_json(text) if text.lstrip().startswith(("[", "{")) else _parse_netscape(text))

    def __len__(self) -> int:
        return len(self._accounts)

    def __bool__(self) -> bool:
        return bool(self._accounts)

    def next(self) -> Account | None:
        if not self._accounts:
            return None
        with self._lock:
            acct = self._accounts[self._cursor % len(self._accounts)]
            self._cursor += 1
            return acct