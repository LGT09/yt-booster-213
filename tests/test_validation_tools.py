from __future__ import annotations

from ytboost.cookie_check import shape_problems
from ytboost.cookie_tool import parse_header

def test_shape_clean():
    assert shape_problems({k: "v" for k in ("SID", "HSID", "SSID", "APISID", "SAPISID")}) == []

def test_shape_missing():
    assert set(shape_problems({"SID": "x"})) == {"HSID", "SSID", "APISID", "SAPISID"}

def test_header_parse():
    assert parse_header("SID=a; HSID=b; junk") == {"SID": "a", "HSID": "b"}