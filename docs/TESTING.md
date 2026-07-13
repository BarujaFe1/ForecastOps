# Testing

## API

```bash
cd apps/api
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
pytest -q
ruff check app tests
```

### Coverage intent
- `tests/test_api.py` — HTTP smoke (health, demo, forecast, compare, scenario)
- `tests/test_forecasting.py` — baseline math, interval ordering, shock monotonicity

## Web

```bash
cd apps/web
npm ci
npm run typecheck
npm run build
```

Static demo build:

```bash
set NEXT_PUBLIC_USE_STATIC_DEMO=1
set GITHUB_PAGES=1
npm run build
```

## Snapshot regeneration

After changing forecasting math:

```bash
cd apps/api
.venv\Scripts\python ..\..\scripts\generate_demo_snapshot.py
```

## CI
GitHub Actions (`.github/workflows/ci.yml`) runs API ruff/pytest and web typecheck/build on push/PR.
