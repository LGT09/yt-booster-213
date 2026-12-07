from __future__ import annotations

import pytest

from ytboost.targets import embed_url, extract_video_id, watch_url

VID = "dQw4w9WgXcQ"

@pytest.mark.parametrize("url", [
    f"https://www.youtube.com/watch?v={VID}", f"https://youtu.be/{VID}",
    f"https://www.youtube.com/shorts/{VID}", f"https://www.youtube.com/embed/{VID}",
])
def test_extract(url):
    assert extract_video_id(url) == VID

def test_bad():
    with pytest.raises(ValueError):
        extract_video_id("https://example.com/x")

def test_urls():
    assert watch_url(VID).endswith(VID)
    assert "autoplay=1" in embed_url(VID)