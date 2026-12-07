"""Validate cookie jars: shape + live authentication against YouTube."""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

import httpx

from .cookies import Account, CookiePool

REQUIRED = ("SID", "HSID", "SSID", "APISID", "SAPISID")
ACCOUNT_ENDPOINT = (
    "https://www.youtube.com/youtubei/v1/account/account_menu"
    "?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8&prettyPrint=false"
)
CONTEXT = {"client": {"clientName": "WEB", "clientVersion": "2.20250901.00.00"}}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"

def shape_problems(jar: dict[str, str]) -> list[str]:
    return [k for k in REQUIRED if not jar.get(k)]

async def authenticates(account: Account) -> tuple[bool, str]:
    missing = shape_problems(account.jar)
    if missing:
        return False, f"missing {','.join(missing)}"
    try:
        async with httpx.AsyncClient(timeout=20, follow_redirects=True, headers={"User-Agent": UA}) as client:
            resp = await client.post(ACCOUNT_ENDPOINT, json={"context": CONTEXT}, cookies=account.jar)
            if resp.status_code != 200:
                return False, f"HTTP {resp.status_code}"
            if '"activeAccounts"' in resp.text or '"accountName"' in resp.text:
                return True, "authenticated"
            return False, "no active account in response"
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {exc}"

async def run(path: Path, prune: bool) -> int:
    pool = CookiePool.from_file(path)
    if not pool:
        print(f"no accounts in {path}")
        return 1
    accounts = [pool.next() for _ in range(len(pool))]
    results = await asyncio.gather(*(authenticates(a) for a in accounts if a))

    keep: list[dict] = []
    bad = 0
    for account, (ok, detail) in zip([a for a in accounts if a], results):
        print(f"[{'PASS' if ok else 'FAIL'}] {account.label}: {detail}")
        if ok:
            keep.append({"label": account.label, **account.jar})
        else:
            bad += 1

    if prune and bad and keep:
        path.write_text(json.dumps(keep, indent=2))
        print(f"pruned -> {len(keep)} kept, {bad} removed")
    return 0 if keep else 1

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate cookie accounts")
    ap.add_argument("--file", type=Path, default=Path("cookies.json"))
    ap.add_argument("--prune", action="store_true")
    args = ap.parse_args(argv)
    return asyncio.run(run(args.file, args.prune))

if __name__ == "__main__":
    raise SystemExit(main())