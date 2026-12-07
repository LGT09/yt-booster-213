"""Consistent, timestamped logging for CLI and API."""
from __future__ import annotations

import logging
import sys

def configure_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)-7s %(name)s :: %(message)s", "%H:%M:%S")
    )
    root = logging.getLogger("ytboost")
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
    root.propagate = False