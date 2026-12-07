"""CLI: ``ytboost <engine> <url> -n COUNT`` plus ``ytboost doctor``."""
from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from .config import settings
from .cookies import CookiePool
from .logging_setup import configure_logging
from .models import BoostRequest, EngineKind
from .orchestrator import Orchestrator
from .proxy_pool import ProxyPool

log = logging.getLogger("ytboost.cli")

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ytboost", description="Boost YouTube views / subs / likes")
    sub = p.add_subparsers(dest="cmd")
    doc = sub.add_parser("doctor", help="pre-flight checks")
    doc.add_argument("--fix", action="store_true")

    p.add_argument("engine", nargs="?", choices=[e.value for e in EngineKind])
    p.add_argument("video_url", nargs="?")
    p.add_argument("-n", "--count", type=int, default=50)
    p.add_argument("-w", "--workers", type=int, default=None)
    p.add_argument("--min-watch", type=int, default=None)
    p.add_argument("--max-watch", type=int, default=None)
    p.add_argument("--proxy-file", default=str(settings.proxy_file))
    p.add_argument("--cookie-file", default=str(settings.cookie_file))
    p.add_argument("--json", action="store_true")
    p.add_argument("-v", "--verbose", action="store_true")
    return p

async def _amain(args: argparse.Namespace) -> int:
    proxies = ProxyPool.from_file(Path(args.proxy_file))
    cookies = CookiePool.from_file(Path(args.cookie_file))
    log.info("loaded %d proxies, %d accounts", len(proxies), len(cookies))
    req = BoostRequest(engine=EngineKind(args.engine), video_url=args.video_url, count=args.count,
                       workers=args.workers, min_watch_seconds=args.min_watch,
                       max_watch_seconds=args.max_watch)
    report = await Orchestrator(proxies, cookies).run(req)
    if args.json:
        print(report.model_dump_json(indent=2))
    else:
        print(f"\n{report.engine.value}: {report.succeeded}/{report.requested} succeeded")
        if report.aborted_reason:
            print(f"aborted: {report.aborted_reason}")
    return 0 if report.succeeded else 1

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging(logging.DEBUG if args.verbose else logging.INFO)
    if args.cmd == "doctor":
        from .doctor import run as doctor_run
        return asyncio.run(doctor_run(args.fix))
    if not args.engine or not args.video_url:
        build_parser().print_help()
        return 2
    try:
        return asyncio.run(_amain(args))
    except KeyboardInterrupt:
        return 130
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())