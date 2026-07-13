# ForecastOps — Architecture

## Overview

ForecastOps is a monorepo lab for **operational demand forecasting with uncertainty**:

```text
CSV / synthetic seed
  → temporal regularization
  → baseline models
  → rolling backtest
  → interval forecast (fan chart)
  → inventory what-if scenario
  → decision cards + limitations
```

## Repository layout

```text
ForecastOps/
├── apps/
│   ├── api/                 # FastAPI service
│   │   ├── app/api/         # HTTP routers
│   │   ├── app/models/      # Pydantic schemas
│   │   ├── app/services/    # forecasting + demo data
│   │   └── tests/
│   └── web/                 # Next.js App Router cockpit
│       ├── app/             # page + styles
│       ├── components/      # ForecastChart
│       ├── lib/api.ts       # live API + static snapshot client
│       └── public/demo-snapshot.json
├── api/index.py             # Vercel Python entrypoint
├── data/seed/               # synthetic daily sales
├── docs/                    # methodology + portfolio docs
├── scripts/                 # seed/snapshot generators
└── vercel.json              # API project config
```

## Runtime modes

1. **Live API mode** — Next.js calls FastAPI (`NEXT_PUBLIC_API_URL`).
2. **Static lab mode** — Pages/Vercel demo uses `demo-snapshot.json` (`NEXT_PUBLIC_USE_STATIC_DEMO=1`), including per-model forecasts.

## Domain boundaries

| Layer | Responsibility |
|---|---|
| `services/forecasting.py` | Model math, backtest, intervals, scenarios |
| `services/demo_data.py` | Seed loading & summary |
| `api/*` | HTTP validation/errors |
| `web/lib/api.ts` | Transport + static fallback honesty |
| `web/app/page.tsx` | Decision UX / storytelling |

## Non-goals

- Deep learning forecasters as the differentiator
- Automated purchasing / financial trading
- Multi-tenant production ERP integration (roadmap)
