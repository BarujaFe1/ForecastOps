# Deployment

## Public live demo (current)
- **URL:** https://barujafe1.github.io/ForecastOps/
- **Mechanism:** `gh-pages` branch from `apps/web` static export
- **Mode:** `NEXT_PUBLIC_USE_STATIC_DEMO=1` + `demo-snapshot.json`

### Refresh Pages demo

```bash
cd apps/web
set GITHUB_PAGES=1
set NEXT_PUBLIC_USE_STATIC_DEMO=1
npm ci
npm run build
# publish contents of apps/web/out to gh-pages branch
```

## Vercel (scaffolded)

Projects already named in the account:
- `forecastops` — Next.js root `apps/web`
- `forecastops-api` — repo root with `vercel.json` + `api/index.py`

### API env
```bash
CORS_ORIGINS=https://forecastops.vercel.app,https://barujafe1.github.io
```

### Web env
```bash
NEXT_PUBLIC_API_URL=https://forecastops-api.vercel.app
NEXT_PUBLIC_USE_STATIC_DEMO=0   # or 1 for snapshot-only
```

> Note: Hobby plan daily deploy quotas can block bursts of demos. Pages remains the reliable public URL.

## Local

```bash
# API
cd apps/api && .venv\Scripts\activate && uvicorn app.main:app --reload --port 8000

# Web
cd apps/web && npm run dev
```

Or `start.bat` on Windows.
