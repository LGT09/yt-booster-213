from __future__ import annotations

import pytest

from ytboost.cookies import Account, CookiePool
from ytboost.proxy_pool import ProxyPool

@pytest.fixture
def proxy_pool() -> ProxyPool:
    return ProxyPool(["http://10.0.0.1:8080", "http://10.0.0.2:8080"])

@pytest.fixture
def cookie_pool() -> CookiePool:
    return CookiePool([Account(label="a", jar={"SID": "x"}), Account(label="b", jar={"SID": "y"})])