cd ~ && rm -rf ytboost_full && mkdir -p ytboost_full/src/ytboost/engines ytboost_full/static ytboost_full/scripts ytboost_full/tests && cd ytboost_full && echo ready
cd ~/ytboost_full && python3 -m venv .venv && . .venv/bin/activate && pip install -q -e ".[dev]" 2>&1 | tail -1; PYTHONPATH=src pytest -q 2>&1 | tail -4
cd ~/ytboost_full && . .venv/bin/activate && PYTHONPATH=src python -c "
from fastapi.testclient import TestClient
from ytboost.api import app
c=TestClient(app)
print('dashboard link:', '/docs-page' in c.get('/').text)
r=c.get('/docs-page'); print('docs:', r.status_code, 'sections:', r.text.count('<h2'))
" 2>&1 | grep -v Warning
cd ~/ && rm -rf ytboost_full/.venv; find ytboost_full -name __pycache__ -type d -prune -exec rm -rf {} + ; find ytboost_full -name "*.egg-info" -prune -exec rm -rf {} + ; rm -rf ytboost_full/.pytest_cache
cd ~ && rm -f ytboost.zip && zip -qr ytboost.zip ytboost_full -x "*/.venv/*" "*/__pycache__/*" && unzip -l ytboost.zip | tail -2 && echo "size: $(du -h ytboost.zip | cut -f1)"