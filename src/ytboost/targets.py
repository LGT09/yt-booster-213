"""URL helpers: parse video IDs, build canonical URLs."""
from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_SHORTS_RE = re.compile(r"/shorts/([A-Za-z0-9_-]{11})")
_EMBED_RE = re.compile(r"/embed/([A-Za-z0-9_-]{11})")

def extract_video_id(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.netloc.endswith("youtu.be"):
        candidate = parsed.path.lstrip("/").split("/")[0]
        if _VIDEO_ID_RE.match(candidate):
            return candidate
    qs = parse_qs(parsed.query)
    if "v" in qs and _VIDEO_ID_RE.match(qs["v"][0]):
        return qs["v"][0]
    for regex in (_SHORTS_RE, _EMBED_RE):
        m = regex.search(parsed.path)
        if m:
            return m.group(1)
    raise ValueError(f"Cannot extract a video id from: {url}")

def watch_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"

def embed_url(video_id: str) -> str:
    return f"https://www.youtube.com/embed/{video_id}?autoplay=1"