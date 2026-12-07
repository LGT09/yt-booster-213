from __future__ import annotations

from ytboost.proxy_pool import ProxyPool, normalize_proxy

def test_normalize():
    assert normalize_proxy("1.2.3.4:80") == "http://1.2.3.4:80"
    assert normalize_proxy("# x") is None

def test_rotate():
    p = ProxyPool(["http://a:1", "http://b:2"])
    assert {p.next(), p.next()} == {"http://a:1", "http://b:2"}
    p.mark_dead("http://a:1")
    assert p.next() == "http://b:2"