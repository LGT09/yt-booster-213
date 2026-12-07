#!/usr/bin/env python3
"""Harvest, validate, and prune the proxy pool against YouTube."""
from __future__ import annotations

import argparse
import asyncio
import sys
import time
from pathlib import Path

import httpx

SOURCES = [
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
]
PROBE_URL = "https://www.youtube.com/embed/dQw4w9WgXcQ"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/129.0.0.0 Safari/537.36"
MARKERS = ("youtube", "player", "playability")

def normalize(p: str) -> str | None:
    p = p.strip()
    if not p or p.startswith("#"):
        return None
    return p if "://" in p else f"http://{p}"

def harvest() -> set[str]:
    found: set[str] = set()
    with httpx.Client(timeout=20, follow_redirects=True) as c:
        for src in SOURCES:
            try:
                for line in c.get(src).text.splitlines():
                    if n := normalize(line):
                        found.add(n)
            except Exception as e:  # noqa: BLE001
                print(f"skip {src.split('/')[3]}: {type(e).__name__}", file=sys.stderr)
    return found

def read_existing(path: Path) -> set[str]:
    return {n for ln in path.read_text().splitlines() if (n := normalize(ln))} if path.exists() else set()

async def probe(proxy: str, timeout: float, sem: asyncio.Semaphore) -> bool:
    async with sem:
        try:
            async with httpx.AsyncClient(proxy=proxy, timeout=timeout, follow_redirects=True, headers={"User-Agent": UA}) as c:
                r = await c.get(PROBE_URL)
                return r.status_code == 200 and any(m in r.text.lower() for m in MARKERS)
        except Exception:  # noqa: BLE001
            return False

async def validate(cands: list[str], conc: int, timeout: float) -> list[str]:
    sem = asyncio.Semaphore(conc)
    t = time.perf_counter()
    res = await asyncio.gather(*(probe(p, timeout, sem) for p in cands))
    alive = sorted({p for p, ok in zip(cands, res) if ok})
    print(f"checked {len(cands)} in {time.perf_counter()-t:.0f}s -> {len(alive)} alive", file=sys.stderr)
    return alive

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", type=Path, default=Path("proxies.txt"))
    ap.add_argument("--harvest", action="store_true")
    ap.add_argument("--replace", action="store_true")
    ap.add_argument("--concurrency", type=int, default=100)
    ap.add_argument("--timeout", type=float, default=9.0)
    a = ap.parse_args(argv)

    cands = read_existing(a.file)
    if a.harvest:
        cands |= harvest()
    cands.discard("")
    if not cands:
        print("no candidates", file=sys.stderr)
        return 1
    alive = asyncio.run(validate(sorted(cands), a.concurrency, a.timeout))
    final = alive if a.replace else sorted(read_existing(a.file) | set(alive))
    if not final:
        print("zero survivors", file=sys.stderr)
        return 1
    a.file.write_text("\n".join(final) + "\n")
    print(f"wrote {len(final)} -> {a.file}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())