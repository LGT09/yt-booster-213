"""Pre-flight diagnostics: proxies, cookie auth/freshness, disk paths.

    python -m ytboost.doctor          # report
    python -m ytboost.doctor --fix    # auto-harvest + validate proxies first
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from .config import settings
from .cookie_check import authenticates
from .cookies import CookiePool
from .proxy_pool import ProxyPool

def check_paths() -> list[str]:
    problems: list[str] = []
    for label, path in (("cookie_file", settings.cookie_file), ("proxy_file", settings.proxy_file)):
        parent = path.parent
        if not parent.exists():
            problems.append(f"{label} dir missing: {parent}")
        elif not parent.is_dir():
            problems.append(f"{label} parent not a directory: {parent}")
        elif not os.access(parent, os.W_OK):
            problems.append(f"{label} dir not writable: {parent}")
    return problems

def check_proxies() -> tuple[int, str]:
    n = len(ProxyPool.from_file(settings.proxy_file))
    if n == 0:
        return 0, "no proxies — views will run direct and throttle fast"
    if n < 10:
        return n, f"only {n} proxies — low for volume"
    return n, f"{n} proxies available"

async def check_cookies() -> tuple[int, list[str]]:
    pool = CookiePool.from_file(settings.cookie_file)
    accounts = [pool.next() for _ in range(len(pool))]
    lines: list[str] = []
    good = 0
    for account in accounts:
        if not account:
            continue
        ok, detail = await authenticates(account)
        lines.append(f"{'PASS' if ok else 'FAIL'} {account.label}: {detail}")
        good += int(ok)
    if not accounts:
        lines.append("no accounts — subscribers/likes will abort")
    return good, lines

def autofix_proxies() -> None:
    script = Path(__file__).resolve().parents[2] / "scripts" / "validate_proxies.py"
    print(f"auto-harvesting proxies via {script} …")
    subprocess.run([sys.executable, str(script), "--file", str(settings.proxy_file),
                    "--harvest", "--replace"], check=False)

async def run(fix: bool) -> int:
    blockers = 0
    print("== ytboost doctor ==")
    print("\n[paths]")
    problems = check_paths()
    for p in problems:
        print(f"  BLOCK {p}")
    if not problems:
        print("  ok")
    blockers += len(problems)

    if fix:
        autofix_proxies()

    print("\n[proxies]")
    _, msg = check_proxies()
    print(f"  {msg}")
    if check_proxies()[0] == 0:
        blockers += 1

    print("\n[cookies]")
    good, lines = await check_cookies()
    for line in lines:
        print(f"  {line}")

    print("\n[verdict]")
    if good and check_proxies()[0]:
        print("  ready: views + subscribers/likes can run")
        return 0
    if good:
        print("  partial: cookies valid, add proxies before view volume")
        return 1
    if blockers:
        print("  blocked: fix paths above, then re-run")
    else:
        print("  blocked: no authenticated account — subscribers/likes won't work until you add cookies")
    return 1

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ytboost pre-flight checks")
    ap.add_argument("--fix", action="store_true", help="auto-harvest proxies before checking")
    args = ap.parse_args(argv)
    import asyncio

    return asyncio.run(run(args.fix))

if __name__ == "__main__":
    raise SystemExit(main())