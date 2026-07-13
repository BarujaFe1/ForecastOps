<div align="center">
  <img src="./assets/icon.png" alt="ForecastOps Logo" width="120" height="120" />

  <h1>ForecastOps</h1>
  <p><strong>Operational forecasting with uncertainty — baselines, temporal backtesting, fan charts and inventory what-ifs.</strong></p>
  <p>MVP lab on synthetic demand. Decision support with explicit limits — not production financial forecasting.</p>

  <p>
    <a href="https://barujafe1.github.io/ForecastOps/"><img alt="Live Demo" src="https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-3DCEB0?style=for-the-badge" /></a>
    <img alt="Next.js" src="https://img.shields.io/badge/Next.js-15-000000?style=for-the-badge&logo=nextdotjs" />
    <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
    <img alt="Uncertainty" src="https://img.shields.io/badge/Uncertainty--Aware-Lab-22C55E?style=for-the-badge" />
  </p>
</div>

<p align="center">
  <img src="./assets/hero-cover.png" alt="ForecastOps product overview" width="100%" />
</p>

> **Caveat**  
> ForecastOps is a **portfolio MVP lab** for operational demand/inventory decisions using **synthetic data**. It is **not** a production financial forecasting system and must not place unattended purchase or investment orders.

---

## Problem

Small operations often plan purchase and staffing from a trailing average:
- no temporal validation;
- no interval of uncertainty;
- no model comparison against honest baselines;
- “what if demand jumps 15%?” lives in fragile spreadsheets.

## Solution

ForecastOps turns daily sales into a **decision cockpit**:
1. transparent baselines;
2. rolling backtests (MAE / MAPE / RMSE / coverage);
3. fan-chart intervals;
4. inventory what-if cards (order qty, stockout risk, days of cover);
5. explicit limitations on every run.

## Live demo

| Surface | URL |
|---|---|
| Web lab | https://barujafe1.github.io/ForecastOps/ |
| Source | https://github.com/BarujaFe1/ForecastOps |
| Portfolio | https://barujafe.vercel.app |

---

## Core features

- **Forecast cockpit** — horizon forecast + model switcher  
- **Backtesting board** — temporal folds, never shuffled  
- **Model comparison** — naive → Holt-Winters side by side  
- **Interval fan chart** — uncertainty that widens with horizon  
- **Scenario simulator** — demand shock → recommendation cards  
- **Static lab mode** — stable public demo via snapshot  

<p align="center">
  <img src="./assets/screenshots/01-forecast-cockpit.png" alt="Forecast cockpit" width="100%" />
</p>

---

## Architecture

```text
Synthetic daily sales
  → temporal regularization
  → baselines (naive / seasonal naive / MA / Holt-Winters)
  → rolling backtest
  → point + interval forecast
  → scenario shock
  → action plan + limitations
```

<details>
<summary>Monorepo layout</summary>

```text
apps/api   FastAPI + forecasting services + pytest
apps/web   Next.js cockpit + Recharts + static snapshot client
data/seed  daily_sales_demo.csv
docs/      methodology, architecture, handoff
api/       Vercel Python entrypoint
```

</details>

See [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md).

---

## Stack

**Frontend:** Next.js 15 · React 19 · TypeScript · Recharts  
**Backend:** FastAPI · Pydantic v2 · Pandas · NumPy  
**Quality:** Pytest · Ruff · `tsc` · GitHub Actions  

---

## Quick start

### Prerequisites
- Node.js 20+
- Python 3.12 (3.10+ ok)
- Git

### Windows one-click
```bash
start.bat
```

### Manual

**API**
```bash
cd apps/api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Web**
```bash
cd apps/web
npm install
npm run dev
```

Open http://localhost:3000 — API docs at http://127.0.0.1:8000/docs.

### Environment

Root `.env.example` and `apps/web/.env.example`:

| Variable | Purpose |
|---|---|
| `NEXT_PUBLIC_API_URL` | FastAPI base URL |
| `NEXT_PUBLIC_USE_STATIC_DEMO` | `1` forces snapshot lab mode |
| `CORS_ORIGINS` | Comma-separated browser origins for API |

Never commit real `.env` files — see `SECURITY_NOTES.md`.

---

## Tests

```bash
# API
cd apps/api
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m ruff check app tests

# Web
cd apps/web
npm run typecheck
npm run build
```

Details: [docs/TESTING.md](./docs/TESTING.md).

Regenerate public snapshot after math changes:
```bash
cd apps/api
.venv\Scripts\python ..\..\scripts\generate_demo_snapshot.py
```

---

## Technical decisions & trade-offs

- Baselines over deep learning for interview clarity  
- Temporal folds only (anti-leakage)  
- Lightweight Holt-Winters (NumPy) for deployable labs  
- Intervals are residual-normal approximations, not calibrated probabilistic forecasts  
- Static Pages demo keeps the public URL stable when Vercel quotas bite  

Full write-up: [docs/TECHNICAL_DECISIONS.md](./docs/TECHNICAL_DECISIONS.md).

---

## Status & roadmap

**Status:** Lab demo — public Pages cockpit + FastAPI local/Vercel-ready.

| Phase | Scope |
|---|---|
| MVP ✅ | Baselines, backtest, fan chart, scenario, docs, CI |
| Next | Calendar events, anomaly flags, multi-SKU |
| Later | Hierarchy, POS/Sheets connectors, drift monitoring |

---

## What this project demonstrates

- Time-series evaluation literacy (leakage, metrics, coverage)  
- Translating forecasts into operational decisions  
- Full-stack productization of an analytics lab  
- Responsible scoping and explicit limitations  

## How I would present it in an interview (3 minutes)

1. Show the live cockpit and the caveat banner.  
2. Compare models on the backtest table — explain why shuffle is wrong.  
3. Point at the fan chart and say what coverage means.  
4. Apply a +15% shock and narrate order qty / stockout risk.  
5. Close with limitations: synthetic seed, heuristic scenario, not finance production.

Pitch notes: [docs/portfolio_pitch.md](./docs/portfolio_pitch.md).

---

## Docs index

- [docs/AUDIT_REPORT.md](./docs/AUDIT_REPORT.md)  
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md)  
- [docs/TECHNICAL_DECISIONS.md](./docs/TECHNICAL_DECISIONS.md)  
- [docs/TESTING.md](./docs/TESTING.md)  
- [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md)  
- [docs/HANDOFF.md](./docs/HANDOFF.md)  
- [docs/methodology.md](./docs/methodology.md)  
- [SECURITY_NOTES.md](./SECURITY_NOTES.md)  

---

## Author

**Felipe Alirio Baruja**  
Portfolio: [barujafe.vercel.app](https://barujafe.vercel.app/) · GitHub: [@BarujaFe1](https://github.com/BarujaFe1) · LinkedIn: [barujafe](https://www.linkedin.com/in/barujafe/)

## License

MIT © 2026 Felipe Alirio Baruja
