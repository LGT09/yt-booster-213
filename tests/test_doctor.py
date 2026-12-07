from __future__ import annotations

import pytest

from ytboost import doctor
from ytboost.config import settings

def test_check_paths_ok(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "cookie_file", tmp_path / "c.json")
    monkeypatch.setattr(settings, "proxy_file", tmp_path / "p.txt")
    assert doctor.check_paths() == []

def test_check_proxies_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "proxy_file", tmp_path / "none.txt")
    assert doctor.check_proxies()[0] == 0

@pytest.mark.asyncio
async def test_check_cookies_placeholder(tmp_path, monkeypatch):
    f = tmp_path / "c.json"
    f.write_text('[{"label":"x","SID":"fake"}]')
    monkeypatch.setattr(settings, "cookie_file", f)
    good, lines = await doctor.check_cookies()
    assert good == 0 and lines