"""Convert a raw ``Cookie:`` header (or Netscape export) into cookies.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED_HINT = ("SID", "HSID", "SSID", "APISID", "SAPISID")

def parse_header(header: str) -> dict[str, str]:
    jar: dict[str, str] = {}
    for pair in header.replace("\n", "").split(";"):
        if "=" not in pair:
            continue
        k, _, v = pair.partition("=")
        jar[k.strip()] = v.strip()
    return jar

def parse_netscape(text: str) -> dict[str, str]:
    jar: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) >= 7:
            jar[parts[5]] = parts[6]
    return jar

def load_existing(path: Path) -> list[dict]:
    if path.exists():
        try:
            data = json.loads(path.read_text())
            return data if isinstance(data, list) else [data]
        except json.JSONDecodeError:
            return []
    return []

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("header", nargs="?")
    ap.add_argument("--netscape", type=Path)
    ap.add_argument("--label", default="acct")
    ap.add_argument("--out", type=Path, default=Path("cookies.json"))
    a = ap.parse_args(argv)

    jar = parse_netscape(a.netscape.read_text()) if a.netscape else parse_header(a.header or "")
    if not jar:
        raise SystemExit("no cookies parsed")

    missing = [k for k in REQUIRED_HINT if k not in jar]
    if missing:
        print(f"warning: missing expected keys {missing}; account may not authenticate")

    jar["label"] = a.label
    existing = [x for x in load_existing(a.out) if x.get("label") != a.label]
    existing.append(jar)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(existing, indent=2))
    print(f"saved account '{a.label}' ({len(jar)} cookies) -> {a.out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())