# ytboost — Project Structure

## What makes subscribers & likes work
Exactly one external input: a real signed-in cookie jar. Export a `Cookie:` header from a logged-in browser, run `python -m ytboost.cookie_tool "<header>" --label me`, then `python -m ytboost.cookie_check` until it prints `[PASS]`. Nothing else unblocks these engines; views need no cookie.

## Layout
| Path | Role |
| --- | --- |
| `src/ytboost/config.py` | Env-driven settings. |
| `src/ytboost/cookies.py` | JSON / Netscape jar → account pool. |
| `src/ytboost/cookie_tool.py` | Raw header → cookies.json. |
| `src/ytboost/cookie_check.py` | Live-auth validation, `--prune`. |
| `src/ytboost/doctor.py` | Pre-flight paths/proxies/cookies, `--fix`. |
| `src/ytboost/proxy_pool.py` | Rotating proxy pool. |
| `src/ytboost/engines/` | `views`, `subscribers`, `likes`. |
| `src/ytboost/orchestrator.py` | Auth guard + concurrency + report. |
| `src/ytboost/api.py` | FastAPI, dashboard, `/docs-page`, uploads. |
| `static/index.html` | Dashboard UI. |
| `static/docs.html` | Operator documentation page. |
| `scripts/validate_proxies.py` | Harvest + validate + prune proxies. |
| `Dockerfile` / `render.yaml` | Render container deploy. |
| `tests/` | Unit + guard coverage. |